---
name: timb-document-release
description: Refresh and verify every maintained doc in the repository for a release.
disable-model-invocation: true
---

# Timb Document Release

Review every maintained doc. Edit only what is stale. Don't commit, tag,
publish, or push unless asked.

1. **Set the release scope.** Use the range the user names. Otherwise diff the
   working tree against the merge base of the default branch. Read `AGENTS.md`,
   `CLAUDE.md`, `CONTRIBUTING.md`, and docs build scripts. Take claims from
   code, tests, and config, not from plans, branch names, or old docs.
2. **List the docs.** Include READMEs, guides, changelogs, API references,
   examples, navigation files, and help text. Mark each doc as hand-written,
   generated, mirrored, or published output. Skip dependencies, vendored files,
   and untracked build output.
3. **Fix what is stale.** Correct behavior, names, versions, paths, commands,
   flags, examples, and links. Write changelog entries only from changes in the
   release scope, and call out breaking changes and migrations. Edit generated
   docs at their source and rerun the generator. Keep each file's voice and
   format. Use `timb-in-repo-docs` for layout and `timb-technical-writing` for
   prose.
4. **Stop on conflicts.** When a doc contradicts the code and the intended
   behavior is unclear, report it. Don't change product code to match a doc.
5. **Verify.** Run the repository's docs build, lint, and link checks. Without
   them, run `git diff --check`, check relative links in changed docs, and
   search for old names, versions, and paths. Review the diff for mass
   rewrites and generated-file drift.

Report the scope used, the docs checked, the files changed, the checks and
their results, and open gaps. Separate failures that existed before the
release from new ones.
