# AetherQuant AI | Antigravity handoff 01

**Resume on `hardening/api-readiness`.** The default branch stops at the dashboard.
The handoff branch includes the dashboard, API hardening, tests and session migration.
This is a development checkpoint. No production database was migrated.

## Open directly from GitHub

Paste this into Antigravity in a new workspace with Git access.

> Clone https://github.com/Akshith1560/aetherquant-ai.git using branch hardening/api-readiness. Open ANTIGRAVITY_HANDOFF.md first. Check git status and git log, read .agents/HANDOFF_STATE.md and .agents/ROADMAP_INFINITE.md, and start a new branch from that checkout. Run the isolated tests below. Continue with the next milestone in this file. Preserve guest demo mode and keep credentials out of Git. Do not deploy or merge without approval.

Or run these commands and open the resulting directory.

```bash
git clone --branch hardening/api-readiness https://github.com/Akshith1560/aetherquant-ai.git
cd aetherquant-ai
git log -1 --oneline
git switch -c work/session-client
```

For the exact snapshot use tag `antigravity-01` instead of the moving branch.
The [GitHub prerelease](https://github.com/Akshith1560/aetherquant-ai/releases/tag/antigravity-01)
also provides a source ZIP, a Git bundle with history and SHA256SUMS. Use
`git clone -b hardening/api-readiness aetherquant-ai.bundle aetherquant-ai`
for an offline clone. Set its origin back to the GitHub URL before fetching updates.
Dependencies install from the tracked manifests. Archives omit local environments,
installed packages, database contents and deployment credentials.

## What changed, when and how

Times are UTC from Git. Run `git show <commit>` for the precise patch.

| UTC | Commit | Implementation |
|---|---|---|
| 2026-12-20 19:03 | ad82608 | Initialized the monorepo, health service, settings, Docker and CI. |
| 2026-12-20 19:15 | 79900bf | Created 11 tables with Alembic, async SQLAlchemy, Argon2 accounts and Redis fallback. |
| 2026-12-20 19:19–19:20 | a82d55e, 572afba | Preserved the GitHub README history and updated CI actions. |
| 2026-12-20 19:25–19:27 | c36889c, e819d5e | Validated adjusted daily Yahoo data, calculated historical statistics and checked non-root container startup. |
| 2026-12-20 19:43 | 0d6ba0e | Built the Next.js dashboard with responsive charts, symbol search, bookmarks, themes, a 3D header and browser tests. |
| 2026-12-20 19:47–19:49 | 072ffae, 6666d9d | Separated liveness and readiness, redacted validation inputs and established the operational notes. |
| 2026-12-21 02:13 | b77c00c, dc3a442 | Added rolling per-process quotas and a disposable PostgreSQL CI check. |
| 2026-12-21 02:23 | a1bc04f | Added auth_sessions, single-use refresh rotation and session logout with concurrent tests. |

## Code and runtime map

- [README](README.md) covers setup. [SPEC](SPEC.md) describes the larger roadmap. Many planned features are still absent.
- [Dashboard](frontend/src/app/page.tsx) uses [data loading](frontend/src/lib/market.ts). The [Vercel preview](https://aetherquant-qpwaa2o64-acme-58e0.vercel.app/) uses fictional data. No production API endpoint is confirmed.
- [API](backend/app/main.py) exposes /docs, /healthz and /readyz. See [market routes](backend/app/api/v1/market.py) and [account routes](backend/app/api/v1/auth.py).
- [Session design](.agents/adr/ADR-0003-refresh-sessions.md) explains atomic token replacement. [CI](.github/workflows/ci.yml) runs backend, migration, container and frontend tests.
- [.agents](.agents/) is the current operational record. The earlier .agent and agent-docs folders are historical context.

## Start and verify

Use Python 3.12, Node 24 and the pnpm version in frontend/package.json. In a clean clone, run from the repository root in Bash or WSL.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
ruff check backend
python -m pytest -q backend
uvicorn app.main:app --app-dir backend --no-access-log
```

In another terminal from the root run the demo independently.

```bash
cd frontend
corepack enable
pnpm install --frozen-lockfile
pnpm typecheck && pnpm lint && pnpm build
pnpm exec playwright install chromium
pnpm test
pnpm dev
```

Open http://localhost:3000. To use historical data, set NEXT_PUBLIC_DEMO_MODE=false
and NEXT_PUBLIC_API_URL=http://localhost:8000 in frontend/.env.local and restart.
Keep the API CORS allowlist aligned. On Windows PowerShell create the virtual
environment with `py -3.12 -m venv .venv` and activate with `.venv\Scripts\Activate.ps1`.
Native Windows setup remains unverified.

For isolated PostgreSQL on Linux use `PATH="$(pg_config --bindir):$PATH" scripts/check-postgres.sh`
with the virtual environment active. This creates a temporary cluster. Never use
production credentials in tests. For a persistent development database follow
README and run `alembic upgrade head` from backend with the development URL exported.
The migration chain is 7210478e9b43 → 83af72b103ac. A fresh guest demo needs no DB.

## Next milestone

Connect the currently guest-only UI to account sessions on a new branch.
Keep anonymous exploration available. Define secure browser token handling before
building sign-in. Avoid storing refresh tokens in localStorage. Serialize refresh
requests, replace both tokens after success and clear client state on logout.
Test concurrent tabs, rejected refresh, expired sessions, 429 recovery and logout
without affecting a second login. Verify both mobile and desktop.

Existing refresh tokens from before the migration require sign-in again. A session
lasts at most seven days. Logout revokes the ability to refresh that login.
Access tokens may survive for up to 15 minutes. Current API quotas apply per worker.
Cloud accounts, restore drills, full academy, forecasts and PWA certification remain
open. Check provider licensing before redistributing prices. Keep hosting free
and obtain approval before modifying production, billing or rollback resources.
