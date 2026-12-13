#!/usr/bin/env python3
"""Render mcp/servers.json into every installed agent's MCP config.

Dry run by default; pass --apply to write. Only servers named in the manifest
(`servers` and `remove`) are touched; anything else in a config is reported as
unmanaged and left alone. Changed files are backed up next to the original.

Tokens are read from the macOS Keychain:
  security add-generic-password -U -s tims-agent-skills -a <account> -w

Claude Code reads them itself through a `headersHelper`, so its config never
holds a token. The other agents have no such hook and get the token written
into their config file (mode 600).
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import tomllib
from pathlib import Path

HOME = Path.home()
REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "mcp" / "servers.json"
KEYCHAIN_SERVICE = "tims-agent-skills"
STAMP = time.strftime("%Y%m%d-%H%M%S")


def keychain(account: str) -> str:
    out = subprocess.run(
        ["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-a", account, "-w"],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        sys.exit(f"error: no Keychain item {KEYCHAIN_SERVICE}/{account}; add it with\n"
                 f"  security add-generic-password -U -s {KEYCHAIN_SERVICE} -a {account} -w")
    return out.stdout.strip()


def keychain_headers_helper(account: str) -> str:
    """Shell command that prints the Authorization header as JSON for Claude Code.

    `printf` is a shell builtin, so the token is never a process argument.
    """
    lookup = shlex.join(["/usr/bin/security", "find-generic-password",
                         "-s", KEYCHAIN_SERVICE, "-a", account, "-w"])
    return f"printf '{{\"Authorization\":\"Bearer %s\"}}' \"$({lookup})\""


def load_manifest() -> dict:
    data = json.loads(MANIFEST.read_text())
    for name, spec in data["servers"].items():
        if ("url" in spec) == ("command" in spec):
            sys.exit(f"error: server {name} needs exactly one of url or command")
        account = spec.get("bearer_keychain_account")
        if account:
            spec["headers"] = {"Authorization": f"Bearer {keychain(account)}"}
    return data


def gui_path() -> str:
    """PATH for apps launched from Finder, which do not load the shell profile."""
    dirs = []
    for tool in ("node", "uvx", "npx"):
        found = shutil.which(tool)
        if found:
            dirs.append(str(Path(found).parent))
    dirs += ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"]
    return ":".join(dict.fromkeys(dirs))


# --- per-agent renderers: manifest spec -> that agent's entry ----------------

def with_headers(entry: dict, spec: dict, key: str = "headers") -> dict:
    return {**entry, key: spec["headers"]} if "headers" in spec else entry


def render_claude(spec):
    if "url" in spec:
        entry = {"type": "http", "url": spec["url"]}
        if spec.get("bearer_keychain_account"):
            return {**entry, "headersHelper": keychain_headers_helper(spec["bearer_keychain_account"])}
        return with_headers(entry, spec)
    return {"type": "stdio", "command": spec["command"], "args": spec.get("args", []), "env": {}}


def render_cursor(spec):
    if "url" in spec:
        return with_headers({"url": spec["url"]}, spec)
    return {"command": spec["command"], "args": spec.get("args", [])}


def render_opencode(spec):
    if "url" in spec:
        return with_headers({"type": "remote", "url": spec["url"]}, spec)
    return {"type": "local", "command": [spec["command"], *spec.get("args", [])]}


def render_antigravity(spec):
    if "url" in spec:
        return with_headers({"url": spec["url"]}, spec)
    command = shutil.which(spec["command"]) or spec["command"]
    return {"command": command, "args": spec.get("args", []), "env": {"PATH": gui_path()}}


def render_codex(spec):
    if "url" in spec:
        return with_headers({"url": spec["url"]}, spec, "http_headers")
    return {"command": spec["command"], "args": spec.get("args", [])}


# --- comparing and merging entries --------------------------------------------

REMOTE_ONLY = {"url", "headers", "http_headers", "headersHelper"}
LOCAL_ONLY = {"command", "args", "env", "environment", "cwd"}
HEADER_FORMS = {"headers", "http_headers", "headersHelper"}


def stale_keys(current: dict, desired: dict) -> set[str]:
    """Keys in `current` that contradict the transport `desired` uses.

    Switching between url and command drops the other side's keys, and switching
    how headers are supplied drops the old form. Anything else (`enabled`,
    `timeout`, a stdio server's own `env`) belongs to the user and is kept.
    """
    stale = set(LOCAL_ONLY if "url" in desired else REMOTE_ONLY)
    if "url" in desired:
        stale |= HEADER_FORMS - set(desired)
    return {k for k in current if k in stale and k not in desired}


def differs(current: dict | None, desired: dict) -> bool:
    """True when a managed key differs or a contradicting key is present.

    A missing key equals an empty dict or list.
    """
    if current is None:
        return True
    if stale_keys(current, desired):
        return True
    return any(current.get(k, type(v)() if isinstance(v, (dict, list)) else None) != v
               for k, v in desired.items())


def merge_entry(current: dict | None, desired: dict) -> dict:
    """Apply `desired`, drop contradicting keys, keep everything else."""
    current = current or {}
    stale = stale_keys(current, desired)
    return {**{k: v for k, v in current.items() if k not in stale}, **desired}


# --- JSON with comments -------------------------------------------------------

def load_jsonc(text: str) -> tuple[dict, bool]:
    """Parse JSON that may contain comments and trailing commas.

    Comments become whitespace, so they never join two tokens. Returns the data
    and whether anything was dropped, so the caller can warn before rewriting
    the file as plain JSON.
    """
    def scan(src: str, on_code) -> str:
        """Copy string literals verbatim; let on_code handle everything else."""
        out, i, n = [], 0, len(src)
        while i < n:
            if src[i] == '"':
                j = i + 1
                while j < n and src[j] != '"':
                    j += 2 if src[j] == "\\" else 1
                out.append(src[i:j + 1])
                i = j + 1
            else:
                i = on_code(src, i, out)
        return "".join(out)

    def drop_comments(src, i, out):
        if src.startswith("//", i):
            end = src.find("\n", i)
            end = len(src) if end < 0 else end
        elif src.startswith("/*", i):
            end = src.find("*/", i + 2)
            if end < 0:
                raise json.JSONDecodeError("Unterminated comment", src, i)
            end += 2
        else:
            out.append(src[i])
            return i + 1
        out.append(" ")
        return end

    def drop_trailing_commas(src, i, out):
        if src[i] == ",":
            j = i + 1
            while j < len(src) and src[j].isspace():
                j += 1
            if j < len(src) and src[j] in "}]":
                return i + 1
        out.append(src[i])
        return i + 1

    stripped = scan(scan(text, drop_comments), drop_trailing_commas)
    data = json.loads(stripped) if stripped.strip() else {}
    return data, stripped != text


# --- writers ------------------------------------------------------------------

class Report:
    def __init__(self):
        self.lines: list[str] = []

    def add(self, agent, action, name):
        self.lines.append(f"{agent:<12} {action:<10} {name}")


def backup(path: Path):
    shutil.copy2(path, path.with_name(f"{path.name}.bak-{STAMP}"))


def sync_json(agent, path: Path, key: str, render, manifest, apply, report):
    if not path.parent.exists():
        report.add(agent, "skipped", f"({path.parent} not found)")
        return
    try:
        data, lossy = load_jsonc(path.read_text()) if path.exists() else ({}, False)
    except json.JSONDecodeError as exc:
        report.add(agent, "error", f"({path} is not valid JSON: {exc.msg}, line {exc.lineno}; left unchanged)")
        return
    servers = data.setdefault(key, {})
    changed = False
    skip = set(manifest.get("skip", {}).get(agent, []))
    for name, spec in manifest["servers"].items():
        if name in skip:
            continue
        desired = render(spec)
        if differs(servers.get(name), desired):
            report.add(agent, "add" if name not in servers else "update", name)
            servers[name] = merge_entry(servers.get(name), desired)
            changed = True
    for name in manifest["remove"]:
        if name in servers:
            report.add(agent, "remove", name)
            del servers[name]
            changed = True
    for name in sorted(set(servers) - set(manifest["servers"])):
        report.add(agent, "unmanaged", name)
    if changed and lossy:
        report.add(agent, "warning", f"(comments in {path.name} are dropped on write; a backup is kept)")
    if changed and apply:
        if path.exists():
            backup(path)
        path.write_text(json.dumps(data, indent=2) + "\n")
        os.chmod(path, 0o600)


def opencode_config(report) -> Path | None:
    """The global OpenCode file to manage. OpenCode merges both if both exist."""
    base = HOME / ".config" / "opencode"
    json_path, jsonc_path = base / "opencode.json", base / "opencode.jsonc"
    if json_path.exists() and jsonc_path.exists():
        report.add("opencode", "error", "(both opencode.json and opencode.jsonc exist; merge them into one)")
        return None
    return jsonc_path if jsonc_path.exists() else json_path


# --- Codex TOML -----------------------------------------------------------------

TOML_KEY_PART = re.compile(r'\s*(?:"((?:[^"\\]|\\.)*)"|\'([^\']*)\'|([A-Za-z0-9_-]+))\s*')


def toml_table_key(line: str) -> list[str] | None:
    """Dotted key of a `[table]` or `[[array]]` header line, or None if not a header."""
    m = re.match(r"\s*\[\[?(.*?)\]\]?\s*(?:#.*)?$", line)
    if not m:
        return None
    body, parts, pos = m.group(1), [], 0
    while True:
        part = TOML_KEY_PART.match(body, pos)
        if not part or part.end() == pos:
            return None
        basic, literal, bare = part.groups()
        if basic is not None:
            try:  # TOML escapes (\U0000XXXX, ...) differ from JSON's
                parts.append(tomllib.loads(f'k = "{basic}"')["k"])
            except tomllib.TOMLDecodeError:
                return None
        else:
            parts.append(literal if literal is not None else bare)
        pos = part.end()
        if pos == len(body):
            return parts
        if body[pos] != ".":
            return None
        pos += 1


def codex_server_of(line: str) -> str | None:
    key = toml_table_key(line)
    return key[1] if key and len(key) >= 2 and key[0] == "mcp_servers" else None


def toml_key(key: str) -> str:
    return key if re.fullmatch(r"[A-Za-z0-9_-]+", key) else json.dumps(key)


def toml_value(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value)  # JSON escapes are valid TOML basic-string escapes
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{toml_key(k)} = {toml_value(v)}" for k, v in value.items()) + " }"
    raise TypeError(f"cannot write {type(value).__name__} to TOML")


def codex_block(path: list[str], entry: dict) -> str:
    """A `[mcp_servers.<name>]` table, with nested dicts as sub-tables."""
    lines = ["[" + ".".join(toml_key(p) for p in path) + "]"]
    lines += [f"{toml_key(k)} = {toml_value(v)}" for k, v in entry.items() if not isinstance(v, dict)]
    text = "\n".join(lines) + "\n"
    for k, v in entry.items():
        if isinstance(v, dict):
            text += "\n" + codex_block([*path, k], v)
    return text


def without_empty_servers(doc: dict) -> dict:
    return {k: v for k, v in doc.items() if not (k == "mcp_servers" and v == {})}


def sync_codex(manifest, apply, report):
    agent, path = "codex", HOME / ".codex" / "config.toml"
    if not path.exists():
        report.add(agent, "skipped", f"({path} not found)")
        return
    text = path.read_text()
    try:
        original = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        report.add(agent, "error", f"({path} is not valid TOML: {exc}; left unchanged)")
        return
    current = original.get("mcp_servers", {})
    replace, entries = set(), {}
    for name, spec in manifest["servers"].items():
        desired = render_codex(spec)
        if differs(current.get(name), desired):
            report.add(agent, "add" if name not in current else "update", name)
            replace.add(name)
            entries[name] = merge_entry(current.get(name), desired)
    for name in manifest["remove"]:
        if name in current:
            report.add(agent, "remove", name)
            replace.add(name)
    # Codex app-provided servers (node_repl, cua_repl, ...) are reported, not touched.
    for name in sorted(set(current) - set(manifest["servers"]) - set(manifest["remove"])):
        report.add(agent, "unmanaged", name)
    if not replace or not apply:
        return
    out, skipping = [], False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("["):
            skipping = codex_server_of(line) in replace
        if not skipping:
            out.append(line)
    blocks = "\n".join(codex_block(["mcp_servers", n], e) for n, e in entries.items())
    new = "".join(out).rstrip("\n") + "\n\n" + blocks
    # Write only if the result is exactly the original with the targeted servers
    # changed. This refuses edits that would touch anything else, such as
    # header-like text inside a multi-line string, and servers defined in a form
    # this editor can't change (inline tables, dotted keys).
    expected = copy.deepcopy(original)
    servers = expected.setdefault("mcp_servers", {})
    for name in replace:
        servers.pop(name, None)
    servers.update(copy.deepcopy(entries))
    try:
        result = tomllib.loads(new)
    except tomllib.TOMLDecodeError as exc:
        report.add(agent, "error", f"(edit would produce invalid TOML: {exc}; left unchanged)")
        return
    if without_empty_servers(result) != without_empty_servers(expected):
        report.add(agent, "error", f"(could not safely edit {', '.join(sorted(replace))} in config.toml; left unchanged)")
        return
    backup(path)
    path.write_text(new)
    os.chmod(path, 0o600)


# --- Claude Code ------------------------------------------------------------------

def claude_mcp(args: list[str], name: str):
    """Run `claude mcp ...`. On failure report only the action, server, and exit code.

    Output is never echoed. Arguments never contain tokens: Claude Code gets
    them through a headersHelper.
    """
    result = subprocess.run(["claude", "mcp", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise ClaudeError(f"claude mcp {args[0]} {name} failed (exit {result.returncode})")


class ClaudeError(Exception):
    pass


def sync_claude(manifest, apply, report):
    agent = "claude"
    if not shutil.which("claude"):
        report.add(agent, "skipped", "(claude CLI not found)")
        return
    config = HOME / ".claude.json"
    current = json.loads(config.read_text()).get("mcpServers", {}) if config.exists() else {}
    for name, spec in manifest["servers"].items():
        desired = render_claude(spec)
        if not differs(current.get(name), desired):
            continue
        report.add(agent, "add" if name not in current else "update", name)
        if not apply:
            continue
        entry = merge_entry(current.get(name), desired)
        if entry.get("headers"):
            # Headers would have to go through argv; refuse rather than risk a leak.
            report.add(agent, "error", f"({name}: static headers are not passed on the command line; "
                                       "use bearer_keychain_account)")
            continue
        try:
            if name in current:
                claude_mcp(["remove", name, "-s", "user"], name)
            claude_mcp(["add-json", name, json.dumps(entry), "-s", "user"], name)
        except ClaudeError as exc:
            note = "; it was removed and must be re-added: rerun --apply" if name in current else ""
            report.add(agent, "error", f"({exc}{note})")
    for name in manifest["remove"]:
        if name in current:
            report.add(agent, "remove", name)
            if apply:
                try:
                    claude_mcp(["remove", name, "-s", "user"], name)
                except ClaudeError as exc:
                    report.add(agent, "error", f"({exc})")
    for name in sorted(set(current) - set(manifest["servers"]) - set(manifest["remove"])):
        report.add(agent, "unmanaged", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    args = parser.parse_args()

    manifest = load_manifest()
    report = Report()
    sync_claude(manifest, args.apply, report)
    sync_codex(manifest, args.apply, report)
    sync_json("cursor", HOME / ".cursor" / "mcp.json", "mcpServers", render_cursor, manifest, args.apply, report)
    opencode = opencode_config(report)
    if opencode:
        sync_json("opencode", opencode, "mcp", render_opencode, manifest, args.apply, report)
    sync_json("antigravity", HOME / ".gemini" / "config" / "mcp_config.json", "mcpServers", render_antigravity, manifest, args.apply, report)

    changes = [l for l in report.lines if l.split()[1] in ("add", "update", "remove")]
    errors = [l for l in report.lines if l.split()[1] == "error"]
    for line in report.lines:
        print(line)
    print()
    if errors:
        print(f"{len(errors)} change(s) not made because of errors above.")
    if not changes:
        print("All agents match mcp/servers.json.")
    elif args.apply:
        print(f"Applied {len(changes) - len(errors)} change(s). Backups: *.bak-{STAMP}")
    else:
        print(f"Dry run: {len(changes)} change(s) pending. Re-run with --apply.")
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
