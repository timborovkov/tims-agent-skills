# Backend and data preferences

- Auth.js for authentication.
- Postgres as the default database; Drizzle ORM for TypeScript apps.
- Vector store: pgvector when needs are simple, relationally coupled, or operational simplicity matters; Qdrant when vector search is a first-class workload needing dedicated indexing/filtering.
- RustFS for S3-compatible bucket storage.
- A Zod-based env loader that validates and types env at process startup.

## `dev:wipe`

- Provide `bun run dev:wipe` to clear object storage, vectors, and database state, run migrations, and seed when seed data exists.
- It must hard-fail unless `ALLOW_DESTRUCTIVE_DEV_WIPE=true` and `NODE_ENV` is non-production. Example: `ALLOW_DESTRUCTIVE_DEV_WIPE=true NODE_ENV=development bun run dev:wipe`.
- Dev/staging only; it is not a backup strategy.
- Document the Railway-hosted flow: `railway login`, `railway link` to the web app, `railway ssh`, then run the command above inside the shell.
