from __future__ import annotations

from app.db import connect


def update_raster_features() -> None:
    with connect() as connection:
        connection.execute(
            """
            WITH latest AS (
              SELECT DISTINCT ON (grid_cell_id, lower(index_name))
                grid_cell_id,
                lower(index_name) AS index_name,
                value
              FROM raster_index_sample
              ORDER BY grid_cell_id, lower(index_name), captured_at DESC NULLS LAST, ingested_at DESC
            ),
            pivoted AS (
              SELECT
                grid_cell_id,
                MAX(value) FILTER (WHERE index_name = 'ndvi') AS ndvi,
                MAX(value) FILTER (WHERE index_name IN ('ndwi', 'water_proximity')) AS ndwi,
                MAX(value) FILTER (WHERE index_name IN ('forest_cover', 'tree_cover')) AS forest_cover,
                MAX(value) FILTER (WHERE index_name IN ('fragmentation')) AS fragmentation
              FROM latest
              GROUP BY grid_cell_id
            )
            UPDATE grid_cell AS cell
            SET
              ndvi = LEAST(1, GREATEST(0, COALESCE(pivoted.ndvi, cell.ndvi))),
              water_proximity = LEAST(1, GREATEST(cell.water_proximity, COALESCE(pivoted.ndwi, 0))),
              forest_cover = LEAST(1, GREATEST(cell.forest_cover, COALESCE(pivoted.forest_cover, 0))),
              fragmentation = LEAST(1, GREATEST(cell.fragmentation, COALESCE(pivoted.fragmentation, 0))),
              data_coverage = LEAST(1, cell.data_coverage + 0.25),
              updated_at = now()
            FROM pivoted
            WHERE cell.id = pivoted.grid_cell_id
            """
        )
        connection.commit()
    print("Updated grid features from raster index samples.")


def main() -> None:
    update_raster_features()


if __name__ == "__main__":
    main()
