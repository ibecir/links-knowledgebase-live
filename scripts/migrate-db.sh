#!/usr/bin/env bash
# Copies the local database to an empty PostgreSQL database, such as one on DigitalOcean.
#
#   1. Put this line in backend/.env.production (gitignored):
#      TARGET_DATABASE_URL=postgresql://USER:PASSWORD@HOST:25060/DATABASE?sslmode=require
#   2. ./scripts/migrate-db.sh
#
# The tables come from the Alembic migrations, the rows from DATABASE_URL in backend/.env, which
# is only read. Embeddings are not copied: production uses another model, so ingested links
# become pending and have to be ingested again.
set -euo pipefail

BACKEND="$(cd "$(dirname "${BASH_SOURCE[0]}")/../backend" && pwd)"
ENV_FILE="$BACKEND/.env.production"
TABLES=(users links teams team_members link_shares)

fail() { echo "Stopped: $1" >&2; exit 1; }

[ -f "$ENV_FILE" ] || fail "create $ENV_FILE first (see the top of this script)."
target="$(sed -n 's/^TARGET_DATABASE_URL=//p' "$ENV_FILE" | tail -1 | tr -d "\"'\r")"
[ -n "$target" ] || fail "TARGET_DATABASE_URL is not set in $ENV_FILE."
# postgres:// and postgresql+psycopg:// are accepted too; psql needs postgresql://.
target="postgresql://${target#*://}"

cd "$BACKEND"
source_db="$(env -u DATABASE_URL .venv/bin/python -c 'from app.config import get_settings; print(get_settings().database_url)')"
source_db="postgresql://${source_db#*://}"

query() { psql "$1" -X -v ON_ERROR_STOP=1 -Atqc "$2"; }

echo "1/4 Checking the target"
version="$(query "$target" 'SHOW server_version_num')" || fail "cannot connect to the target. Check the URL, and the database's trusted sources."
[ "$version" -ge 170000 ] || fail "the target must be PostgreSQL 17 or newer."
if [ -n "$(query "$target" "SELECT to_regclass('public.alembic_version')")" ]; then
  if [ -n "$(query "$target" "SELECT to_regclass('public.users')")" ] &&
    [ "$(query "$target" 'SELECT count(*) FROM public.users')" != 0 ]; then
    fail "the target already has users. Use an empty database."
  fi
elif [ "$(query "$target" "SELECT count(*) FROM pg_tables WHERE schemaname = 'public'")" != 0 ]; then
  fail "the target has tables from something else. Use an empty database."
fi

echo "2/4 Creating the tables"
DATABASE_URL="postgresql+psycopg://${target#*://}" .venv/bin/alembic upgrade head

echo "3/4 Copying the rows"
# In one transaction: after an error the target has no rows, and the script can run again.
dump_tables=()
for table in "${TABLES[@]}"; do dump_tables+=("--table=public.$table"); done
{
  pg_dump "$source_db" --data-only --no-owner --no-privileges "${dump_tables[@]}" || echo 'SELECT pg_dump_failed;'
  echo "UPDATE public.links SET status = 'pending' WHERE status IN ('ingested', 'processing');"
} | psql "$target" -X -q -v ON_ERROR_STOP=1 --single-transaction -o /dev/null

echo "4/4 Comparing the row counts"
different=0
printf '  %-14s %8s %8s\n' table local target
for table in "${TABLES[@]}"; do
  local_rows="$(query "$source_db" "SELECT count(*) FROM public.$table")"
  target_rows="$(query "$target" "SELECT count(*) FROM public.$table")"
  printf '  %-14s %8s %8s\n' "$table" "$local_rows" "$target_rows"
  [ "$local_rows" = "$target_rows" ] || different=1
done
[ "$different" = 0 ] || fail "the counts differ."
echo "Done. Everything was copied."
