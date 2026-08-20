from typing import Literal, Optional, Union

from pydantic import BaseModel, Field


ViewName = Literal["landscape", "connectivity", "dispersal", "conflict", "interventions", "evidence"]
ScenarioName = Literal["baseline", "crossing", "restoration", "road-growth", "dry-2035"]
EvidenceClass = Literal["OBSERVED", "REPORTED", "DERIVED", "MODELLED", "SIMULATED", "GENERATED", "UNKNOWN"]


class GridCell(BaseModel):
    id: int
    x: int
    y: int
    kind: str
    value: float = Field(ge=0, le=1)
    resistance: float = Field(ge=0, le=1)
    movement_consensus: float = Field(ge=0, le=1)
    conflict_exposure: float = Field(ge=0, le=1)
    label: str


class Track(BaseModel):
    id: int
    points: list[tuple[int, int]]
    consensus: float = Field(ge=0, le=1)
    evidence_class: EvidenceClass = "SIMULATED"


class ScenarioStats(BaseModel):
    resistance: float = Field(ge=0, le=1)
    connectivity: float = Field(ge=0, le=1)
    consensus: float = Field(ge=0, le=1)
    conflict: float = Field(ge=0, le=1)
    uncertainty: float = Field(ge=0, le=1)
    agents: int
    seed: int
    model_version: str
    calibration_note: str


class EvidenceSource(BaseModel):
    name: str
    use: str
    evidence_class: EvidenceClass
    confidence: str
    limitation: str


class ScenarioResponse(BaseModel):
    view: ViewName
    scenario: ScenarioName
    stats: ScenarioStats
    cells: list[GridCell]
    tracks: list[Track]
    evidence: list[EvidenceSource]
    explanation: str


class GuideRequest(BaseModel):
    question: str
    scenario: ScenarioName = "baseline"
    view: ViewName = "connectivity"


class GuideResponse(BaseModel):
    answer: str
    citations: list[str]
    guardrails: list[str]
    evidence_class: EvidenceClass = "GENERATED"


class TimelinePoint(BaseModel):
    year: int
    ndvi: float = Field(ge=0, le=1)
    rainfall_index: float = Field(ge=0, le=1)
    fire_detections: int
    biodiversity_records: int
    data_confidence: float = Field(ge=0, le=1)
    summary: str


class FuturesRequest(BaseModel):
    target_year: int = 2035
    temperature_anomaly_c: float = 1.5
    rainfall_change_pct: float = -10
    dry_season_days: int = 15
    restoration_pct: float = 0


class FuturesResponse(BaseModel):
    target_year: int
    vegetation_stress: float = Field(ge=0, le=1)
    water_stress: float = Field(ge=0, le=1)
    fire_vulnerability: float = Field(ge=0, le=1)
    habitat_pressure: float = Field(ge=0, le=1)
    uncertainty: float = Field(ge=0, le=1)
    story_event: str
    evidence: list[EvidenceSource]


class StoryEvent(BaseModel):
    id: str
    title: str
    evidence_class: EvidenceClass
    body: str
    metrics: dict[str, Union[float, int, str]]
    citations: list[str]


class ModelStatus(BaseModel):
    name: str
    version: str
    status: str
    artifact: Optional[str] = None
    metrics: dict[str, Union[float, int, str]]
    limitation: str


class TwinOverview(BaseModel):
    title: str
    subtitle: str
    pillars: list[str]
    coverage: dict[str, Union[str, int, float]]
    missing_from_full_spec: list[str]


class AuthRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class AuthResponse(BaseModel):
    token: str
    user: dict[str, str]
