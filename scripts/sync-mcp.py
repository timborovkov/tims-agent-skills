#!/usr/bin/env python3
"""Render mcp/servers.json into every installed agent's MCP config.

Dry run by default; pass --apply to write. Only servers named in the manifest
(`servers` and `remove`) are touched; anything else in a config is reported as
unmanaged and left alone. Changed files are backed up next to the original.

Tokens are read from the macOS Keychain:
  security add-generic-password -U -s tims-agent-skills -a <account> -w
"""
from __future__ import annotations

import argparse
import json
import os
import re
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


def load_manifest() -> dict:
    data = json.loads(MANIFEST.read_text())
    for name, spec in data["servers"].items():
        if ("url" in spec) == ("command" in spec):
            sys.exit(f"error: server {name} needs exactly one of url or command")
        account = spec.pop("bearer_keychain_account", None)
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

def render_claude(spec):
    if "url" in spec:
        return {"type": "http", "url": spec["url"], **({"headers": spec["headers"]} if "headers" in spec else {})}
    return {"type": "stdio", "command": spec["command"], "args": spec.get("args", []), "env": {}}


def render_cursor(spec):
    if "url" in spec:
        return {"url": spec["url"], **({"headers": spec["headers"]} if "headers" in spec else {})}
    return {"command": spec["command"], "args": spec.get("args", [])}


def render_opencode(spec):
    if "url" in spec:
        return {"type": "remote", "url": spec["url"], **({"headers": spec["headers"]} if "headers" in spec else {})}
    return {"type": "local", "command": [spec["command"], *spec.get("args", [])]}


def render_antigravity(spec):
    if "url" in spec:
        return {"url": spec["url"], **({"headers": spec["headers"]} if "headers" in spec else {})}
    command = shutil.which(spec["command"]) or spec["command"]
    return {"command": command, "args": spec.get("args", []), "env": {"PATH": gui_path()}}


def render_codex(spec):
    if "url" in spec:
        entry = {"url": spec["url"]}
        if "headers" in spec:
            entry["http_headers"] = spec["headers"]
        return entry
    return {"command": spec["command"], "args": spec.get("args", [])}


# Keys that describe how to reach a server. A managed entry owns all of them, so a
# stale one (e.g. `command` left behind after switching to `url`) is removed.
TRANSPORT_KEYS = {"type", "url", "command", "args", "headers", "http_headers", "env", "environment"}


def differs(current: dict | None, desired: dict) -> bool:
    """True when a managed key differs or a stale transport key is present.

    A missing key equals an empty dict or list.
    """
    if current is None:
        return True
    if any(k in TRANSPORT_KEYS and k not in desired for k in current):
        return True
    return any(current.get(k, type(v)() if isinstance(v, (dict, list)) else None) != v
               for k, v in desired.items())


def merge_entry(current: dict | None, desired: dict) -> dict:
    """Replace the transport, keep unrelated keys such as `enabled` or `timeout`."""
    kept = {k: v for k, v in (current or {}).items() if k not in TRANSPORT_KEYS}
    return {**kept, **desired}


def load_jsonc(text: str) -> tuple[dict, bool]:
    """Parse JSON that may contain comments and trailing commas.

    Returns the data and whether anything (comments, trailing commas) was dropped,
    so the caller can warn before rewriting the file as plain JSON.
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
            return len(src) if end < 0 else end
        if src.startswith("/*", i):
            end = src.find("*/", i + 2)
            return len(src) if end < 0 else end + 2
        out.append(src[i])
        return i + 1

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
        report.add(agent, "error", f"({path} is not valid JSON: line {exc.lineno}; left unchanged)")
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
        parts.append(json.loads(f'"{basic}"') if basic is not None else literal if literal is not None else bare)
        pos = part.end()
        if pos == len(body):
            return parts
        if body[pos] != ".":
            return None
        pos += 1


def codex_server_of(line: str) -> str | None:
    key = toml_table_key(line)
    return key[1] if key and len(key) >= 2 and key[0] == "mcp_servers" else None


def codex_block(name, entry) -> str:
    q = json.dumps
    lines = [f"[mcp_servers.{name}]"]
    if "url" in entry:
        lines.append(f"url = {q(entry['url'])}")
    else:
        lines.append(f"command = {q(entry['command'])}")
        lines.append("args = [" + ", ".join(q(a) for a in entry["args"]) + "]")
    if entry.get("http_headers"):
        lines.append("")
        lines.append(f"[mcp_servers.{name}.http_headers]")
        lines += [f"{k} = {q(v)}" for k, v in entry["http_headers"].items()]
    return "\n".join(lines) + "\n"


def sync_codex(manifest, apply, report):
    agent, path = "codex", HOME / ".codex" / "config.toml"
    if not path.exists():
        report.add(agent, "skipped", f"({path} not found)")
        return
    text = path.read_text()
    current = tomllib.loads(text).get("mcp_servers", {})
    replace, append = set(), []
    for name, spec in manifest["servers"].items():
        desired = render_codex(spec)
        if differs(current.get(name), desired):
            report.add(agent, "add" if name not in current else "update", name)
            replace.add(name)
            append.append(codex_block(name, desired))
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
    new = "".join(out).rstrip("\n") + "\n\n" + "\n".join(append)
    # Refuse to write invalid TOML, or a file whose servers are not what we meant:
    # servers defined in a form we cannot edit (inline tables, dotted keys) survive.
    try:
        result = tomllib.loads(new).get("mcp_servers", {})
    except tomllib.TOMLDecodeError as exc:
        report.add(agent, "error", f"(edit would produce invalid TOML: {exc}; left unchanged)")
        return
    stale = [n for n in manifest["remove"] if n in result]
    wrong = [n for n in manifest["servers"] if n in replace and result.get(n) != render_codex(manifest["servers"][n])]
    if stale or wrong:
        report.add(agent, "error", f"(could not edit {', '.join(stale + wrong)} in config.toml; left unchanged)")
        return
    backup(path)
    path.write_text(new)
    os.chmod(path, 0o600)


def claude_mcp(args: list[str], name: str, stdin: str | None = None):
    """Run `claude mcp ...`. On failure report only the action, server, and exit code.

    Output is never echoed: it could contain a server's headers.
    """
    result = subprocess.run(["claude", "mcp", *args], input=stdin, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"error: claude mcp {args[0]} {name} failed (exit {result.returncode})")


def sync_claude(manifest, apply, report):
    agent = "claude"
    if not shutil.which("claude"):
        report.add(agent, "skipped", "(claude CLI not found)")
        return
    config = HOME / ".claude.json"
    current = json.loads(config.read_text()).get("mcpServers", {}) if config.exists() else {}
    for name, spec in manifest["servers"].items():
        desired = render_claude(spec)
        if differs(current.get(name), desired):
            report.add(agent, "add" if name not in current else "update", name)
            if apply:
                if name in current:
                    claude_mcp(["remove", name, "-s", "user"], name)
                # JSON goes through stdin so tokens never appear in argv or errors.
                claude_mcp(["add-json", name, "-", "-s", "user"], name, stdin=json.dumps(desired))
    for name in manifest["remove"]:
        if name in current:
            report.add(agent, "remove", name)
            if apply:
                claude_mcp(["remove", name, "-s", "user"], name)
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
        print(f"{len(errors)} agent config(s) left unchanged because of errors above.")
    if not changes:
        print("All agents match mcp/servers.json.")
    elif args.apply:
        print(f"Applied {len(changes)} change(s). Backups: *.bak-{STAMP}")
    else:
        print(f"Dry run: {len(changes)} change(s) pending. Re-run with --apply.")
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
