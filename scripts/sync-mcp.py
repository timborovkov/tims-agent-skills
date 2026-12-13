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


def differs(current: dict | None, desired: dict) -> bool:
    """True when any managed key differs; a missing key equals an empty dict or list."""
    if current is None:
        return True
    return any(current.get(k, type(v)() if isinstance(v, (dict, list)) else None) != v
               for k, v in desired.items())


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
    data = json.loads(path.read_text()) if path.exists() else {}
    servers = data.setdefault(key, {})
    changed = False
    skip = set(manifest.get("skip", {}).get(agent, []))
    for name, spec in manifest["servers"].items():
        if name in skip:
            continue
        desired = render(spec)
        if differs(servers.get(name), desired):
            report.add(agent, "add" if name not in servers else "update", name)
            servers[name] = {**servers.get(name, {}), **desired}
            changed = True
    for name in manifest["remove"]:
        if name in servers:
            report.add(agent, "remove", name)
            del servers[name]
            changed = True
    for name in sorted(set(servers) - set(manifest["servers"])):
        report.add(agent, "unmanaged", name)
    if changed and apply:
        if path.exists():
            backup(path)
        path.write_text(json.dumps(data, indent=2) + "\n")
        os.chmod(path, 0o600)


CODEX_HEADER = re.compile(r'^\s*\[\s*mcp_servers\.(?:"([^"]+)"|([A-Za-z0-9_-]+))\s*[\].]')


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
            m = CODEX_HEADER.match(line)
            skipping = bool(m and (m.group(1) or m.group(2)) in replace)
        if not skipping:
            out.append(line)
    new = "".join(out).rstrip("\n") + "\n\n" + "\n".join(append)
    tomllib.loads(new)  # refuse to write invalid TOML
    backup(path)
    path.write_text(new)
    os.chmod(path, 0o600)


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
                    subprocess.run(["claude", "mcp", "remove", name, "-s", "user"], check=True, capture_output=True)
                subprocess.run(["claude", "mcp", "add-json", name, json.dumps(desired), "-s", "user"],
                               check=True, capture_output=True)
    for name in manifest["remove"]:
        if name in current:
            report.add(agent, "remove", name)
            if apply:
                subprocess.run(["claude", "mcp", "remove", name, "-s", "user"], check=True, capture_output=True)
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
    sync_json("opencode", HOME / ".config" / "opencode" / "opencode.json", "mcp", render_opencode, manifest, args.apply, report)
    sync_json("antigravity", HOME / ".gemini" / "config" / "mcp_config.json", "mcpServers", render_antigravity, manifest, args.apply, report)

    changes = [l for l in report.lines if l.split()[1] in ("add", "update", "remove")]
    for line in report.lines:
        print(line)
    print()
    if not changes:
        print("All agents match mcp/servers.json.")
    elif args.apply:
        print(f"Applied {len(changes)} change(s). Backups: *.bak-{STAMP}")
    else:
        print(f"Dry run: {len(changes)} change(s) pending. Re-run with --apply.")


if __name__ == "__main__":
    main()
