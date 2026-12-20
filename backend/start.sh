#!/bin/sh
set -eu
if [ -n "${DATABASE_URL:-}" ]; then
  alembic upgrade head
fi
exec uvicorn app.main:app --no-access-log --host 0.0.0.0 --port "${PORT:-8000}"
