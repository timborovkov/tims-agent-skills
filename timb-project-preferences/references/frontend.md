# Frontend preferences

- Choose the framework by project shape. Lightweight frontends: Vite with React, not Next.js by default.
- Next.js with App Router when the app benefits from routing conventions, SSR/RSC, server routes, SEO-heavy pages, middleware/proxy behavior, or platform integrations.
- Run `react-doctor` on Next.js/React projects when reviewing or improving health, performance, security, correctness, or architecture.
- TypeScript for all app and component code: `.tsx` for components, `.ts` for utilities, route handlers, server actions, config, tests, and scripts.
- Keep strict TypeScript on. Never loosen `strict`, `noImplicitAny`, or related checks to make code pass.
- Tailwind CSS and shadcn/ui for primitives (modals, popovers, buttons, menus, form controls, dialogs). No one-off custom primitives when shadcn/ui fits.
- Proper loading, empty, pending, optimistic, success, and error states.
- i18n by default: no hardcoded user-facing strings when the project has or should have a message catalog.
- React Query where reasonable for client/server state: caching, invalidation, optimistic updates, mutation status.
- Vitest for unit/component tests unless the repo has a stronger existing choice.
