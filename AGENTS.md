# Agent guidelines — AetherQuant AI

Repository: Akshith1560/aetherquant-ai. Educational financial dashboard: FastAPI backend + Next.js (App Router) web dashboard.

## Ground rules for all work

- Work on an isolated branch, never on `main`. Never merge to `main`; never force-push.
- Run one command per line in Windows PowerShell. No `&&`, no parallel PowerShell pipelines.
- Strict ₹0 / $0 additional cost: no paid APIs, paid assets, external font/CDN dependencies, or proprietary packages.
- Preserve 100% of AetherQuant branding, copy, quant/analytics functionality and tests. No Samsung trademarks or copyrighted assets (no Samsung wordmarks, "One UI" user-facing copy, Sharp Sans font files, device renders).

## Frontend (directory: frontend)

Stack: Next.js 16, React 19, TypeScript, Tailwind CSS 4, lucide-react, @react-three/fiber, biome lint, Playwright + axe-core e2e.

Setup:
```
cd frontend
pnpm install --frozen-lockfile
```

Checks:
```
pnpm typecheck
pnpm lint
pnpm build
pnpm exec playwright install chromium   # once, for e2e
pnpm test
```

E2e tests (tests/web.spec.ts) rely on these DOM anchors — do not remove or rename: `.price`, `.plot`, `.asset-title h3`, `.asset`, `.search-dialog`, `.lesson-dialog`, buttons labeled "Add to watchlist", "Watchlist", "Switch theme", "1W", range buttons, and `Control+K` search.

## Backend (directory: backend)

```
python -m pip install -r backend/requirements-dev.txt
ruff check backend
python -m pytest backend
```

## Design docs

- `DESIGN.md` — existing tracked design system invariants (do not overwrite).
- `DESIGN.samsung.md` — Samsung.com / One UI 7 design-system spec for the full-website redesign branch.
