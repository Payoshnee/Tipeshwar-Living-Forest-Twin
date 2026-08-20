# Tipeshwar Living Forest Twin Architecture

This repository is structured as a real full-stack project:

- `src/`: React + TypeScript geospatial dashboard.
- `backend/app/`: FastAPI application and local T-Path simulation engine.
- `database/schema.sql`: production-oriented PostgreSQL/PostGIS schema.
- `docs/`: system design, ingestion, AI grounding and deployment notes.

## Runtime Flow

1. The frontend requests `/api/scenarios/{scenario}?view={view}`.
2. FastAPI calls the T-Path simulation engine.
3. The engine creates a landscape feature grid, resistance values, movement consensus, conflict exposure and evidence metadata.
4. The frontend renders the map surface, metrics, intervention comparison and evidence records.
5. The AI guide endpoint answers only from scenario outputs and evidence metadata.

## Database-Backed Mode

Set `TPATH_USE_DATABASE=true` and `DATABASE_URL` to let the scenario endpoint read from `grid_cell` instead of local generated features. If the database is unavailable, the API falls back to the deterministic local engine.

The current implemented ingestion path supports:

- PostGIS schema initialization;
- 500 m study-grid creation;
- OpenStreetMap feature ingestion through Overpass;
- grid feature updates for road exposure, settlement exposure, water proximity and forest context.

## Production Upgrade Path

The current backend runs without a database so it is easy to demo. The production version should replace local generated grid values with PostGIS-backed records:

- ingest Sentinel, Landsat, FIRMS, ERA5, OSM and biodiversity data;
- write normalized feature values into `grid_cell`;
- create versioned `resistance_surface` records;
- store synthetic trajectories in `synthetic_track_point`;
- store movement consensus and conflict exposure by grid cell;
- retrieve evidence records for AI explanations.

## Non-Negotiable Claims Policy

The system must never claim live tiger tracking, individual tiger prediction, official corridor declaration or real GPS telemetry unless authorized data is actually integrated.
