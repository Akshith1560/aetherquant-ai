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
