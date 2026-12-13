# Optional runtime preferences

Most projects stay TypeScript-first. Go and Python are optional, not default.

## Go

- Use the latest stable Go at project creation, then pin it in `go.mod`, CI, Docker, and docs.
- Prefer Fiber when a Go web service is warranted, with deliberate middleware: panic recovery, request ID, structured logging, timeout, CORS, security headers, compression when useful, rate limiting where exposed, auth/session where applicable, and centralized error handling.
- GORM for database access by default.
- Strict `golangci-lint`: complexity limits, error handling, unused/dead code, formatting/imports, security checks, no warning-only drift in CI.
- Validation runs `go test ./...` and `golangci-lint run`.

## Python

- Mostly for small scripts unless the project explicitly needs a Python service.
- Use the latest stable Python at project creation, then pin it in `.python-version`, CI, Docker, and docs.
- Isolated environment: prefer `uv`/`pyproject.toml`; otherwise document `.venv` creation and activation.
- Ruff for lint/format, plus pyright or mypy once scripts grow beyond trivial glue. Keep scripts small, typed where useful, and runnable from documented commands.
- Validation runs lint/format checks, type checks when configured, and tests when behavior is non-trivial.
