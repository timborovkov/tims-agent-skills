---
name: timb-in-repo-docs
description: >-
  Decide where in-repo docs live and their file format: new docs, package
  READMEs, markdown-to-HTML conversion, and explicit docs sweeps. Skip ordinary
  edits to existing TODO, CHANGELOG, AGENTS, CLAUDE, or design files.
---

# Timb In-Repo Docs

The user's requested format and the repo's existing docs format come first.
Markdown is the default. Use the HTML conventions here only when the repo
already has HTML docs or a `design.md`, or the user asks for them.

`design.md` is the project's design contract. It may declare a docs directory,
`<docsDir>`, which defaults to `docs/`.

## Steps

1. Find `design.md` and the existing docs format, as described in the
   [detail reference](references/in-repo-docs-detail.md).
2. Decide whether the target stays markdown or becomes HTML. Run the consumer
   check from the detail reference before converting any markdown.
3. Write the doc. A README stays markdown. For HTML docs, follow the detail
   reference and update `<docsDir>/index.html`.
4. Compact TODO files only during an explicit docs sweep.
5. Report what changed, what remains, and any decision the user needs to make.

## Protected markdown

Never convert or delete these unless the user explicitly asks and the repo can
tolerate it:

- TODO, PLAN, and ROADMAP files.
- README files.
- CHANGELOG, LICENSE, CONTRIBUTING, SECURITY, SUPPORT, and governance or
  maintainer files.
- `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, and `design.md`.
- Any markdown consumed by a site, MDX or content system, build config, public
  URL, or docs host.

## HTML defaults

- Use semantic HTML, anchored headings, skip links, and relative links.
- Prefer tables, grids, callouts, steppers, and diagrams over long prose.
- Use inline SVG for fixed diagrams. Use pinned Mermaid only when it helps.
