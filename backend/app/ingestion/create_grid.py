from __future__ import annotations

import argparse

from app.db import connect


TIPESHWAR_BBOX = {
    "min_lon": 78.20,
    "min_lat": 19.78,
    "max_lon": 78.55,
    "max_lat": 20.05,
}


def create_grid(region_name: str, resolution_m: int, bbox: dict[str, float]) -> None:
    with connect() as connection:
        region_id = connection.execute(
            """
            INSERT INTO study_region (name, geometry)
            VALUES (
              %(name)s,
              ST_Multi(ST_MakeEnvelope(%(min_lon)s, %(min_lat)s, %(max_lon)s, %(max_lat)s, 4326))
            )
            RETURNING id
            """,
            {"name": region_name, **bbox},
        ).fetchone()["id"]

        connection.execute(
            """
            WITH bounds AS (
              SELECT id, ST_Transform(geometry, 3857) AS geom
              FROM study_region
              WHERE id = %(region_id)s
            ),
            cells AS (
              SELECT
                bounds.id AS region_id,
                (ST_SquareGrid(%(resolution_m)s, bounds.geom)).geom AS geom
              FROM bounds
            )
            INSERT INTO grid_cell (region_id, resolution_m, geometry, data_coverage)
            SELECT region_id, %(resolution_m)s, ST_Transform(geom, 4326), 0.2
            FROM cells
            WHERE ST_Intersects(geom, (SELECT geom FROM bounds))
            """,
            {"region_id": region_id, "resolution_m": resolution_m},
        )
        connection.commit()
    print(f"Created {resolution_m} m grid for {region_name}.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a PostGIS grid for the Tipeshwar study region.")
    parser.add_argument("--name", default="Tipeshwar landscape")
    parser.add_argument("--resolution-m", type=int, default=500)
    args = parser.parse_args()
    create_grid(args.name, args.resolution_m, TIPESHWAR_BBOX)


if __name__ == "__main__":
    main()
