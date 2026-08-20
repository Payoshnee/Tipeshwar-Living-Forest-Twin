from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import DatabaseNotConfigured
from .living_forest import ask_forest, futures, model_statuses, stories, timeline, twin_overview
from .repository import build_cells_from_database
from .schemas import AuthRequest, AuthResponse, FuturesRequest, FuturesResponse, GuideRequest, GuideResponse, ModelStatus, ScenarioName, ScenarioResponse, StoryEvent, TimelinePoint, TwinOverview, ViewName
from .simulation import build_cells, build_tracks, evidence_sources, explain_scenario, scenario_stats


app = FastAPI(
    title="Tipeshwar Living Forest Twin API",
    version="0.1.0",
    description="Local API for T-Path landscape resistance, synthetic dispersal, conflict exposure and evidence-aware AI.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "tipeshwar-living-forest-twin-api"}


@app.post("/api/auth/register", response_model=AuthResponse)
def register(request: AuthRequest) -> AuthResponse:
    display_name = request.name or request.email.split("@")[0] or "Forest Analyst"
    return AuthResponse(
        token=f"local-demo-token:{request.email}",
        user={"name": display_name, "email": request.email, "role": "Forest Analyst"},
    )


@app.post("/api/auth/login", response_model=AuthResponse)
def login(request: AuthRequest) -> AuthResponse:
    display_name = request.name or request.email.split("@")[0] or "Forest Analyst"
    return AuthResponse(
        token=f"local-demo-token:{request.email}",
        user={"name": display_name, "email": request.email, "role": "Forest Analyst"},
    )


@app.get("/api/scenarios/{scenario}", response_model=ScenarioResponse)
def get_scenario(scenario: ScenarioName, view: ViewName = "connectivity") -> ScenarioResponse:
    stats = scenario_stats(scenario)
    cells = build_cells(view, scenario)
    explanation = explain_scenario(view, scenario, stats)
    if settings.use_database:
        try:
            database_cells = build_cells_from_database(view, scenario)
            if database_cells:
                cells = database_cells
                explanation = (
                    f"This {view} result is generated from PostGIS grid features for the {scenario} scenario. "
                    f"The API still uses model {stats.model_version} and reports synthetic movement consensus, not live tiger tracking."
                )
        except DatabaseNotConfigured:
            explanation = "Database mode was requested but DATABASE_URL is not set. Falling back to the local engine."

    return ScenarioResponse(
        view=view,
        scenario=scenario,
        stats=stats,
        cells=cells,
        tracks=build_tracks(scenario),
        evidence=evidence_sources(),
        explanation=explanation,
    )


@app.post("/api/guide", response_model=GuideResponse)
def guide(request: GuideRequest) -> GuideResponse:
    grounded = ask_forest(request.question)
    return GuideResponse(**grounded)


@app.get("/api/twin/overview", response_model=TwinOverview)
def get_twin_overview() -> TwinOverview:
    return twin_overview()


@app.get("/api/twin/timeline", response_model=list[TimelinePoint])
def get_timeline() -> list[TimelinePoint]:
    return timeline()


@app.post("/api/twin/futures", response_model=FuturesResponse)
def run_futures(request: FuturesRequest) -> FuturesResponse:
    return futures(request)


@app.get("/api/twin/stories", response_model=list[StoryEvent])
def get_stories() -> list[StoryEvent]:
    return stories()


@app.get("/api/models/status", response_model=list[ModelStatus])
def get_model_statuses() -> list[ModelStatus]:
    return model_statuses()
