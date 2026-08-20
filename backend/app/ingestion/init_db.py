from __future__ import annotations

from pathlib import Path

from app.db import run_sql_file


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    run_sql_file(root / "database" / "schema.sql")
    print("PostGIS schema initialized.")


if __name__ == "__main__":
    main()
