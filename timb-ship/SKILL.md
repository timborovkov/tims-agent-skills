---
name: timb-ship
description: >-
  Use when the user asks to ship, finish, or land a change, or for one step of
  that: cleanup, validation, commit, push, PR, or CI and review follow-up.
disable-model-invocation: true
---

# Timb Ship

A full shipping request authorizes the normal commit, push, PR, and review-response workflow; respect any narrower endpoint the user gives, and do not ask again for steps already authorized. A cleanup-only or review-only request does not authorize shipping. Do not merge, publish packages, or deploy unless requested.

## Establish scope

Read repository instructions, contribution guidance, package scripts, and CI, and use the repo's own commands and conventions rather than assuming a package manager or branch name. Inspect the worktree and branch; preserve unrelated user work. Review the effective change (committed branch changes, staged/unstaged edits, relevant untracked files) against the default branch's merge base. Exclude generated, vendor, build, lockfile, and agent-state content from cleanup.

## Clean up and review

Apply behavior-preserving cleanup within the change: dead private code, redundant comments, duplication, unnecessary indirection, needlessly complex logic. Optimize clarity, not line count. No findings file or per-finding approval for in-scope work. Similar names do not prove equivalent behavior.

- Do structural refactoring only when explicitly requested or a demonstrated blocker; then suggest `/timb-untangle-codebase` rather than refactoring the whole repo. Report broader improvements separately.
- Preserve public exports, signatures, externally consumed data shapes, and APIs unless changing them is the task. No in-repo callers does not prove a public API is unused. Update all consumers for private renames.
- Confirm meaningful behavior coverage before risky refactors (see timb-test-strategy).
- Use timb-diff-review for a final review; fix verified introduced defects, then rerun affected checks.
- Run react-doctor for React/Next changes when available.

If a specialist skill or tool is unavailable, do its relevant work directly and report any material verification limitation rather than pretending it ran.

## Verify and document

Run required project gates, preferring a single validate script such as `bun run validate` when defined, otherwise the documented format, lint, typecheck, test, and build checks for the change. Use timb-test-strategy for substantial testing work. Prove and report pre-existing failures; do not hide them or repair unrelated code. Stop shipping if a required gate stays unresolved, unless the user accepts a documented pre-existing failure. Do not expand verification without cause.

Update affected docs and TODO/status files from evidence, preserving their formats; for a repository-wide docs refresh, suggest `/timb-document-release`. Inspect the final diff and `git diff --check` for unrelated files, secrets, stale comments, and unmet project requirements such as localization.

## Commit, push, and open the PR

Stage only intended files, commit in the repository's style, and push the feature branch. Never force-push a shared default branch; use `--force-with-lease` only for an authorized history rewrite. Do not bypass hooks. Use timb-upstream-sync when integration is needed.

Create or update the PR with the concrete problem, resulting behavior, and relevant validation, using the repository template when present. With `gh`, pass multiline text through `--body-file`.

## Follow through

Monitor checks for the latest pushed commit. Investigate failing logs, fix in-scope causes, rerun, and push. Triage review and bot comments as fixed, already handled, not applicable, or disagree with concise evidence; reply and resolve only within the authorized workflow and only when actually handled.

Continue until required checks are green and actionable reviews are handled, or a concrete blocker needs user input. Report infrastructure failures, unavailable checks, conflicting requirements, or external approvals rather than looping. Honor requests to stop earlier. Do not merge.

Report what changed, validation, commit/PR links, and outstanding checks or blockers.
