---
name: timb-test-strategy
description: >-
  Testing strategy for adding, reviewing, and improving meaningful tests. Use
  when asked to increase coverage, add tests, review existing tests, set up test
  commands or GitHub Actions, design unit/integration/E2E/API/DB tests, or add
  evals for AI and agent workflows. Also use when an agent needs guidance on
  what to test, how to structure tests, or how to investigate failing tests.
---

# Timb test strategy

Test behavior deeply enough to trust the system. "Tests should be coupled to the behavior of code and decoupled from the structure of code." (Kent Beck)

Act on this skill when the user asks to add or improve tests; use it as guidance when another workflow needs testing judgment.

## 1. Inspect first

- Read `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, README test docs, package manifests, Go modules, and `.github/workflows/`.
- Discover existing test tools, commands, fixtures, seed logic, CI behavior, and naming conventions. Follow them unless they are weak, missing, deprecated, or conflict with the request.
- Check current docs before using framework or library APIs. Prefer latest stable dependencies and current APIs; do not introduce deprecated patterns.

## 2. Plan the test slice

For non-trivial work, write a brief plan: the behavior contract, the layer (unit, integration, API, DB, E2E, eval), happy/edge/error/permission/state-transition cases, fixtures and cleanup, and what failure would prove the product logic wrong.

For bug fixes, use red-green: write or identify a failing test that proves the bug before fixing it.

## 3. Test behavior, not structure

Assert externally meaningful behavior:

- caller-visible inputs and outputs
- persisted records, DB constraints, transactions, and migrations
- HTTP status, bodies, headers, auth, permissions, and rate/error behavior
- emitted events, jobs, messages, emails, webhooks, files, and logs when they are the contract
- rendered UI, navigation, accessibility-relevant state, and user-visible errors
- agent task outcomes, tool traces, artifacts, and success criteria

Avoid tests that only prove choreography: asserting a helper was called when the call is not the contract; brittle checks on private structure, incidental call order, snapshots, CSS classes, or object shapes callers do not rely on; coverage inflation with low-value assertions.

Testing internals is a last resort, for complex or safety-critical logic that cannot be reached through the public surface without absurd setup.

## 4. Choose the right layers

- JS/TS: Vitest for unit, component, and integration tests unless the repo has a stronger established choice. Browser E2E: Playwright.
- Go: `go test`, with external `_test` packages whenever possible; same-package tests only for internals that cannot reasonably be tested externally.
- Unit: pure logic, branching, validation, transformations, serializers, authorization decisions below the API boundary, error handling.
- Integration: real wiring of APIs, databases, auth/session stores, queues, object storage, webhooks, migrations, and service boundaries.
- E2E: critical user workflows only, kept focused and stable. Unit and integration tests carry most branch coverage.
- Evals for AI and agent workflows: exercise representative tasks, tool use, traces, artifacts, success criteria, regressions, and failure modes, not just prompt plumbing.

## 5. Infrastructure and auth

- Prefer real infrastructure (Docker, service containers, emulators, isolated test DBs) when behavior depends on real semantics such as SQL constraints, transactions, queues, storage permissions, or external APIs.
- Cover authenticated, unauthenticated, unauthorized, expired session, role, and tenant isolation paths where relevant.
- For E2E, add deterministic seed logic, realistic test accounts, login/session helpers, and reset commands. Cover the real login flow once, then reuse storage state.
- Use unique namespaces and deterministic fixtures.
- Clean up aggressively, especially persistent or costly resources (cloud projects, repos, users, buckets, sandboxes, eval artifacts): teardown, idempotent cleanup, TTLs, and removal of leftovers from failed runs.

## 6. Mocks and test doubles

Doubles protect the test boundary; they must not replace the logic under test.

- Good: fake clocks, UUIDs, randomness, and timers; test HTTP servers; fake email/payment/analytics clients when the provider is not under test; controllable external failures; in-memory stores only when their semantics match the contract; safety fences around costly or destructive side effects in evals.
- Bad: mocks that return exactly the asserted value; bypassing auth where auth is part of the behavior; replacing an agent workflow with a stubbed answer and calling it an eval.

## 7. Coverage and scenarios

- Aim for the highest meaningful coverage without pointless tests. No universal percentage.
- Preserve existing thresholds; add new ones only when the suite is mature enough that they protect quality.
- Use coverage reports to find untested behavior, branches, and error paths.
- Cover important usage scenarios from the caller's perspective, always including error cases: invalid input, missing resources, permission denial, dependency failure, timeout/cancelation, duplicate/retry/idempotency, partial failure.
- Add concurrency and race tests where code can be called concurrently or retried.

## 8. Test intent comments

Start each new test file or major suite with a short comment on the business behavior under test and why it matters. For agent evals this is mandatory: state the goal, what success means, the failure modes guarded against, and which tools or external resources may be touched. Do not narrate obvious mechanics.

## 9. Commands, CI, and docs

- Prefer layer-specific commands (`test:unit`, `test:integration`, `test:e2e`, `test:eval`) plus a fast default `test` or `validate` when feasible. Slow, costly, destructive, or external suites need explicit commands, labels, schedules, or secrets.
- If the repo lacks a credible CI path for the new layer, propose GitHub Actions; add it only when the user asks. In CI, unit and core integration tests run by default; E2E is gated or auto-skips when browsers, Docker, secrets, or services are missing; fast regression evals run with tight budgets while slow or costly evals stay behind explicit triggers. Skips must say in logs what was unavailable.
- Update README/CONTRIBUTING/test docs when the developer contract changes (layers, commands, CI, env vars, services, seed/login setup, skip behavior, eval artifacts), not per test case.

## 10. When tests fail

A failing test is evidence, not an instruction to weaken it. Confirm intended behavior from docs, code, the request, or existing callers; decide whether product logic, setup, fixture, assertion, environment, or dependency is wrong. Fix the code for real bugs; fix the test when its contract is invalid or setup unrealistic. Loosen, skip, or delete a test only when you can explain why its contract was wrong or the layer is intentionally unavailable.

Report which layers changed, what behavior is now covered, which commands passed, and meaningful remaining gaps.
