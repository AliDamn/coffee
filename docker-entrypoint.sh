#!/bin/sh
# Creates the SQLite database from sql/schema.sql (+ seed.sql) on first start,
# then runs the API. Any arguments replace the default command.
set -eu

case "$DALA_DATABASE_URL" in
  sqlite:///*)
    DB_PATH="${DALA_DATABASE_URL#sqlite:///}"
    if [ ! -s "$DB_PATH" ]; then
      echo "First start: creating database at $DB_PATH"
      if [ "${DALA_SEED:-true}" = "true" ]; then
        python scripts/init_db.py
      else
        python scripts/init_db.py --no-seed
      fi
    fi
    ;;
esac

if [ "$#" -gt 0 ]; then
  exec "$@"
fi

# One worker on purpose: SQLite and the in-memory login limiter are per-process.
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port "${PORT:-8000}" \
  --proxy-headers \
  --forwarded-allow-ips="${FORWARDED_ALLOW_IPS:-127.0.0.1}"
