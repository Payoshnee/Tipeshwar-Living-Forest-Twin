from __future__ import annotations

import argparse

from app.db import connect


def update_fire_exposure(days: int) -> None:
    with connect() as connection:
        connection.execute(
            """
            UPDATE grid_cell AS cell
            SET
              fire_exposure = LEAST(1, COALESCE(fire.score, 0)),
              data_coverage = LEAST(1, cell.data_coverage + 0.15),
              updated_at = now()
            FROM grid_cell
            LEFT JOIN LATERAL (
              SELECT
                LEAST(
                  1,
                  SUM(
                    EXP(-ST_Distance(ST_Transform(cell.geometry, 3857), ST_Transform(detection.geometry, 3857)) / 2500.0)
                    * CASE
                        WHEN detection.frp IS NULL THEN 0.45
                        ELSE LEAST(1, detection.frp / 80.0)
                      END
                  )
                ) AS score
              FROM fire_detection detection
              WHERE detection.acquisition_date >= CURRENT_DATE - (%(days)s || ' days')::interval
                AND ST_DWithin(ST_Transform(cell.geometry, 3857), ST_Transform(detection.geometry, 3857), 8000)
            ) fire ON true
            """,
            {"days": days},
        )
        connection.commit()
    print(f"Updated grid fire exposure using detections from the last {days} days.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Update grid-cell fire exposure from FIRMS detections.")
    parser.add_argument("--days", type=int, default=3650)
    args = parser.parse_args()
    update_fire_exposure(args.days)


if __name__ == "__main__":
    main()
