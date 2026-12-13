# Recommended third-party skills and tools

Reviewed 17 November 2026. These are recommendations, not an inventory of what
is installed. Check upstream before installing or updating, and use one install
method per package so agents don't discover duplicates. If a bundle is shelved,
restore it instead of reinstalling. See [SHELF.md](SHELF.md).

Install shared skills with `bunx skills@latest add <owner>/<repo> -g`, adding
`--skill <name>` to pick one skill from a package.

## Design and interfaces

| Package | Use it for | Start with |
|---|---|---|
| [Impeccable](https://github.com/pbakaus/impeccable) | General interface work: UX, accessibility, typography, layout, polish. | `impeccable critique` or `impeccable polish` |
| [Emil Kowalski's skills](https://github.com/emilkowalski/skills) | Motion: easing, timing, gestures, choreography. | `emil-design-eng` |
| [Jakub Krehel's skills](https://github.com/jakubkrehel/skills) | Focused reviews of one discipline. | `better-interface` |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | A company website with a coherent visual direction. Needs Node.js 22+ and a Chromium browser. | `design-taste-frontend` |
| [Imagegen skills](https://github.com/Leonxlnx/imagegen-skills) | Design images and brand assets before building. Needs image generation. | `image-to-code` |

Install Impeccable with `npx impeccable install`, not the Skills CLI, to get its
hooks. Initialize a project with `/impeccable init`.

## Engineering and browser work

| Package | Use it for | Setup |
|---|---|---|
| [React Doctor](https://github.com/millionco/react-doctor) | Deterministic React checks. | `npx react-doctor@latest install` |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | Specs, debugging, TDD, architecture. `timb-*` workflows stay the default for ship, handoff, and review. | Skills CLI, then `setup-matt-pocock-skills` |
| [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) | React, React Native, and Vercel deployment. | Skills CLI |
| [Context7](https://github.com/upstash/context7) | Current library docs. Needs Node.js 22.13+. | `npx ctx7 setup` |
| [Playwright CLI](https://github.com/microsoft/playwright-cli) | Browser checks and screenshots. Needs Node.js 20+. | `npm install -g @playwright/cli@latest`, then the `playwright-cli` skill |

## Video and launch content

| Package | Use it for | Start with |
|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML video, demos, captions, motion graphics. Needs Node.js 22+ and FFmpeg. | `npm install -g hyperframes`, `hyperframes doctor`, `hyperframes skills update` |
| [Remotion skills](https://github.com/remotion-dev/skills) | React video. In a Remotion project, use `npx remotion skills add`. | `remotion-best-practices` |
| [brag](https://github.com/latent-spaces/brag) | A launch video with soundtrack and share copy. | `brag`, or `brag-slim` without HyperFrames |

## Marketing

[Corey Haines' Marketing Skills](https://github.com/coreyhaines31/marketingskills)
cover copy, SEO, conversion, analytics, and pricing. Start with
`product-marketing`, which keeps shared context in
`.agents/product-marketing.md`. Live accounts need their own connections.

## Deployment

- **Railway** is the default. Install the [Railway CLI](https://github.com/railwayapp/cli),
  then run `railway setup agent -y` to add its skills and MCP access.
- **Cloudflare:** follow the [agent setup guide](https://developers.cloudflare.com/agent-setup/prompt.md)
  and add [Cloudflare skills](https://github.com/cloudflare/skills). Use the `cf`
  CLI unless the project has a Wrangler config.

## MCP servers

Skill sync doesn't configure MCP. Add these to each agent and keep tokens out
of this repository.

| Server | Endpoint | Auth |
|---|---|---|
| [Railway](https://docs.railway.com/reference/mcp-server) | `railway mcp` (stdio) | `railway login` |
| [Cloudflare](https://developers.cloudflare.com/agents/model-context-protocol/) | `https://mcp.cloudflare.com/mcp` | OAuth |
| [treg](https://treg.to) | `https://treg.to/mcp/` | `Authorization: Bearer <token>` |
| [CodeRabbit](https://www.coderabbit.ai) | `https://mcp.coderabbit.ai/` | OAuth |

Claude Code:

```bash
claude mcp add --scope user railway -- railway mcp
claude mcp add --scope user --transport http cloudflare https://mcp.cloudflare.com/mcp
claude mcp add --scope user --transport http treg https://treg.to/mcp/ --header "Authorization: Bearer $TREG_TOKEN"
claude mcp add --scope user --transport http coderabbit https://mcp.coderabbit.ai/
```

In Codex, add the same servers to `~/.codex/config.toml`. In Antigravity, use
`~/.gemini/config/mcp_config.json` with absolute command paths and an explicit
`PATH`, because it doesn't load your shell profile.

## Updates

Update each package with the tool that installed it: `bunx skills@latest update`
for the Skills CLI, the agent's plugin manager for plugins, or the publisher's
own command, such as `impeccable update`. Refresh manual copies from upstream by
hand and keep local edits.

## Overlaps

- Emil and Matt both publish `prototype`. Keep Emil's renamed to
  `emil-prototype` in both folder and frontmatter when refreshing.
- Impeccable's `animate` is a subcommand, so it coexists with Emil's `animate`.
- `install.sh` runs [a policy script](scripts/apply-skill-policy.py) that makes
  `context7-cli` and `code-review` explicit-only. Use `find-docs` for docs and
  `timb-diff-review` for reviews.
- Keep the `better-*` family together, because `better-interface` calls it.
