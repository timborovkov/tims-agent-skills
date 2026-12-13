# Timb in-repo docs detail

## Find the design contract

Look for `design.md` in this order:

1. `./design.md`
2. `./docs/design.md`
3. `./.docs/design.md`
4. Fallback: `git ls-files | grep -iE '(^|/)design\.md$'`, excluding vendored, build, and cache trees.

`design.md` is the project's design contract. Read it for visual tokens, HTML
mode, `docsDir`, and markdown files that are page content. Once `<docsDir>` is
known, also read `<docsDir>/design.md` if it exists and differs from the file
already read.

Without a `design.md` or existing HTML docs, follow the repo's current docs
format. If the user asks for HTML anyway, use plain single-file HTML under
`docs/` with neutral styling, and say that no `design.md` exists.

## Consumer check

Before converting any `.md` file:

1. Search the repo (`rg` or `grep`) for `<basename>.md`.
2. Search likely code and config files for `<basename-without-extension>`.
3. Look for content systems such as MDX, Contentlayer, Velite, Astro content, Docusaurus, VitePress, Nextra, Gatsby markdown, docs hosts, GitHub Pages, content or posts directories, RSS generators, or README rendering.
4. If any system or reference depends on the markdown, keep it as markdown and note why.
5. When unsure, ask.

## HTML conventions

Every HTML doc needs:

- `<!doctype html>`, a language, a viewport, and UTF-8.
- A `<title>` that matches the h1.
- A metadata block with the doc kind, `last-updated` (from `date -u +%Y-%m-%d`), and a one-sentence summary.
- Semantic landmarks and a skip link.
- Anchored headings.
- Local assets under `<docsDir>/assets/`.
- Relative links to sibling docs.

Single-file mode inlines CSS and small scripts. Shared-stylesheet mode links
`assets/styles.css` and keeps it aligned with `design.md`.

Load Mermaid from a pinned CDN version, only on pages that need it. Vendor it
if the repo requires offline docs.

## Index

Maintain `<docsDir>/index.html` with an agent-managed region:

```html
<!-- docs:index:start -->
<!-- docs:index:end -->
```

Regenerate only that region from all HTML docs below `<docsDir>`, excluding
`index.html`, grouped by kind. Preserve hand-edited content outside the
markers. If an existing index lacks markers, ask where to insert them.

## READMEs

Add a README at the repo root and in each major package, app, service, or
workspace member. Also add one for a coherent module with about six or more
source files.

Each README answers:

1. What it is.
2. Why it exists.
3. How to use it.
4. Where it fits.
5. Its status, only when it is in progress, deprecated, or otherwise not stable.

## TODO compaction

Compact TODO files only during an explicit docs sweep. Respect the file's
existing convention first. For a new or unstructured tracker:

- Open work stays at the top, grouped by area.
- Completed work moves near the bottom under `## Done - YYYY-MM`.
- Collapse a monthly done section past about 15 items.
- Never delete useful history only because git has it.

Compact only when completed items are mixed in with open work or the latest
done section is too large.

## Structural sweep

1. Require a clean tree or the user's confirmation of known changes.
2. Inventory tracked markdown and existing docs.
3. Classify each markdown file as protected, consumed, or convertible.
4. Stop for the user's approval if a content system is present.
5. Convert eligible markdown one file at a time, preserving links and URLs.
6. Add missing READMEs.
7. Compact TODO files where the rules above apply.
8. Regenerate the index.
9. Report files converted, files created, files left as markdown, READMEs added, TODO files compacted, and decisions needed.
