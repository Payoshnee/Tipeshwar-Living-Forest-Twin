from __future__ import annotations

import math
import random

from .schemas import EvidenceSource, ScenarioName, ScenarioStats, Track, ViewName


MODEL_VERSION = "tpath-0.4-local-engine"
GRID_WIDTH = 18
GRID_HEIGHT = 12
AGENTS = 10_000
SEED = 4219


SCENARIO_DELTAS: dict[ScenarioName, tuple[float, float, float, float, float]] = {
    "baseline": (0, 0, 0, 0, 0),
    "crossing": (-0.05, 0.09, 0.04, -0.12, -0.02),
    "restoration": (-0.09, 0.13, 0.08, -0.06, -0.03),
    "road-growth": (0.11, -0.12, -0.05, 0.18, 0.04),
    "dry-2035": (0.13, -0.16, -0.09, 0.10, 0.09),
}


def clamp(value: float) -> float:
    return min(0.98, max(0.02, value))


def scenario_stats(scenario: ScenarioName) -> ScenarioStats:
    resistance_delta, connectivity_delta, consensus_delta, conflict_delta, uncertainty_delta = SCENARIO_DELTAS[scenario]
    return ScenarioStats(
        resistance=clamp(0.47 + resistance_delta),
        connectivity=clamp(0.58 + connectivity_delta),
        consensus=clamp(0.72 + consensus_delta),
        conflict=clamp(0.61 + conflict_delta),
        uncertainty=clamp(0.34 + uncertainty_delta),
        agents=AGENTS,
        seed=SEED,
        model_version=MODEL_VERSION,
        calibration_note="No real Tipeshwar GPS-collar data is used; movement is a landscape-conditioned simulation.",
    )


def build_cells(view: ViewName, scenario: ScenarioName) -> list[dict]:
    cells: list[dict] = []
    for index in range(GRID_WIDTH * GRID_HEIGHT):
        x = index % GRID_WIDTH
        y = index // GRID_WIDTH
        river = abs(y - (5 + math.sin(x / 2) * 2)) < 1.1
        road = abs(y - 8) < 0.7 and 4 < x < 16
        forest = (x < 7 and y < 7) or (x > 11 and y > 5) or river
        resistance = clamp(0.34 + math.sin(x * 1.7 + y) * 0.16 + (-0.18 if forest else 0.18) + (0.24 if road else 0))

        if scenario == "crossing" and road and 8 < x < 12:
            resistance -= 0.28
        if scenario == "restoration" and 7 < x < 12 and 4 < y < 9:
            resistance -= 0.22
        if scenario == "road-growth" and road:
            resistance += 0.20
        if scenario == "dry-2035" and river:
            resistance += 0.18

        resistance = clamp(resistance)
        movement = clamp(1 - resistance + (0.16 if forest else -0.08) + (0.08 if river else 0))
        conflict = clamp(movement * (0.35 + (0.45 if road else 0) + (0.15 if not forest else 0)))
        kind = "conflict" if view == "conflict" and road else "forest" if forest else "water" if river else "matrix"

        cells.append(
            {
                "id": index,
                "x": x,
                "y": y,
                "kind": kind,
                "value": conflict if view == "conflict" else resistance,
                "resistance": resistance,
                "movement_consensus": movement,
                "conflict_exposure": conflict,
                "label": f"{view.replace('-', ' ').title()} cell {index + 1}",
            }
        )
    return cells


def build_tracks(scenario: ScenarioName) -> list[Track]:
    rng = random.Random(SEED + sum(ord(char) for char in scenario))
    shift = -2 if scenario == "crossing" else -1 if scenario == "restoration" else 2 if scenario == "dry-2035" else 0
    tracks: list[Track] = []
    for track_id in range(9):
        points: list[tuple[int, int]] = []
        for step in range(8):
            x = min(GRID_WIDTH - 1, max(0, 2 + step * 2 + rng.randint(-1, 1)))
            y = min(GRID_HEIGHT - 1, max(0, 4 + shift + int(math.sin(step + track_id) * 2) + rng.randint(-1, 1)))
            points.append((x, y))
        tracks.append(Track(id=track_id, points=points, consensus=clamp(0.38 + track_id * 0.055)))
    return tracks


def evidence_sources() -> list[EvidenceSource]:
    return [
        EvidenceSource(
            name="Sentinel-2",
            use="NDVI, NDWI, vegetation and water-condition features",
            evidence_class="DERIVED",
            confidence="High",
            limitation="Cloud masking and seasonal compositing must be documented.",
        ),
        EvidenceSource(
            name="OpenStreetMap",
            use="Roads, settlements and water context",
            evidence_class="OBSERVED",
            confidence="Medium",
            limitation="Mapping completeness varies by area and must be validated.",
        ),
        EvidenceSource(
            name="NASA FIRMS",
            use="Historical satellite fire detections",
            evidence_class="OBSERVED",
            confidence="Medium",
            limitation="Fire detections are satellite observations, not field-verified burn severity.",
        ),
        EvidenceSource(
            name="ERA5-Land",
            use="Rainfall, temperature and soil-moisture proxies",
            evidence_class="DERIVED",
            confidence="Medium",
            limitation="Coarse climate grids need careful interpretation at sanctuary scale.",
        ),
        EvidenceSource(
            name="GBIF / iNaturalist",
            use="Public biodiversity context with generalized sensitive points",
            evidence_class="REPORTED",
            confidence="Low",
            limitation="Citizen-science records include sampling bias and uneven spatial effort.",
        ),
        EvidenceSource(
            name="T-Path synthetic ensemble",
            use="Landscape-conditioned movement trajectories and consensus surface",
            evidence_class="SIMULATED",
            confidence="Low calibration",
            limitation="Synthetic trajectories are not real tiger GPS tracks.",
        ),
    ]


def explain_scenario(view: ViewName, scenario: ScenarioName, stats: ScenarioStats) -> str:
    return (
        f"This {view} result is generated by the local T-Path engine for the {scenario} scenario. "
        f"The run uses {stats.agents:,} synthetic agents, seed {stats.seed}, and model {stats.model_version}. "
        "The output should be read as movement consensus and potential exposure, not as live tracking or individual prediction."
    )
