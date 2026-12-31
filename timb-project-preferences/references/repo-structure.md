# Repo structure preferences

- Monorepo with Bun (runtime and package manager), Bun workspaces, and Turbo.
- Pin one stable Bun version in `package.json` (`packageManager` and `engines.bun`), CI, Docker, and deploy config. Commit `bun.lock`; CI uses `bun install --frozen-lockfile`.
- TypeScript only for JavaScript-family code: `.ts`/`.tsx` and typed config files, no `.js`/`.jsx` when a TypeScript option exists. Keep unavoidable JS wrappers tiny and justified.
- Commands: `bun run validate` (full local gate), `bun run test`, plus focused lint, format check, typecheck, build, and app-specific commands.
- Strict ESLint for TypeScript/React/Next.js; lint errors fail CI, no warning-only drift, narrowly scoped disables only with a reason.
- Prettier enforced: config, ignore file, check command in `bun run validate`, optional write command.
- GitHub Actions CI runs the same commands as local: lockfile-enforced install, lint, Prettier check, typecheck, tests, and build, all before merge. Which tests run for which branch is in [github-ci.md](github-ci.md).
- `AGENTS.md` for agent instructions; `CLAUDE.md` as an alias or near-identical companion, including the contribution workflow.
- Root `README.md` (mandatory): purpose, project structure, apps/packages, setup, commands, environment handling, tests, docs entry points, deployment shape, contribution flow. READMEs for major packages/apps too.
- `CONTRIBUTING.md` (mandatory for non-trivial repos): setup, commands, branch/PR flow, validation, CI, review responses, docs/TODO rules, release/deploy notes.
- `design.md` for product/design-system direction.
- `docs/` for concise, visual HTML docs: briefs, guides, explainers, architecture, internal references.
- `TODO.md` with clear open sections and compact/collapsed done items.
- `.gitignore` covering generated/build/cache output, secrets, logs, local database/storage files, and agent/tool state (`.claude/`, `.codex/`, `.cursor/`, `.opencode/`, `worktrees/`, `.worktrees/`) unless a specific config file is intentionally tracked.
