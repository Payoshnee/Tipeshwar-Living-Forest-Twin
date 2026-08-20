from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path
from typing import Any

from app.db import connect


def parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def ingest_samples(path: Path, source: str, index_name: str) -> int:
    rows: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(
                {
                    "source": source,
                    "index_name": row.get("index_name") or index_name,
                    "captured_at": parse_date(row.get("captured_at") or row.get("date")),
                    "grid_cell_id": int(row["grid_cell_id"]),
                    "value": float(row["value"]),
                    "raw": json.dumps(row),
                }
            )

    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO raster_index_sample (source, index_name, captured_at, grid_cell_id, value, raw)
                VALUES (%(source)s, %(index_name)s, %(captured_at)s, %(grid_cell_id)s, %(value)s, %(raw)s::jsonb)
                """,
                rows,
            )
        connection.commit()
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest precomputed raster index samples by grid cell.")
    parser.add_argument("csv_path")
    parser.add_argument("--source", default="Sentinel-2")
    parser.add_argument("--index-name", default="ndvi")
    args = parser.parse_args()
    count = ingest_samples(Path(args.csv_path), args.source, args.index_name)
    print(f"Inserted {count} raster index samples.")


if __name__ == "__main__":
    main()
