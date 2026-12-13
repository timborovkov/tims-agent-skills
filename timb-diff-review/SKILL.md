---
name: timb-diff-review
description: >-
  Read-only, high-signal review of the current branch or worktree against the
  merge base with the default branch. Finds introduced bugs, regressions,
  security and data risks, incomplete requirements, and meaningful test gaps,
  ranked P0-P3 with confidence and file/line evidence. Use for "review my
  changes," "review this diff/branch," "pre-merge review," or "check this PR."
  Does not fix findings unless separately asked.
---

# Timb diff review

Review the change, not the author. Optimize for defects the author would act on.

## Operating contract

- Stay read-only: do not edit, stage, revert, commit, push, or post remote comments. A review produces findings, not fixes.
- Fetches and diagnostics are evidence gathering. Do not install dependencies or run commands that need secrets or mutate external systems.
- Follow root and path-scoped `AGENTS.md`, `CLAUDE.md`, `REVIEW.md`, `CONTRIBUTING.md`, and equivalent guidance.
- Review only problems the selected change introduces, exposes, or materially worsens.
- Prefer silence over a speculative finding. Never invent a bug to look useful.

## 1. Resolve scope

Honor an explicit base, commit, file set, staged-only, uncommitted-only, or PR scope. Otherwise run:

```bash
<skill-dir>/scripts/review-scope.sh
```

The default scope is the merge base of the detected default branch and `HEAD` through the current working tree: committed branch changes plus staged and unstaged tracked changes. Inspect every untracked path the helper lists separately. It works on normal checkouts, linked worktrees, detached HEAD, and the default branch with local changes.

Use `--no-fetch` when refreshing the remote base is undesirable or unavailable, and `--base <ref>` when the user names a base. Report the base ref, merge-base SHA, dirty-state coverage, and any fetch fallback.

Stop with a short explanation when there is no diff. Being on the base branch is not a reason to stop if the worktree is dirty.

Use the emitted merge-base SHA consistently:

```bash
git diff --no-ext-diff --find-renames <merge-base>
git diff --name-status --find-renames <merge-base>
git log --oneline <merge-base>..HEAD
git diff --check <merge-base>
```

## 2. Build context

1. Read the applicable repo instructions.
2. Read the complete diff, name-status, diffstat, commit list, and untracked files. Note renames, deletions, generated files, lockfiles, migrations, config, fixtures, and binaries.
3. Infer intent from the request, commits, local plan/TODO files, tests, and PR metadata when safely available. Commit messages are not a complete spec.
4. Privately summarize the implementation in a sentence or two and compare it with the intent. Flag scope drift or missing requirements only with concrete evidence.
5. Read enough surrounding code, callers, schemas, tests, and history to understand the changed behavior. The diff is the scope boundary, not the context boundary.

For a large diff, review by subsystem or behavior slice but still read all of it. Do not silently sample files.

## 3. Find and verify candidates

Read [references/review-rubric.md](references/review-rubric.md) before producing findings. It defines the review dimensions, per-candidate verification, severity, confidence, verdict mapping, and suppression rules. Apply every relevant dimension, then make one adversarial pass for production failure modes. Run the smallest safe diagnostic or targeted test only when it materially raises confidence, never a broad suite for show.

Subagents: when available and the diff is large or touches auth, security, money, persistence, migrations, concurrency, or release infrastructure, run up to three independent read-only passes (behavior and invariants; security, data, concurrency, and operations; contracts, completeness, compatibility, and test gaps). Give each the raw scope and repo instructions, not suspected findings. You still read the full diff, verify every returned candidate yourself, deduplicate, and own the scores.

## 4. Report findings first

Order by severity, then confidence:

```markdown
## Findings

1. [P1 | confidence 94/100] Short imperative title
   `path/to/file.ts:42`
   Explain the failing scenario and user/production impact. Cite the specific
   changed behavior and the evidence that verifies it. End with the smallest
   safe correction direction and a focused verification idea.

## Review summary

- Verdict: Block / Needs changes / Non-blocking / No findings
- Scope: `<base-ref>` at merge base `<short-sha>` through current worktree
- Reviewed: N paths; committed + staged + unstaged + N untracked
- Findings: P0 N, P1 N, P2 N, P3 N
- Verification: commands run, or "static review only"
- Residual risk: material areas not verified, or "none identified"
```

Keep each finding self-contained and actionable. If the host supports local, non-posting inline annotations, mirror findings there, but keep the report complete. Never post remote review comments without a separate request.

If nothing is reportable, say so directly. Do not claim the change is correct; state what was reviewed and any material residual risk. No empty findings heading, compliments, diff walkthrough, or low-value nits.
