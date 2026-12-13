---
name: timb-project-preferences
description: >-
  Opinionated defaults for creating, initializing, or standardizing a repo: stack, tooling, services, docs, deployment, and ops.
  Use for "set up the project", "standardize this repo", "apply my defaults", or "new app scaffold".
  Skip for established repos unless the user asks to migrate.
---

# Timb Project Preferences

Apply these defaults when the user hasn't chosen another stack. The user's preferences override them; existing project conventions win unless the user asks to migrate.

Use the latest stable dependencies and each framework's current conventions; never introduce deprecated patterns. Before using library- or version-sensitive APIs, check current docs per the repo's doc-fetching rule (for example `ctx7`/Context7).

## Workflow

1. Inventory existing conventions; keep intentional choices unless asked to standardize or migrate.
2. Read only the references the task needs.
3. Propose migration steps before broad or risky changes, or anything touching deploy, auth, database, or runtime.
4. Implement in small vertical slices, validating after each.
5. Keep `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `design.md`, docs, and TODOs matching the real repo state.

## References

- Repo shape, commands, lint/format, CI, agent and docs files, `.gitignore`: [repo-structure.md](references/repo-structure.md)
- Frontend framework choice, TypeScript, UI, state, tests: [frontend.md](references/frontend.md)
- AI/model stack: [ai-stack.md](references/ai-stack.md)
- Auth, database, ORM, storage, env, `dev:wipe`: [backend-data.md](references/backend-data.md)
- Go and Python: [optional-runtimes.md](references/optional-runtimes.md)
- Analytics, flags, notifications, email, payments, sandboxing: [product-services.md](references/product-services.md)
- `design.md`, accessibility, SEO/GEO: [design-quality.md](references/design-quality.md)
- License, privacy, terms, GDPR: [compliance.md](references/compliance.md)
- Queues, caching, abuse controls, Sentry/logging, backups, E2E, malware scanning: [reliability-observability.md](references/reliability-observability.md)
- Railway, Docker, deploy config: [deployment-ops.md](references/deployment-ops.md)
- Docs upkeep and shipping: [workflow-docs.md](references/workflow-docs.md)

## Other skills

- `grill-with-docs` (when installed): interrogate fuzzy domain language, product plans, or architecture before building.
- `timb-test-strategy`: add, review, or standardize test layers (unit, integration, API, DB, E2E, CI, AI evals).
- `timb-upstream-sync`: rebase or merge upstream while preserving both sides' intent.
