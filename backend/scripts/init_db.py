"""Create the database from sql/schema.sql and sql/seed.sql.

Usage (from the backend/ directory):
    python scripts/init_db.py              # schema + seed into DALA_DATABASE_URL
    python scripts/init_db.py --no-seed    # schema only

The SQL files are static, version-controlled scripts (no user input), executed
through SQLite's ``executescript``. Only SQLite URLs are supported by this script.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
SQL_DIR = BACKEND_DIR / "sql"
sys.path.insert(0, str(BACKEND_DIR))


def sqlite_path_from_url(url: str) -> str:
    prefix = "sqlite:///"
    if not url.startswith(prefix):
        raise SystemExit(f"init_db.py supports only sqlite URLs, got: {url.split(':', 1)[0]}")
    return url[len(prefix):]


def run_sql_files(connection: sqlite3.Connection, seed: bool = True) -> None:
    connection.executescript((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
    if seed:
        connection.executescript((SQL_DIR / "seed.sql").read_text(encoding="utf-8"))
    connection.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-seed", action="store_true", help="create tables only")
    args = parser.parse_args()

    from app.core.config import get_settings

    path = sqlite_path_from_url(get_settings().database_url)
    with sqlite3.connect(path) as conn:
        run_sql_files(conn, seed=not args.no_seed)
    print(f"Database ready: {path}")


if __name__ == "__main__":
    main()
