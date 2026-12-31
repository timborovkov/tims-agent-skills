# GitHub, merging, and CI preferences

`main` is the integration branch; `production` is what's deployed. Changes land in `main` first and reach `production` through a promotion PR from `main`. Skip the `production` rules in repos that don't deploy from a separate branch.

## Repository settings

- Allow auto-merge, and delete head branches after merge.
- Squash is the only merge method for PRs into `main`.
- Promote `main` to `production` with a merge commit. Squashing a promotion leaves the branches without shared history, so later promotions can include already-merged commits and hit the same conflicts again. This means the repo allows both methods, and each branch's ruleset restricts its own.

## Branch protection

Use rulesets, and check that the repo's GitHub plan enforces them. On both `main` and `production`:

- Require a PR; block direct pushes, force pushes, and deletion, with no standing bypass for admins or bots.
- Require conversation resolution before merging.
- Require that branch's CI checks (below), but not that the PR is up to date with its base (`strict_required_status_checks_policy: false`).
- Require approvals only when someone other than the author can give them; a solo maintainer can't approve their own PR.

Restrict merge methods per branch: `main` squash only, `production` merge commit only. Don't require linear history on `production`, since it blocks merge commits.

## Stacked PRs

- Prefer a stack of small PRs over one large PR when work splits into dependent steps. Each PR targets the branch below it, passes CI by itself, and links its place in the stack. Independent changes get separate PRs against `main`.
- Merge from the bottom up. Enable auto-merge only on the PR that targets `main`; branches inside the stack have no protection to hold a merge back.
- After a parent is squash-merged, move its child with `git rebase --onto origin/main <old-parent-tip> <child>`, push with `--force-with-lease`, and check that the PR now targets `main`. A plain rebase can replay the parent's commits.
- Run PR CI on stacked PRs too: don't limit the `pull_request` trigger to `branches: [main]`.

## CI tiers

Keep PRs into `main` fast and put the expensive checks in front of `production`.

| Trigger | Runs |
| --- | --- |
| PR into `main` or a stack branch | Frozen install, lint, format check, typecheck, unit and core integration tests, build. E2E only as a small smoke set, or the specs the change affects. |
| PR into `production` | Everything above, plus the full E2E suite, slower integration tests, and migration checks where the project has them. |

- Never run the full E2E suite on every PR. Allow a manual or label trigger for risky changes.
- Give each tier one always-reporting gate job as its required check, such as `ci-main` and `ci-production`. Run it with `if: always()` and fail it unless every needed job succeeded or was skipped on purpose; GitHub counts a skipped required job as passing.
- Don't put path filters on a workflow that has required checks: if the workflow is skipped, its checks stay pending and block the merge. Filter at job level instead.
- Cancel superseded runs on the same PR.
