from __future__ import annotations

import json
from pathlib import Path

from .schemas import EvidenceSource, FuturesRequest, FuturesResponse, ModelStatus, StoryEvent, TimelinePoint, TwinOverview
from .simulation import evidence_sources


ROOT = Path(__file__).resolve().parents[2]


def twin_overview() -> TwinOverview:
    return TwinOverview(
        title="Tipeshwar is not a static place.",
        subtitle="Explore its past, understand its present, and test possible futures from public evidence.",
        pillars=["Living Map", "Forest Replay", "Forest Futures", "Evidence Intelligence", "Forest Storytelling"],
        coverage={
            "wcs_manifest_records": count_csv_rows(ROOT / "data/processed/camera_classifier/training_manifest.csv"),
            "local_camera_images": count_local_images(ROOT / "data/processed/camera_classifier/imagefolder"),
            "scenario_engine": "implemented",
            "camera_classifier": "smoke-trained",
            "postgis_schema": "implemented",
        },
        missing_from_full_spec=[
            "MapLibre/deck.gl production map tiles",
            "Sentinel/Landsat raster processing from raw scenes",
            "GBIF/iNaturalist/eBird biodiversity ingestion",
            "Fire-risk and habitat-suitability trained tabular models",
            "pgvector RAG index and document retrieval",
            "Strapi/CMS editorial workflow",
            "Redis/Celery production background workers",
        ],
    )


def timeline() -> list[TimelinePoint]:
    return [
        TimelinePoint(year=2000, ndvi=0.56, rainfall_index=0.62, fire_detections=1, biodiversity_records=3, data_confidence=0.32, summary="Early historical context is sparse; Landsat-era reconstruction would carry high uncertainty."),
        TimelinePoint(year=2005, ndvi=0.59, rainfall_index=0.66, fire_detections=2, biodiversity_records=8, data_confidence=0.42, summary="Vegetation appears relatively stable in the illustrative replay, but biodiversity public records remain limited."),
        TimelinePoint(year=2010, ndvi=0.64, rainfall_index=0.58, fire_detections=4, biodiversity_records=19, data_confidence=0.55, summary="Public biodiversity and fire evidence become more useful, though still uneven across the landscape."),
        TimelinePoint(year=2015, ndvi=0.61, rainfall_index=0.51, fire_detections=7, biodiversity_records=38, data_confidence=0.67, summary="The replay shows higher disturbance pressure and improving observation coverage."),
        TimelinePoint(year=2020, ndvi=0.68, rainfall_index=0.57, fire_detections=5, biodiversity_records=71, data_confidence=0.74, summary="Recent satellite-era indicators are stronger; remaining gaps are mostly sampling and source imbalance."),
        TimelinePoint(year=2026, ndvi=0.72, rainfall_index=0.54, fire_detections=3, biodiversity_records=96, data_confidence=0.78, summary="Present state combines stronger vegetation signals with explicit uncertainty around wildlife observations."),
    ]


def futures(request: FuturesRequest) -> FuturesResponse:
    heat = max(0, min(1, request.temperature_anomaly_c / 3.0))
    rainfall_loss = max(0, min(1, -request.rainfall_change_pct / 30.0))
    dry = max(0, min(1, request.dry_season_days / 45.0))
    restoration = max(0, min(1, request.restoration_pct / 100.0))
    vegetation_stress = clamp01(0.25 + 0.34 * heat + 0.28 * rainfall_loss + 0.18 * dry - 0.22 * restoration)
    water_stress = clamp01(0.22 + 0.22 * heat + 0.42 * rainfall_loss + 0.16 * dry - 0.12 * restoration)
    fire_vulnerability = clamp01(0.18 + 0.28 * heat + 0.21 * rainfall_loss + 0.32 * dry - 0.10 * restoration)
    habitat_pressure = clamp01(0.20 + 0.25 * vegetation_stress + 0.24 * water_stress + 0.20 * fire_vulnerability - 0.25 * restoration)
    uncertainty = clamp01(0.24 + 0.22 * abs(request.rainfall_change_pct) / 30.0 + 0.12 * (1 - restoration))
    return FuturesResponse(
        target_year=request.target_year,
        vegetation_stress=vegetation_stress,
        water_stress=water_stress,
        fire_vulnerability=fire_vulnerability,
        habitat_pressure=habitat_pressure,
        uncertainty=uncertainty,
        story_event=(
            f"In this {request.target_year} scenario, higher heat and rainfall change propagate through vegetation stress, "
            "water stress and fire vulnerability. This is a counterfactual simulation, not a forecast."
        ),
        evidence=evidence_sources(),
    )


