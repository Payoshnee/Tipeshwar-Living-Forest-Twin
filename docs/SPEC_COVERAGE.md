# Living Forest Twin Spec Coverage

This file tracks the broader pasted **Tipeshwar Living Forest Twin** specification against the current repo.

## Implemented

- Evidence classes: `OBSERVED`, `REPORTED`, `DERIVED`, `MODELLED`, `SIMULATED`, `GENERATED`, `UNKNOWN`.
- FastAPI analytical backend.
- React/TypeScript frontend.
- T-Path scenario API with resistance, movement consensus, conflict exposure and evidence metadata.
- PostGIS schema with study region, grid cells, fire detections, raster samples, resistance surfaces, scenarios and evidence records.
- OSM ingestion path.
- FIRMS CSV ingestion path.
- Raster-index sample ingestion path for Sentinel/Landsat-style derived features.
- Camera-trap dataset audit, manifest generation, WCS image sampling, ImageFolder creation, ResNet18 training and evaluation.
- Model cards for T-Path and camera classifier.
- Dynamic frontend API integration for scenario, timeline, futures, stories, model status and Ask.
- Forest Futures MVP endpoint.
- Forest Replay MVP endpoint.
- Data-to-story MVP endpoint.
- Research/model-status endpoint.

## Partially Implemented

- Living Map: grid-based dynamic visualization exists; production MapLibre/deck.gl map tiles are not implemented yet.
- Forest Replay: API and UI exist with illustrative timeline values; real Landsat/Sentinel historical raster processing is pending.
- Forest Futures: interactive variables and API exist; full environmental model calibration is pending.
- Knowledge-Gap Radar: model status and design are present; real biodiversity observation ingestion is pending.
- AI Forest Guide: grounded API behavior exists; real pgvector/RAG document retrieval is pending.
- Wildlife Image Recognition: smoke-trained WCS ResNet18 exists; not validated for Tipeshwar camera-trap deployment.
- Data provenance: schema/docs exist; every ingestion job does not yet write full checksums/version records.

## Not Yet Implemented

- GBIF/iNaturalist/eBird ingestion and sensitive coordinate generalization.
- Habitat suitability model with spatial cross-validation.
- Experimental fire-risk model trained from FIRMS labels plus climate/raster covariates.
- Forest condition/resilience composite model.
- OpenAlex/Crossref research ingestion.
- pgvector evidence-document index.
- Strapi CMS.
- Redis/Celery workers.
- MLflow experiment tracking.
- DVC/lakeFS data versioning.
- Multilingual English/Marathi/Hindi interface.
- Three.js/scroll-driven cinematic story mode.
- Production deployment stack with Vercel/FastAPI/PostGIS/R2/monitoring.

## Current Priority

The frontend is no longer static. It now fetches:

- `/api/scenarios/{scenario}`
- `/api/twin/overview`
- `/api/twin/timeline`
- `/api/twin/futures`
- `/api/twin/stories`
- `/api/models/status`
- `/api/guide`

The next high-value engineering step is replacing illustrative timeline/futures values with real GBIF/FIRMS/Sentinel/Landsat-derived records.
