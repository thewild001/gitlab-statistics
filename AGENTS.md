# Agent guidance — GitLab Statistics

## Frontend standards
- Follow `docs/frontend/DESIGN_SYSTEM.md` for every UI change.
- Before changing HTML, CSS or client-side JavaScript, use `modern-web-guidance` first. Search one focused 2–5 word English query per capability, then retrieve only matching guide IDs:
  - `npx -y modern-web-guidance@latest search "responsive data table" --skill-version 2026_11_10-47b4c80e`
  - `npx -y modern-web-guidance@latest retrieve "<guide-id>"`
  - Split concerns such as forms, accessibility, responsive layout and tables into separate searches. Never invent guide IDs or quotes.
- For visual work, use `ui-ux-pro-max` in this order:
  1. Generate and persist the project design system: `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "SaaS engineering analytics dashboard" --design-system -p "GitLab Statistics" --persist --output-dir .`
  2. Retrieve focused UX guidance: `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "responsive dashboard accessibility" --domain ux`
  3. Retrieve stack guidance: `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "responsive forms tables layout" --stack html-tailwind`
  4. Check `design-system/gitlab-statistics/MASTER.md` and any page override before changing a screen.
- If either skill CLI or its data/scripts are unavailable, do not fabricate search results or claim the skill ran. Report the packaging/network blocker and apply only the rules actually available in `SKILL.md`.
- Keep the existing GitLab Statistics brand tokens unless a deliberate brand change is approved.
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
