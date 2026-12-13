# Deployment and operations preferences

- Railway for deployment by default. Install the Railway CLI following its official docs, run `railway setup agent` for agent support, and keep the `use-railway` skill available.
- Use Railway tooling (or `use-railway`) for deploys and production operations: status, build/runtime logs, metrics, variables, SSH, databases, domains, and service debugging.
- Railpack for Railway builds unless the project has a clear reason for a custom Dockerfile.
- A proper `railway.json` for each deployable service/app.
- Docker and `docker-compose.yml` for local dependencies and reproducible app/service runs.
- Deployment config matches local commands and pinned runtime versions.
