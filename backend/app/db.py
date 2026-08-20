from __future__ import annotations

from collections.abc import Iterable
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

from .config import settings


class DatabaseNotConfigured(RuntimeError):
    pass


def require_database_url() -> str:
    if not settings.database_url:
        raise DatabaseNotConfigured("DATABASE_URL is not set. Set it to a PostgreSQL/PostGIS connection string.")
    return settings.database_url


@contextmanager
def connect():
    with psycopg.connect(require_database_url(), row_factory=dict_row) as connection:
        yield connection


def run_sql_file(path: str | Path) -> None:
    sql = Path(path).read_text(encoding="utf-8")
    with connect() as connection:
        connection.execute(sql)
        connection.commit()


def execute_many(query: str, rows: Iterable[dict[str, Any]]) -> int:
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(query, list(rows))
        connection.commit()
        return cursor.rowcount


def fetch_all(query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, params or {})
            return list(cursor.fetchall())
