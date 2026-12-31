# Workflow and documentation preferences

- Update TODOs, docs, and contribution guidance in the same change, not as later cleanup. File expectations are in [repo-structure.md](repo-structure.md).
- Use `timb-in-repo-docs` for substantial docs, HTML docs under `docs/`, package READMEs, markdown-to-HTML conversion, or docs sweeps.
- Run `bun run validate` before pushing; push after validation when the user asked to ship.
- Follow the merge, branch protection, and stacked PR rules in [github-ci.md](github-ci.md).
- Follow GitHub CI failures and PR review comments until each is fixed or answered.
- Suggest `/timb-ship` for validation, push, CI monitoring, and review responses.
