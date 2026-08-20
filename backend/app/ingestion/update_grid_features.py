from __future__ import annotations

from app.db import connect


def update_grid_features() -> None:
    with connect() as connection:
        connection.execute(
            """
            UPDATE grid_cell AS cell
            SET
              road_exposure = LEAST(1, COALESCE(road.score, 0)),
              settlement_exposure = LEAST(1, COALESCE(settlement.score, 0)),
              water_proximity = LEAST(1, COALESCE(water.score, 0)),
              forest_cover = LEAST(1, GREATEST(COALESCE(forest.cover, 0), cell.forest_cover)),
              ndvi = LEAST(1, GREATEST(cell.ndvi, COALESCE(forest.cover, 0) * 0.75)),
              data_coverage = LEAST(1, cell.data_coverage + 0.35),
              updated_at = now()
            FROM grid_cell
            LEFT JOIN LATERAL (
              SELECT EXP(-ST_Distance(ST_Transform(cell.geometry, 3857), ST_Transform(feature.geometry, 3857)) / 1200.0) AS score
              FROM osm_feature feature
              WHERE feature.tags ? 'highway'
              ORDER BY ST_Transform(cell.geometry, 3857) <-> ST_Transform(feature.geometry, 3857)
              LIMIT 1
            ) road ON true
            LEFT JOIN LATERAL (
              SELECT EXP(-ST_Distance(ST_Transform(cell.geometry, 3857), ST_Transform(feature.geometry, 3857)) / 1800.0) AS score
              FROM osm_feature feature
              WHERE feature.tags ? 'place'
              ORDER BY ST_Transform(cell.geometry, 3857) <-> ST_Transform(feature.geometry, 3857)
              LIMIT 1
            ) settlement ON true
            LEFT JOIN LATERAL (
              SELECT EXP(-ST_Distance(ST_Transform(cell.geometry, 3857), ST_Transform(feature.geometry, 3857)) / 1500.0) AS score
              FROM osm_feature feature
              WHERE feature.tags ? 'waterway' OR feature.tags ->> 'natural' = 'water'
              ORDER BY ST_Transform(cell.geometry, 3857) <-> ST_Transform(feature.geometry, 3857)
              LIMIT 1
            ) water ON true
            LEFT JOIN LATERAL (
              SELECT COALESCE(SUM(ST_Area(ST_Intersection(ST_Transform(cell.geometry, 3857), ST_Transform(feature.geometry, 3857)))), 0)
                     / NULLIF(ST_Area(ST_Transform(cell.geometry, 3857)), 0) AS cover
              FROM osm_feature feature
              WHERE feature.tags ->> 'landuse' = 'forest'
                AND ST_Intersects(cell.geometry, feature.geometry)
            ) forest ON true
            """
        )
        connection.commit()
    print("Updated grid features from OSM-derived spatial context.")


def main() -> None:
    update_grid_features()


if __name__ == "__main__":
    main()
