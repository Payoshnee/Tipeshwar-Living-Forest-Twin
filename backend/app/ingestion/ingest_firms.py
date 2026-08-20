from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path
from typing import Any

from app.db import connect


def parse_float(row: dict[str, str], *keys: str) -> float | None:
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            return float(value)
    return None


def parse_date(row: dict[str, str]) -> date:
    value = row.get("acq_date") or row.get("acquisition_date") or row.get("date")
    if not value:
        raise ValueError("FIRMS row is missing acq_date")
    return date.fromisoformat(value)


def row_to_record(row: dict[str, str], source: str) -> dict[str, Any]:
    latitude = parse_float(row, "latitude", "lat")
    longitude = parse_float(row, "longitude", "lon", "lng")
    if latitude is None or longitude is None:
        raise ValueError("FIRMS row is missing latitude/longitude")
    return {
        "source": source,
        "acquisition_date": parse_date(row),
        "confidence": row.get("confidence") or row.get("confidence_text"),
        "frp": parse_float(row, "frp"),
        "brightness": parse_float(row, "bright_ti4", "brightness", "bright_t31"),
        "longitude": longitude,
        "latitude": latitude,
        "raw": json.dumps(row),
    }


def ingest_firms_csv(path: Path, source: str) -> int:
    records: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            records.append(row_to_record(row, source))

    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO fire_detection (
                  source,
                  acquisition_date,
                  confidence,
                  frp,
                  brightness,
                  geometry,
                  raw
                )
                VALUES (
                  %(source)s,
                  %(acquisition_date)s,
                  %(confidence)s,
                  %(frp)s,
                  %(brightness)s,
                  ST_SetSRID(ST_MakePoint(%(longitude)s, %(latitude)s), 4326),
                  %(raw)s::jsonb
                )
                """,
                records,
            )
        connection.commit()
    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest NASA FIRMS CSV fire detections into PostGIS.")
    parser.add_argument("csv_path")
    parser.add_argument("--source", default="NASA FIRMS")
    args = parser.parse_args()
    count = ingest_firms_csv(Path(args.csv_path), args.source)
    print(f"Inserted {count} FIRMS fire detections.")


if __name__ == "__main__":
    main()
