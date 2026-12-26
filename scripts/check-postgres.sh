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
python -m pytest -q tests/test_accounts.py tests/test_watchlist.py

# Only the disposable cluster above is in scope. Never restore into the source.
export PGHOST="$cluster" PGUSER=postgres PGPORT=5432
unset PGSERVICE PGHOSTADDR PGDATABASE
started=$SECONDS
pg_dump --format=custom --file="$cluster/synthetic.dump" postgres
createdb recovery_check
pg_restore --exit-on-error --single-transaction --dbname=recovery_check "$cluster/synthetic.dump"
for db in postgres recovery_check; do
  psql -X -v ON_ERROR_STOP=1 -At "$db" > "$cluster/$db.report" <<'SQL'
SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns
WHERE table_schema='public' ORDER BY table_name,ordinal_position;
SELECT version_num FROM alembic_version;
SELECT format('SELECT %L, count(*) FROM public.%I',tablename,tablename)
FROM pg_tables WHERE schemaname='public' ORDER BY tablename
\gexec
SQL
done
cmp "$cluster/postgres.report" "$cluster/recovery_check.report"
DATABASE_URL="postgresql://postgres@/recovery_check?host=$cluster" alembic check
echo "Synthetic schema and table counts matched in $((SECONDS-started))s"
