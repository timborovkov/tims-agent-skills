---
name: timb-agent-setup
description: >-
  Use when the user asks to sync, repair, audit, or clean up their local agent
  setup: skills, MCP servers, CLIs, and sign-ins across Claude Code, Codex,
  Cursor/Grok Build, OpenCode, and Antigravity.
disable-model-invocation: true
---

# Timb Agent Setup

Make every local agent share one set of skills, MCP servers, and CLIs, then
report what still needs the user. Rerun it after pulling this repository, after
installing a tool or skill, or whenever sign-ins start failing.

## Principles

- **One source of truth.** Skills live once in `~/.agents/skills` (third-party)
  or this repository (`timb-*`) and are symlinked into each agent. MCP servers
  come from `mcp/servers.json`. Never hand-edit one agent's copy.
- **CLI plus skill beats MCP** when a CLI exists: one sign-in serves every agent,
  and it costs less context. Keep MCP for services without a CLI and for
  claude.ai chat or mobile, which cannot run a CLI.
- **Never print, log, or commit tokens.** Tokens live in the macOS Keychain under
  service `tims-agent-skills`.
- Do not delete skills, plugins, or servers the manifest does not name. Report
  them and let the user decide. Prefer moving to `~/.Trash` over `rm -rf`.

## Workflow

Resolve the repository from this skill's real path:

```bash
REPO="$(cd "$(dirname "$(realpath <skill-dir>/SKILL.md)")/.." && pwd)"
```

1. **Repository state.** Run `git -C "$REPO" status --short --branch` and
   `git -C "$REPO" fetch --quiet`. Report whether the checkout is behind or dirty.
   Pull only if the user asked to update.

2. **Skills.**
   ```bash
   "$REPO/scripts/install.sh"
   "$REPO/scripts/sync-global-skills.sh" --dry-run
   ```
   Show the dry run. Apply with `sync-global-skills.sh` unless it reports a
   conflict. Then check that no agent skill directory has broken links:
   `find <dir> -maxdepth 1 -type l ! -exec test -e {} \; -print`.

3. **MCP servers.**
   ```bash
   python3 "$REPO/scripts/sync-mcp.py"          # dry run
   python3 "$REPO/scripts/sync-mcp.py" --apply  # when the user agrees or asked to sync
   ```
   Report "unmanaged" servers. Ask before adding one to the manifest or its
   `remove` list.

4. **Health.** Run each available check and collect servers that fail or need
   sign-in:
   ```bash
   claude mcp list
   codex mcp list
   opencode mcp list
   ```
   For Claude Code, separate the user's servers from `plugin:*` servers (owned
   by claude.ai plugins) and `claude.ai *` connectors (owned by the account).

5. **CLIs.** For each CLI the skills rely on, report installed, version, and
   signed-in state. Do not sign in on the user's behalf.

   | CLI | Signed-in check | Pairs with |
   |---|---|---|
   | `railway` | `railway whoami` | `use-railway` |
   | `cf` | `cf auth whoami` | Cloudflare skills |
   | `gh` | `gh auth status` | `timb-ship`, `timb-diff-review` |
   | `colab` | `colab --help` | `colab-operator` |
   | `treg` | `treg --help` | `treg` |
   | `gws` (optional) | `gws auth status` | Google Workspace skills |

6. **Duplicates and leftovers.** Look for the same skill reachable twice in one
   agent, for example a `plugin:name` copy beside a symlinked copy, and for MCP
   servers that duplicate a CLI the user prefers. Report them; do not remove
   account-owned plugins or connectors yourself.

## Report

End with one table: agent, skills OK, MCP servers OK, needs sign-in. Then list
the exact commands the user must run, such as `codex mcp login cloudflare` or
`opencode mcp auth coderabbit`, and the claude.ai changes only the user can make
(Customize → Plugins, Settings → Connectors). Say which steps ran in dry-run
mode only.
