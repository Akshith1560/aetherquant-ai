# Execution ledger

## Phase 0 and initial hardening • 072ffae

Baseline 0d6ba0e had 19 passing API tests and a green GitHub run 50671303249.
Vercel reported READY for the existing fictional demo. No production mutation.

| Path | Change |
|---|---|
| backend/app/main.py | Shared engine lifecycle, typed error documentation and probes |
| backend/app/api/v1/auth.py | Accept the application engine |
| backend/app/core/http.py | Request IDs, cache protection, safe validation and database errors |
| backend/start.sh | Disable raw access logs in the container |
| backend/tests/test_api.py | Guest health, invalid inputs and missing schema |
| backend/tests/test_accounts.py | Readiness after migration |
| .github/workflows/ci.yml | Isolated upgrade, drift check and container readiness |
| README.md | Probe selection and error contract migration |
| .agents/ARCHITECTURE.md | System boundaries |
| .agents/CAPABILITY_MATRIX.md | Task routing and unavailable services |
| .agents/ROADMAP_INFINITE.md | Ranked A–Z backlog |
| .agents/HANDOFF_STATE.md | Checkpoint and next task |
| .agents/CHANGELOG_AGENTS.md | Evidence and manifest |
| .agents/adr/ADR-0001-readiness.md | Readiness trade-offs |
| .agents/skills/verify-api/SKILL.md | Repeatable isolated verification |

From backend with the virtual environment active, `ruff check .` passed,
`pytest -q` passed 21 tests with a TestClient deprecation warning,
`alembic heads` reported 7210478e9b43, and `alembic upgrade head && alembic check`
on fresh SQLite found no pending changes. `git diff main --check` passed.
No production database, billing settings or deployment targets changed.

`gh run watch 50671660296 --interval 5 --exit-status` confirmed both jobs passed
on 072ffae. The API job checked migrations and container readiness. The web job
ran `pnpm typecheck && pnpm lint && pnpm build` and `pnpm test`.

## Phase 1 • b77c00c

- backend/app/core/rate_limit.py implements two bounded sliding windows.
- backend/app/core/config.py and .env.example define request quotas.
- backend/app/core/http.py admits client addresses before body processing.
- backend/app/api/v1/auth.py checks account identities.
- backend/app/main.py exposes Retry-After to allowed origins and documents 429.
- backend/tests/test_limits.py covers expiry, capacity, concurrency, preflight and IP rejection.
- backend/tests/test_accounts.py confirms normalized account rejection.
- scripts/check-postgres.sh and .github/workflows/ci.yml exercise disposable PostgreSQL.
- README.md, .agents/ARCHITECTURE.md and .agents/adr/ADR-0002-account-limits.md document limits.
- .agents/HANDOFF_STATE.md, .agents/ROADMAP_INFINITE.md and this ledger track the remaining release gates.

Local verification passed with ruff check backend and python -m pytest -q backend
(24 tests). scripts/check-postgres.sh using temporary PostgreSQL 16.2 binaries
passed two tests on rerun after an intermediate edit interrupted collection.
Alembic upgrade head and check passed on fresh SQLite and PostgreSQL.
TestClient still reports an httpx deprecation warning.

## Antigravity 01 • 2026-12-21 UTC

a1bc04f changed backend/app/api/v1/auth.py, backend/app/db/models.py and
backend/app/main.py for single-use refresh, logout and readiness. Added
backend/alembic/versions/83af72b103ac_auth_sessions.py. Extended
backend/tests/test_accounts.py with concurrent refresh, replay, expiry,
repeated logout and separate login checks. The first rerun lacked an active
virtual environment. After activation, ruff check backend passed, python -m
pytest -q backend passed 25 tests and scripts/check-postgres.sh passed 3 tests
on PostgreSQL 16.2. Alembic check showed no drift. Starlette still warns
about the httpx TestClient integration.

README.md and ANTIGRAVITY_HANDOFF.md document the branch, migration, GitHub
packages and onboarding. Updated .agents/ARCHITECTURE.md, HANDOFF_STATE.md,
ROADMAP_INFINITE.md and this ledger. Added adr/ADR-0003-refresh-sessions.md.

## 2026-12-21 18:20 UTC • 93ad5bc

Added the optional browser session flow and session-checked profile. See
git show --stat 93ad5bc for exact paths. python -m pytest -q backend passed
25 tests. The first browser run selected a hidden dialog heading. After scoping
the dashboard assertion to the article, TEST_ACCOUNTS=1 pnpm test passed six
Chromium tests with disposable FastAPI, including a simulated 429 retry. Added
HTTPS enforcement outside loopback and a POST form fallback before hosted CI.
Updated README, ANTIGRAVITY_HANDOFF.md, .agents notes and ADR-0004.

## Handoff 03 • 2026-12-26 UTC

Rebased the feature selection on watchlist PR 1 by branching from f46c56d.
Retained its API and UI instead of shipping two watchlist implementations.
See git diff --stat f46c56d..d2d9d91 for the integrated files. Added the
Academy, historical replay, nullable facts, search, export and public offline cache.
Updated README, handoff, architecture and ledger. No live migration.

Local evidence: 33 backend tests, five isolated PostgreSQL tests and a matching
synthetic restore. Eleven browser checks passed in the demo/account build.
A separate provider build passed one fixture-based search and facts test.
Real AAPL and TCS.NS facts returned HTTP 200. Lint warnings and the Starlette
TestClient deprecation remain. No production certification claimed.
