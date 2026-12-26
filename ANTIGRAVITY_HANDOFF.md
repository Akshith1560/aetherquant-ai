# AetherQuant AI | Antigravity handoff 03

**Resume on `integration/academy-offline`.** The default branch stops at the dashboard.
The handoff branch includes the dashboard, API hardening, tests and session migration.
This is a development checkpoint. No production database was migrated.

## Open directly from GitHub

Paste this into Antigravity in a new workspace with Git access.

> Clone https://github.com/Akshith1560/aetherquant-ai.git using branch integration/academy-offline. Open ANTIGRAVITY_HANDOFF.md first. Check git status and git log, read .agents/HANDOFF_STATE.md and .agents/ROADMAP_INFINITE.md, and start a new branch from that checkout. Run the isolated tests below. Continue with the next milestone in this file. Preserve guest demo mode and keep credentials out of Git. Do not deploy or merge without approval.

Or run these commands and open the resulting directory.

```bash
git clone --branch integration/academy-offline https://github.com/Akshith1560/aetherquant-ai.git
cd aetherquant-ai
git log -1 --oneline
git switch -c work/release-verification
```

For the exact snapshot use tag `antigravity-03` instead of the moving branch.
The [GitHub prerelease](https://github.com/Akshith1560/aetherquant-ai/releases/tag/antigravity-03)
also provides a source ZIP, a Git bundle with history and SHA256SUMS. Use
`git clone -b integration/academy-offline aetherquant-ai.bundle aetherquant-ai`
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
| 2026-12-21 18:20 | 93ad5bc | Added optional browser accounts, cookie-based renewal, cross-tab sign-out and a session-checked profile endpoint. |
| 2026-12-23 01:50 | f46c56d | The upstream branch merged PR 1 with authenticated watchlists and explicit device import. |
| 2026-12-26 05:13 | f14ced0 | Integrated upstream security, CI and indicator checks from af7f8c6 and added a disposable PostgreSQL restore drill. |
| 2026-12-26 05:15 | d2d9d91 | Combined six lessons, 60 glossary terms, offline pages, historical evaluation, CSV export, provider directory and nullable facts. |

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

## Browser sessions

Set AQ_ACCOUNT_API=http://127.0.0.1:8000 in frontend/.env.local to connect
a migrated development API. Restart Next. Leave it blank for guest-only mode.
The setting is independent of NEXT_PUBLIC_DEMO_MODE. See README and
[ADR 0004](.agents/adr/ADR-0004-browser-sessions.md). The Next route at
frontend/src/app/api/session/route.ts keeps both credentials out of browser
JavaScript. FastAPI GET /api/v1/auth/me checks the session on every read.
Logout invalidates that profile immediately. Future private endpoints must
perform the same check. Browser tests use a temporary local database.

With the Python virtual environment active and the production frontend built,
run `TEST_ACCOUNTS=1 pnpm test` in frontend. Expect eleven demo/account Chromium checks. The provider test runs in a separate build.
The original guest-only Vercel preview does not demonstrate hosted accounts.

## Handoff 03 verification and next milestone

This branch starts at the upstream watchlist merge. Keep that implementation.
Demo bookmarks stay local. In provider mode signed-in users can import real
symbols by explicit confirmation. The watchlist API checks session ownership.
Review [the current workflow](.github/workflows/ci.yml) before changing deployment.

Open /academy for lessons, quizzes and searchable definitions. Progress is
browser-local. After the service worker installs, public pages and static code
can be read offline. Company and account data require a network connection.
The historical model lab uses only earlier closes for each held-out observation.
It does not forecast future prices. CSV export uses the selected history range.

Run this additional browser test from frontend using controlled provider responses.

```bash
NEXT_PUBLIC_DEMO_MODE=false NEXT_PUBLIC_API_URL=https://market.example.org pnpm build
TEST_PROVIDER=1 pnpm exec playwright test tests/provider.spec.ts
pnpm build
```

Run scripts/check-postgres.sh in an isolated Linux environment with PostgreSQL
tools. It tests accounts and watchlists, restores synthetic data in a second
database and compares schema, migration revision and row counts.

Next, verify cross-device bookmark conflicts, stale session behavior and service
worker upgrades. Test installability on physical devices, accessibility and
Lighthouse budgets before release. Hosted API provisioning, real recovery
planning and public market data licensing are still open. Preserve the previous
tags and keep credential and billing changes out of automated work.
