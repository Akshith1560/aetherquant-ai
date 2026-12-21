#!/usr/bin/env bash
# Test only a fresh cluster reachable over a private Unix socket.
set -euo pipefail
cd "$(dirname "$0")/../backend"
cluster=$(mktemp -d /tmp/aq-check.XXXXXXXX)
cleanup() {
  if [[ -f "$cluster/data/postmaster.pid" ]]; then
    pg_ctl -D "$cluster/data" -m fast -w stop >/dev/null || return 1
  fi
  rm -rf -- "$cluster"
}
trap cleanup EXIT
initdb --version
initdb -D "$cluster/data" -U postgres --auth-local=trust --auth-host=reject --encoding=UTF8 --locale=C >/dev/null
pg_ctl -D "$cluster/data" -l "$cluster/server.log" -o "-h '' -k $cluster" -w start
export DATABASE_URL="postgresql://postgres@/postgres?host=$cluster"
export DIRECT_DATABASE_URL="" TEST_DATABASE_URL="$DATABASE_URL" REDIS_URL="" TEST_REDIS_URL=""
alembic upgrade head
alembic check
python -m pytest -q tests/test_accounts.py
