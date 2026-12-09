# Agent guidance — GitLab Statistics

## Frontend standards
- Follow `docs/frontend/DESIGN_SYSTEM.md` for every UI change.
- Use `modern-web-guidance` before changing HTML, CSS or client-side JavaScript: search a focused 2–5 word capability query, retrieve the matching guide, apply its browser fallbacks, and document the applied guide IDs in the change summary.
- Use `ui-ux-pro-max` for visual work: generate a design system first, then supplement with UX/accessibility and stack guidance. Keep the existing GitLab Statistics brand tokens unless a deliberate brand change is approved.
- Tailwind CSS v4 is the utility framework. Do not add Bootstrap, MDB, CDN runtime CSS, or ad-hoc utility frameworks to product views.
- Keep Django templates and server-rendered forms. Do not introduce a SPA or duplicate application state for visual reasons.
- Shared page structure belongs in `apps/core/templates/base/layout_base_tailwind.html`; Tailwind source belongs in `frontend/tailwind.css`; generated static output and legacy component styles belong in `apps/core/static/core/css/`.
- Use semantic HTML, real links/buttons, accessible names, visible focus, 44px minimum touch targets, 4.5:1 text contrast, and `prefers-reduced-motion`.
- Keep dynamic Tailwind class names statically discoverable; avoid assembling class names from fragments in Django templates or JavaScript.
- Never claim visual QA, tests, or Docker builds passed unless the commands were actually run and their output checked.

## Verification
- Run Django tests for changed apps and template checks.
- Compile Tailwind with the pinned standalone CLI.
- Build the production Docker image and verify the generated static CSS is collected.
- Check layouts at 375, 768, 1024 and 1440px, plus keyboard navigation and reduced motion.
