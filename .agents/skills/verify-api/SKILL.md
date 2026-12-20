---
name: verify-api
description: Check AetherQuant API migrations and probes against isolated test storage.
---
From the repository root activate the Python 3.12 virtual environment with
backend/requirements-dev.txt installed. Use a clean checkout without a configured
.env file. Clear TEST_DATABASE_URL and TEST_REDIS_URL for the offline suite.
Run these commands in Bash or WSL.

```bash
set -eu
unset TEST_DATABASE_URL TEST_REDIS_URL DATABASE_URL DIRECT_DATABASE_URL REDIS_URL
ruff check backend
python -m pytest -q backend
cd backend
export DATABASE_URL="sqlite+aiosqlite:///$(mktemp -d)/check.db"
export DIRECT_DATABASE_URL=""
alembic heads
alembic upgrade head
alembic check
```

Expect one head, no pending operations and passing guest, account and invalid-input
tests. Never run the migration check on production. SQLite does not certify PostgreSQL.
