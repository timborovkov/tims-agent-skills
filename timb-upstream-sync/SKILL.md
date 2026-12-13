---
name: timb-upstream-sync
description: >-
  Safely syncs a feature branch with upstream/default branch using rebase or
  merge, resolves textual conflicts, preserves and implements the intent of
  upstream changes and current-branch changes, validates, tests, and ensures
  both sets of desired behavior persist in the combined version. Use for "rebase
  on main," "merge upstream," "sync with main," "resolve conflicts," "update
  this PR from upstream," or when upstream landed related behavior that the
  current branch must incorporate. Skip for unrelated ordinary feature work.
---

# Timb upstream sync

Integrate upstream without losing intent. Preserve and implement the meaning of upstream changes alongside the current branch; a green merge that drops or half-implements a requirement from either side is a failed merge. Run in order.

## 1. Establish the sync target

- Run `git status --short` first. Preserve unrelated user work; do not stash or rewrite it without explicit approval.
- Find the default branch from the remote's HEAD (or the repo's docs), falling back to the first existing `main`, `master`, `trunk`, or `develop`. Fetch the remote when available.
- Identify this branch's intent: `git diff --stat <base>...HEAD`, `git log --oneline --decorate <base>..HEAD`, changed tests/docs/TODOs, and issue/PR text (locally or via `gh`).
- Identify upstream intent since divergence: `git log --oneline HEAD..<upstream>`, `git diff --name-status HEAD..<upstream>`, and commits touching the same files, domain terms, migrations, routes, schemas, copy, env, CI, or tests.

## 2. Choose merge or rebase

Use the user's requested strategy, else the contribution guide's. Otherwise rebase local/private branches; merge shared or already-reviewed branches, branches whose merge commits carry meaning, or when PR discussion history matters.

## 3. Resolve semantically

Treat upstream changes as requirements to incorporate, not text to work around.

- Do not take ours/theirs wholesale unless the replaced side is truly obsolete. Read nearby code and tests before editing.
- Look past conflict markers: inspect related upstream commits even when Git merges cleanly, since this branch may need upstream's new patterns, invariants, migrations, copy, docs, or tests.
- Apply cross-cutting upstream requirements to this branch's new code. Example: if upstream added i18n, new UI text here must use the same message catalog instead of hardcoded strings. Likewise for changes to data shape, validation, permissions, env loading, model config, routes, copy conventions, loading states, or error handling.
- Keep this branch's intended behavior unless the user agrees it is obsolete, and make sure upstream behavior is actually integrated with this branch's code paths, tests, docs, and UI/API, not just conflict-free.
- Update tests to assert the integrated behavior, and docs/TODO/CHANGELOG when project-facing state changes.

When unsure which intent wins, check code, contribution docs, TODOs, and recent commits; ask only if the repo cannot settle it.

## 4. Validate and review

- Run the repo's documented gates (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, package scripts, CI): lockfile consistency, lint/format, typecheck, tests, or a single validate script when defined.
- Fix failures caused by the sync. Prove pre-existing failures with a base-branch check or prior logs and report them.
- Inspect `git diff` and `git diff --check`; confirm no conflict markers remain and that both sides' intended behavior exists and works where they interact.

## 5. Commit and push

Commit the result if needed in the repo's style. Push only when the user asked to push or ship; then, if rebased, use `--force-with-lease`, never plain force. Otherwise stop after the local commit and report.

## 6. Final report

Strategy and target branch, conflicts and semantic overlaps resolved, validation commands and results, docs/TODO updates, and push status with any reviewer/CI follow-up.
