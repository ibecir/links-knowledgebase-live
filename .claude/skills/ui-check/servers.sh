#!/usr/bin/env bash
# Runs a second copy of the app for /ui-check, next to the dev servers:
# its own database, backend on 8001, frontend on 5174, share emails off.
# Usage: servers.sh start | stop
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
STATE="$ROOT/.playwright-mcp/servers"
DB_NAME="linkknoledgebase_uicheck" # fixed, so no other database can be dropped
API_PORT=8001
WEB_PORT=5174

# The server and user from backend/.env, with another database name.
database_url() {
  (cd "$ROOT/backend" && .venv/bin/python - "$1" <<'PY'
import sys
from sqlalchemy import make_url
from app.config import get_settings
print(make_url(get_settings().database_url).set(database=sys.argv[1]).render_as_string(hide_password=False))
PY
  )
}

drop_database() {
  local admin
  admin="$(database_url postgres)"
  dropdb --if-exists --force --maintenance-db="${admin/+psycopg/}" "$DB_NAME" 2>/dev/null
}

# Stops a server only if the saved process id still belongs to it.
stop_server() { # name, text expected in its command line
  local file="$STATE/$1.pid" pid
  [ -f "$file" ] || return 0
  pid="$(cat "$file")"
  if ps -p "$pid" -o command= 2>/dev/null | grep -q -- "$2"; then
    kill "$pid"
    for _ in $(seq 50); do kill -0 "$pid" 2>/dev/null || break; sleep 0.1; done
  fi
  rm -f "$file"
}

stop() {
  stop_server web "--port $WEB_PORT"
  stop_server api "--port $API_PORT"
  drop_database
}

wait_for() { # url, server name
  for _ in $(seq 100); do
    curl -fs -o /dev/null "$1" && return 0
    kill -0 "$(cat "$STATE/$2.pid")" 2>/dev/null || break # it has already exited
    sleep 0.2
  done
  echo "No answer from $1. Log:" >&2
  tail -20 "$STATE/$2.log" >&2
  return 1
}

start() {
  mkdir -p "$STATE"
  stop
  for port in "$API_PORT" "$WEB_PORT"; do
    if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
      echo "Port $port is used by another program." >&2
      exit 1
    fi
  done
  trap 'stop || true' EXIT # leave nothing behind if a step below fails

  local admin
  admin="$(database_url postgres)"
  createdb --maintenance-db="${admin/+psycopg/}" "$DB_NAME"

  # Environment variables win over both .env files.
  DATABASE_URL="$(database_url "$DB_NAME")"
  export DATABASE_URL
  export FRONTEND_ORIGIN="http://localhost:$WEB_PORT"
  export N8N_SHARE_WEBHOOK_URL="" # no share emails
  export VITE_API_BASE_URL="http://localhost:$API_PORT/api"

  cd "$ROOT/backend"
  .venv/bin/alembic upgrade head >"$STATE/alembic.log" 2>&1 || { cat "$STATE/alembic.log" >&2; exit 1; }
  nohup .venv/bin/python -m uvicorn app.main:app --port "$API_PORT" >"$STATE/api.log" 2>&1 </dev/null &
  echo $! >"$STATE/api.pid"

  cd "$ROOT/frontend"
  # A build, not a second dev server: Vite allows one dev server per project.
  node node_modules/vite/bin/vite.js build --outDir "$STATE/dist" --emptyOutDir >"$STATE/build.log" 2>&1 || { cat "$STATE/build.log" >&2; exit 1; }
  nohup node node_modules/vite/bin/vite.js preview --outDir "$STATE/dist" --port "$WEB_PORT" --strictPort >"$STATE/web.log" 2>&1 </dev/null &
  echo $! >"$STATE/web.pid"

  wait_for "http://localhost:$API_PORT/api/health" api
  wait_for "http://localhost:$WEB_PORT/" web
  trap - EXIT
  echo "Ready: http://localhost:$WEB_PORT (API on $API_PORT, database $DB_NAME)"
}

case "${1:-}" in
  start) start ;;
  stop) stop && echo "Stopped, and $DB_NAME dropped." ;;
  *) echo "Usage: $0 start | stop" >&2; exit 2 ;;
esac
