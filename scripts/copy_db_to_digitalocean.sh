#!/usr/bin/env bash
# Replaces the database "linkknoledgebase" on DigitalOcean with a copy of the local one.
# Run it yourself, in a terminal. It reads both connection strings from backend/.env and never
# prints them: DATABASE_URL (local, only read) and DIGITALOCEAN_DATABASE_URL (replaced).
# See "Deploying" in README.md.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="$ROOT/backend/.venv/bin/python"
TARGET_DB="linkknoledgebase"

fail() { echo "Error: $1" >&2; exit 1; }

for tool in pg_dump pg_restore psql createdb dropdb; do
  command -v "$tool" >/dev/null || fail "$tool is not installed (brew install postgresql@17)."
done
[ -x "$PYTHON" ] || fail "backend/.venv is missing. See \"Running locally\" in README.md."

# The value of a variable in backend/.env. As in the app, the environment wins over the file.
setting() {
  "$PYTHON" -c '
import os, sys
from dotenv import dotenv_values
name, path = sys.argv[1:]
print(os.environ.get(name) or dotenv_values(path, interpolate=False).get(name) or "")
' "$1" "$ROOT/backend/.env"
}

# Turns the URL in $DB_URL into the PG* variables that every PostgreSQL tool reads.
# Passed as an argument, the URL would show the password in the process list.
connection() {
  "$PYTHON" -c '
import os, shlex, sys
from sqlalchemy import make_url
try:
    url = make_url(os.environ["DB_URL"].strip())
    if url.get_backend_name() != "postgresql" or not url.host or not url.database:
        raise ValueError
except Exception:
    sys.exit("Error: " + os.environ["NAME"] + " in backend/.env is not a PostgreSQL connection string (postgresql://user:password@host:port/database).")
local = url.host in ("localhost", "127.0.0.1", "::1")
values = {
    "PGHOST": url.host,
    "PGPORT": url.port or 5432,
    "PGUSER": url.username or "",
    "PGPASSWORD": url.password or "",
    "PGDATABASE": url.database,
    "PGSSLMODE": url.query.get("sslmode", "prefer" if local else "require"),
}
print("export", " ".join(f"{name}={shlex.quote(str(value))}" for name, value in values.items()))
'
}

# "table rows" for every table, to compare the two databases.
count_rows() {
  psql -X -At -v ON_ERROR_STOP=1 -c "
    SELECT table_name || ' ' || (xpath('/row/n/text()', query_to_xml(
             format('SELECT count(*) AS n FROM public.%I', table_name), false, true, '')))[1]
    FROM information_schema.tables
    WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
    ORDER BY table_name"
}

umask 077 # the dump holds everyone's data: readable only by you
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

local_connection="$(NAME=DATABASE_URL DB_URL="$(setting DATABASE_URL)" connection)"
target_connection="$(NAME=DIGITALOCEAN_DATABASE_URL DB_URL="$(setting DIGITALOCEAN_DATABASE_URL)" connection)"

echo "Reading the local database..."
(
  eval "$local_connection"
  echo "$PGHOST:$PGPORT" >"$WORK/local_server"
  pg_dump --format=custom --no-owner --no-privileges --file="$WORK/dump"
  count_rows >"$WORK/local_rows"
)

eval "$target_connection"
[ "$PGHOST:$PGPORT" != "$(cat "$WORK/local_server")" ] ||
  fail "DIGITALOCEAN_DATABASE_URL is the local server; nothing was changed."
echo "Connecting to $PGHOST..."
[ "$PGDATABASE" != "$TARGET_DB" ] ||
  fail "use the connection string of \"defaultdb\", not \"$TARGET_DB\": a database cannot be replaced while connected to it."
exists="$(psql -X -At -v ON_ERROR_STOP=1 -c "SELECT count(*) FROM pg_database WHERE datname = '$TARGET_DB'")"

if [ "$exists" = 1 ]; then
  echo "\"$TARGET_DB\" already exists on $PGHOST. Everything in it will be DELETED and replaced."
  read -rp "Type $TARGET_DB to continue: " answer
  [ "$answer" = "$TARGET_DB" ] || fail "not confirmed; nothing was changed."
  dropdb --force --maintenance-db="$PGDATABASE" "$TARGET_DB"
fi

echo "Copying..."
createdb --maintenance-db="$PGDATABASE" "$TARGET_DB"
export PGDATABASE="$TARGET_DB"
# No comments: the one on the vector extension may be changed only by the extension's owner.
pg_restore --single-transaction --no-owner --no-privileges --no-comments --dbname="$TARGET_DB" "$WORK/dump"
count_rows >"$WORK/target_rows"

diff "$WORK/local_rows" "$WORK/target_rows" ||
  fail "the row counts differ (< local, > DigitalOcean). Was the app in use? Run the script again."
echo "Done. Rows copied:"
sed 's/^/  /' "$WORK/target_rows"
echo "For the app, use the same connection string with \"$TARGET_DB\" instead of \"defaultdb\"."
