# Design quality preferences

- `design.md` is the repo's design contract: visual styling, typography, spacing, color, radius, motion, loading/empty/error states, accessibility, SEO/GEO, and implementation rules for agents.
- UI follows shadcn/ui and Tailwind conventions unless the project intentionally chose another design system.
- Use `better-interface` for building UI components, reviewing frontend code, motion, and visual polish.
- Accessibility is required: meaningful `aria-label`s, keyboard navigation, visible focus states, semantic landmarks, reduced-motion handling, minimum hit areas.
- Public sites and product pages: use `seo-audit` and `ai-seo` (when installed) for metadata, JSON-LD/schema, sitemap/robots, indexing, AI-search visibility, and answer-first content.
- Next.js pages need intentional metadata, Open Graph/Twitter cards where relevant, canonical URLs when needed, and descriptive alt text for meaningful images.
