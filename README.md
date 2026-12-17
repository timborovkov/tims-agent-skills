# tims-agent-skills

Reusable agent skills for coding, design, writing, and shipping. This repository
owns the `timb-*` workflows and links them into Claude Code, Cursor, Codex,
OpenCode, Hermes, and Antigravity. Third-party skills stay with their upstream
publishers.

The `timb-` prefix identifies the collection. Skills use the invoking user's
context; personal history and machine-specific settings belong outside them.

## Start here

```bash
./scripts/install.sh
```

Run from a stable checkout. The installer links each top-level skill into the
supported tools, repairs stale links, and refuses to overwrite regular files or
directories. Re-running it is safe.

| Tool | Skill directory |
|---|---|
| Shared discovery | `~/.agents/skills` |
| Claude Code | `~/.claude/skills` |
| Cursor | `~/.cursor/skills` |
| Codex | `~/.codex/skills` |
| OpenCode | `~/.config/opencode/skills` |
| Hermes, when installed | `~/.hermes/skills` |
| Antigravity, when installed | `~/.gemini/config/skills` |

From a Codex worktree, the installer falls back to
`~/Desktop/Projects/tims-agent-skills`, or the old `personal-skills` name. Set
`PERSONAL_SKILLS_SOURCE_DIR` to use another checkout.

After pulling updates or changing skills in another tool, run:

```bash
./scripts/install.sh
./scripts/sync-global-skills.sh --dry-run
./scripts/sync-global-skills.sh
```

The sync script links every tool to one copy of each skill and refuses to merge
two real copies with the same name.

MCP servers are shared the same way. [`mcp/servers.json`](mcp/servers.json)
lists them, and `scripts/sync-mcp.py` writes that list into Claude Code, Codex,
Cursor, OpenCode, and Antigravity (dry run by default, `--apply` to write). Tokens
come from the macOS Keychain, never from this repository:

```bash
security add-generic-password -U -s tims-agent-skills -a treg -w
python3 scripts/sync-mcp.py --apply
```

Claude Code reads the token from the Keychain itself, through a
`headersHelper`. It runs helpers only in folders you have trusted, so treg won't
sign in from an untrusted folder. The other agents keep the token in their
config file, readable only by you.

The script stops with an error, and leaves that agent's file alone, when it
can't edit a config safely. Its tests run with
`python3 -m unittest discover -s scripts/tests`.

To do all of this and check sign-ins in one go, run `/timb-agent-setup` in Claude
Code or `$timb-agent-setup` in Codex.

More docs:

- [Recommended third-party skills, MCP servers, and tools](RECOMMENDED.md)
- [Install in cloud agents](CLOUD-INSTALL.md)

## Skills in this repository

| Skill | Use it for |
|---|---|
| [timb-agent-setup](timb-agent-setup/SKILL.md) | Sync skills, MCP servers, and CLIs across every local agent and report what needs sign-in. |
| [timb-ship](timb-ship/SKILL.md) | Finish a change: cleanup, review, validation, docs, commit, PR, and CI/review follow-through. |
| [timb-diff-review](timb-diff-review/SKILL.md) | Read-only review of introduced defects, with severity, confidence, and file evidence. |
| [timb-document-release](timb-document-release/SKILL.md) | Refresh every maintained documentation surface for a release. |
| [timb-handoff-and-follow-up](timb-handoff-and-follow-up/SKILL.md) | Save context, evidence, constraints, and next steps for another session. |
| [timb-in-repo-docs](timb-in-repo-docs/SKILL.md) | Write repository docs and READMEs, or review their structure. |
| [timb-project-preferences](timb-project-preferences/SKILL.md) | Apply project setup defaults for the stack, infrastructure, design, and workflow. |
| [timb-test-strategy](timb-test-strategy/SKILL.md) | Choose meaningful tests and verification across application and AI systems. |
| [timb-untangle-codebase](timb-untangle-codebase/SKILL.md) | Perform an explicitly requested structural cleanup of a whole codebase. |
| [timb-upstream-sync](timb-upstream-sync/SKILL.md) | Merge or rebase upstream while preserving both sides' intent. |
| [timb-finnish](timb-finnish/SKILL.md) | Write, translate, proofread, and naturalize Finnish. |
| [timb-writing](timb-writing/SKILL.md) | Draft and line-edit English emails, reports, and essays. |
| [timb-unslop](timb-unslop/SKILL.md) | Cut AI tells from English prose with a numbered rule list. Other writing skills apply it. |
| [timb-technical-writing](timb-technical-writing/SKILL.md) | Write or review docs, RFCs, READMEs, PR descriptions, and commit messages against a layered style standard. |
| [timb-scope](timb-scope/SKILL.md) | Critique or rewrite the structure of a draft, from its opening to its ending. |
| [timb-x](timb-x/SKILL.md) | Draft and edit X posts, replies, threads, and content plans. |

Agent setup, ship, handoff, document release, and untangle run only when you call them.
The other skills load on their own when a request matches.

## Add a skill

Create a top-level `timb-<name>/` folder with a `SKILL.md`, plus optional
`references/`:

```yaml
---
name: timb-example
description: Use when <the request that should trigger it>. Skip <near misses>.
---
```

Write the workflow beneath the frontmatter, add any supporting files, and run
`./scripts/install.sh`. Check the generated links before committing. Keep skill
instructions portable and put local account details in user or project context.
