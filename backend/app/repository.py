from __future__ import annotations

from .db import fetch_all
from .feature_engineering import CellFeatures, conflict_exposure, movement_consensus_from_resistance, resistance_from_features
from .schemas import ScenarioName, ViewName


def build_cells_from_database(view: ViewName, scenario: ScenarioName) -> list[dict]:
    rows = fetch_all(
        """
        SELECT
          id,
          forest_cover,
          ndvi,
          water_proximity,
          road_exposure,
          settlement_exposure,
          fragmentation,
          slope,
          fire_exposure,
          data_coverage
        FROM grid_cell
        ORDER BY id
        LIMIT 216
        """
    )
    cells: list[dict] = []
    for index, row in enumerate(rows):
        features = CellFeatures(
            forest_cover=float(row["forest_cover"]),
            ndvi=float(row["ndvi"]),
            water_proximity=float(row["water_proximity"]),
            road_exposure=float(row["road_exposure"]),
            settlement_exposure=float(row["settlement_exposure"]),
            fragmentation=float(row["fragmentation"]),
            slope=float(row["slope"]),
            fire_exposure=float(row["fire_exposure"]),
            data_coverage=float(row["data_coverage"]),
        )
        resistance = apply_scenario(resistance_from_features(features), scenario, features)
        movement = movement_consensus_from_resistance(resistance, features)
        conflict = conflict_exposure(movement, features)
        kind = "conflict" if view == "conflict" and conflict > 0.55 else "forest" if features.forest_cover > 0.55 else "water" if features.water_proximity > 0.65 else "matrix"
        cells.append(
            {
                "id": int(row["id"]),
                "x": index % 18,
                "y": index // 18,
                "kind": kind,
                "value": conflict if view == "conflict" else resistance,
                "resistance": resistance,
                "movement_consensus": movement,
                "conflict_exposure": conflict,
                "label": f"PostGIS {view.replace('-', ' ').title()} cell {row['id']}",
            }
        )
    return cells


def apply_scenario(resistance: float, scenario: ScenarioName, features: CellFeatures) -> float:
    if scenario == "crossing":
        return max(0.0, resistance - 0.12 * features.road_exposure)
    if scenario == "restoration":
        return max(0.0, resistance - 0.16 * (1 - features.forest_cover))
    if scenario == "road-growth":
        return min(1.0, resistance + 0.14)
    if scenario == "dry-2035":
        return min(1.0, resistance + 0.12 * features.water_proximity + 0.08 * features.fire_exposure)
    return resistance
