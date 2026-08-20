from __future__ import annotations

from dataclasses import dataclass
from math import exp


@dataclass(frozen=True)
class CellFeatures:
    forest_cover: float
    ndvi: float
    water_proximity: float
    road_exposure: float
    settlement_exposure: float
    fragmentation: float
    slope: float
    fire_exposure: float
    data_coverage: float


def clamp01(value: float) -> float:
    return min(1.0, max(0.0, value))


def distance_score(distance_m: float | None, scale_m: float) -> float:
    if distance_m is None:
        return 0.0
    return clamp01(exp(-max(distance_m, 0) / scale_m))


def resistance_from_features(features: CellFeatures) -> float:
    habitat_bonus = 0.34 * features.forest_cover + 0.20 * features.ndvi + 0.12 * features.water_proximity
    barrier_penalty = (
        0.18 * features.road_exposure
        + 0.18 * features.settlement_exposure
        + 0.12 * features.fragmentation
        + 0.08 * features.slope
        + 0.10 * features.fire_exposure
    )
    uncertainty_penalty = 0.08 * (1 - features.data_coverage)
    return clamp01(0.55 - habitat_bonus + barrier_penalty + uncertainty_penalty)


def movement_consensus_from_resistance(resistance: float, features: CellFeatures) -> float:
    return clamp01(1 - resistance + 0.12 * features.forest_cover + 0.06 * features.water_proximity)


def conflict_exposure(movement_consensus: float, features: CellFeatures) -> float:
    human_exposure = 0.45 * features.settlement_exposure + 0.35 * features.road_exposure + 0.20 * (1 - features.forest_cover)
    return clamp01(movement_consensus * human_exposure)