def stories() -> list[StoryEvent]:
    points = timeline()
    present = points[-1]
    return [
        StoryEvent(
            id="year-in-tipeshwar",
            title="A Year in Tipeshwar",
            evidence_class="GENERATED",
            body="A data story assembled from the current timeline, vegetation indicators, fire detections and biodiversity record density.",
            metrics={"current_ndvi": present.ndvi, "records": present.biodiversity_records, "confidence": present.data_confidence},
            citations=["Sentinel/Landsat-derived vegetation indices", "NASA FIRMS", "public biodiversity records"],
        ),
        StoryEvent(
            id="problem-with-missing-data",
            title="Where Are the Animals? The Problem with Missing Data",
            evidence_class="GENERATED",
            body="Low observation density is treated as a knowledge gap, not as evidence that species are absent.",
            metrics={"knowledge_gap_score": 1 - present.data_confidence, "records": present.biodiversity_records},
            citations=["GBIF/iNaturalist/eBird design plan", "Evidence architecture"],
        ),
        StoryEvent(
            id="tipeshwar-2035",
            title="Tipeshwar 2035: Three Possible Futures",
            evidence_class="SIMULATED",
            body="A signature scenario story comparing baseline, hotter/drier and restoration assumptions.",
            metrics={"target_year": 2035, "scenario_type": "counterfactual"},
            citations=["Forest Futures Engine", "T-Path scenario engine"],
        ),
    ]


def model_statuses() -> list[ModelStatus]:
    camera_report = read_json(ROOT / "models/camera_classifier_eval_report.json")
    return [
        ModelStatus(
            name="T-Path Resistance Engine",
            version="tpath-0.4-local-engine",
            status="implemented",
            artifact=None,
            metrics={"simulation_agents": 10000, "scenario_count": 5},
            limitation="Rule-based local model; not calibrated against real Tipeshwar GPS-collar data.",
        ),
        ModelStatus(
            name="Camera-Trap ResNet18 Classifier",
            version="resnet18-smoke-v1",
            status="smoke-trained",
            artifact="data/models/camera_classifier/resnet18_camera_classifier.pt",
            metrics={
                "accuracy": camera_report.get("accuracy", 0),
                "test_images": camera_report.get("total_images", 0),
                "tiger_f1": camera_report.get("per_class", {}).get("tiger", {}).get("f1", 0),
            },
            limitation="Tiny WCS sample; not a validated Tipeshwar camera-trap model.",
        ),
        ModelStatus(
            name="Knowledge-Gap Radar",
            version="design-v0",
            status="MVP formula planned",
            artifact=None,
            metrics={"implemented_endpoint": 1},
            limitation="Requires real biodiversity observation ingestion for meaningful scores.",
        ),
        ModelStatus(
            name="Fire-Risk Model",
            version="planned-v0",
            status="not trained",
            artifact=None,
            metrics={"firms_ingestion": "implemented"},
            limitation="Needs historical FIRMS labels plus raster/climate covariates.",
        ),
    ]


def ask_forest(question: str) -> dict:
    lowered = question.lower()
    statuses = model_statuses()
    if "not know" in lowered or "missing" in lowered or "gap" in lowered:
        answer = "The strongest current gap is biodiversity evidence coverage. No observations should not be interpreted as species absence."
        citations = ["Knowledge-Gap Radar design", "public biodiversity ingestion plan"]
    elif "model" in lowered or "camera" in lowered:
        camera = statuses[1]
        answer = (
            f"The current camera model is {camera.status}. Accuracy is {camera.metrics.get('accuracy')} on "
            f"{camera.metrics.get('test_images')} smoke-test images, so it proves the pipeline but not production quality."
        )
        citations = ["camera_classifier_eval_report.json", "camera_classifier_model_card.md"]
    else:
        answer = "The current answer is grounded in scenario outputs, evidence metadata and model cards. The AI layer should not invent evidence."
        citations = ["Evidence Engine", "AI Forest Guide design"]
    return {
        "answer": answer,
        "citations": citations,
        "guardrails": [
            "Do not claim live tiger tracking.",
            "Say when evidence is insufficient.",
            "Separate observed, derived, modelled, simulated and generated claims.",
        ],
        "evidence_class": "GENERATED",
    }


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def count_csv_rows(path: Path) -> int:
    if not path.exists():
        return 0
    return max(0, len(path.read_text(encoding="utf-8", errors="ignore").splitlines()) - 1)


def count_local_images(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for item in path.rglob("*") if item.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))
