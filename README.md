# Tipeshwar Living Forest Twin

An AI-powered geospatial digital twin for the Tipeshwar Wildlife Sanctuary landscape.

The project combines a map-first frontend, a FastAPI backend, a local forest resistance simulation engine, camera-trap ML workflow, public-data ingestion scaffolding, and an evidence-aware AI guide. The goal is to help forest teams, researchers, and decision-makers understand forest condition, wildlife connectivity, corridor pressure, fire/water/weather stress, and what is still uncertain.

## Interview Summary

If someone asks, "What is this project about?", the short answer is:

> Tipeshwar Living Forest Twin is a full-stack conservation intelligence platform. It turns forest evidence such as satellite vegetation signals, water context, fire detections, roads, settlements, biodiversity observations, camera-trap ML outputs, and simulation models into an interactive dashboard and living map for Tipeshwar Wildlife Sanctuary. The system does not claim live tiger tracking. Instead, it clearly separates observed data, derived indicators, simulated movement, and AI-generated explanations.

The project is designed around a real-world use case: a forest officer, ranger, researcher, or district-level stakeholder needs more than a static report. They need a way to inspect the landscape, ask questions, compare scenarios, export an advisory, and understand the confidence behind each result.

## Why This Project Matters

Forest management is spatial, seasonal, and uncertain. In a landscape like Tipeshwar, wildlife movement and risk change with forest cover, water availability, roads, settlements, fire history, and observation gaps.

Traditional dashboards often show static charts. This project tries to make the forest itself the interface:

- a map-first Living Map for field-style exploration;
- a dashboard for metrics, models, and evidence;
- scenario controls for testing interventions;
- AI search that explains results without pretending uncertain data is truth;
- export tools for people who need reports or GIS files outside the web app.

## Core Product Flow

```text
Home / Login / Register
        ↓
Dashboard
        ↓
Living Map
```

### Home

The home page introduces the Tipeshwar Living Forest Twin, what it does, what data sources it uses, and what kind of decisions it supports.

### Login And Register

The frontend includes login and register pages connected to local FastAPI auth endpoints. The current auth is local/demo authentication, designed to prove the product flow rather than replace production identity management.

### Dashboard

The dashboard is the main workspace after login. It shows:

- current forest risk metrics;
- model registry status;
- evidence engine;
- forest futures scenario controls;
- camera-trap AI workbench;
- export actions;
- access to API documentation;
- entry point into the Living Map.

### Living Map

The Living Map is a full-screen map workspace inspired by map products like Google Maps and weather dashboards. It includes:

- fixed Tipeshwar map bounds;
- 2D top view;
- 3D tilt / fly view;
- map search connected to the AI guide;
- layer buttons for forest, water, weather, fire, conflict, biodiversity, and corridors;
- weather-style airflow overlay;
- seasonal map state;
- corridor preset for the Tipeshwar-Kawal / NH-44 corridor context.

## Major Project Features

### 1. Living Map

The Living Map is the main geospatial interface. It uses MapLibre GL and real map tiles, centered on Tipeshwar.

Current capabilities:

- real interactive map canvas;
- fixed sanctuary-area bounds;
- 2D and 3D viewing controls;
- vegetation overlay;
- water overlay;
- weather airflow overlay;
- fire pressure overlay;
- conflict exposure overlay;
- biodiversity / movement records overlay;
- corridor overlay;
- labels and annotations;
- Tipeshwar-Kawal corridor preset.

Important note: the current Tipeshwar boundary polygon is an approximate area of interest. The production version should replace it with an official protected-area boundary from an approved source such as WDPA, OSM relation data, or government GIS data.

### 2. AI Search / Forest Guide

The map search connects to the backend `/api/guide` endpoint.

Users can ask questions such as:

- "Why is this corridor important?"
- "Where is conflict exposure high?"
- "What happens in peak summer?"
- "What do we not know from the evidence?"
- "Is the camera model production-ready?"

The AI guide is intentionally evidence-aware. It should not invent claims. It must separate:

- observed evidence;
- derived indicators;
- simulated outputs;
- generated explanations;
- unknown or insufficient evidence.

### 3. T-Path Resistance And Connectivity Engine

The T-Path engine is the current real analytical model in the project.

It produces:

- landscape resistance;
- connectivity score;
- movement consensus;
- conflict exposure;
- uncertainty;
- simulated corridor paths.

The engine is deterministic and local, so it can run without a database. When PostGIS mode is enabled, the API can use database-backed grid features instead of generated fallback cells.

Critical honesty statement:

> T-Path output is simulated landscape movement potential. It is not live tiger tracking, GPS collar data, or individual animal prediction.

### 4. Seasonal Timeline Scrubber

Tipeshwar changes across seasons. Movement and risk patterns differ between peak summer and post-monsoon conditions.

The UI includes seasonal states:

- Peak Summer;
- Monsoon;
- Post-Monsoon;
- Winter.

Changing the season updates map behavior, including:

- vegetation greenness;
- tree/forest density;
- water body size;
- seasonal interpretation of movement pressure.

### 5. Forest Futures / Scenario Lab

The scenario lab lets users test counterfactual futures.

Implemented scenarios include:

- baseline;
- wildlife crossing;
- habitat restoration;
- road expansion;
- drier 2035.

The futures endpoint models how changes in temperature, rainfall, dry-season days, and restoration can affect:

- vegetation stress;
- water stress;
- fire vulnerability;
- habitat pressure;
- uncertainty.

These outputs are simulations, not forecasts.

### 6. Conflict Exposure Intelligence

The project includes a conflict exposure view that combines movement potential with human-pressure features such as roads and settlement context.

The purpose is to identify areas where wildlife movement potential may intersect with human infrastructure or activity.

### 7. Corridor Intelligence

Corridors are not shown as generic lines only. The project includes a named corridor preset:

- Tipeshwar-Kawal corridor context;
- NH-44 highway pinch-point focus.

This grounds the map in a real conservation planning problem: movement between protected areas and the risk created by highways and fragmented habitat.

### 8. Camera-Trap AI Workbench

The dashboard includes an interactive camera-trap inference workbench.

It shows:

- sample camera-trap scenes;
- upload/select image flow;
- simulated inference result display;
- prediction bars for Tiger, Human, and Empty;
- detection-region UI;
- current model status and limitation.

The current model registry reports a smoke-trained ResNet18 classifier artifact:

```text
data/models/camera_classifier/resnet18_camera_classifier.pt
```

Current smoke evaluation:

```text
accuracy: ~0.788 on 33 test images
tiger F1: ~0.667 on 4 tiger test images
```

This proves the ML pipeline exists, but it is not a validated production wildlife classifier yet.

### 9. Evidence Engine

The Evidence Engine tracks where each result comes from.

Evidence classes include:

- `OBSERVED`
- `REPORTED`
- `DERIVED`
- `MODELLED`
- `SIMULATED`
- `GENERATED`
- `UNKNOWN`

This matters because a conservation dashboard should not present all outputs as equally certain. A road from OSM, an NDVI value from satellite imagery, a generated explanation, and a simulated corridor are different kinds of evidence.

### 10. Ranger Advisory Export

The dashboard includes field-oriented export actions:

- export a one-page PDF ranger advisory;
- export current map overlays as GeoJSON.

The PDF includes:

- current map view;
- selected year;
- selected season;
- scenario;
- risk metrics;
- AI summary;
- model notes;
- safety limitation.

The GeoJSON export is designed for GIS tools such as QGIS or ArcGIS.

### 11. Backend API Documentation

The sidebar links to FastAPI interactive docs:

```text
http://127.0.0.1:8000/docs
```

This demonstrates that the frontend and backend are decoupled through a REST API.

## Architecture

```text
React + TypeScript frontend
        ↓
FastAPI REST backend
        ↓
T-Path simulation engine
        ↓
Evidence/model/data modules
        ↓
Optional PostGIS-backed geospatial ingestion
```

### Frontend

Technology:

- React;
- TypeScript;
- Vite;
- MapLibre GL;
- jsPDF;
- Lucide icons.

Main frontend file:

```text
src/main.tsx
```

Main stylesheet:

```text
src/styles.css
```

### Backend

Technology:

- FastAPI;
- Pydantic schemas;
- Python simulation modules;
- optional PostgreSQL/PostGIS integration.

Important backend files:

```text
backend/app/main.py
backend/app/schemas.py
backend/app/simulation.py
backend/app/living_forest.py
backend/app/repository.py
backend/app/feature_engineering.py
```

### Database / GIS

The project contains a production-oriented PostGIS schema:

```text
database/schema.sql
```

The planned production data path is:

```text
public data download
        ↓
geospatial ingestion workers
        ↓
PostgreSQL/PostGIS
        ↓
feature engineering
        ↓
simulation/model outputs
        ↓
API
        ↓
frontend map and dashboard
```

## Backend API Endpoints

Health:

```text
GET /health
```

Auth:

```text
POST /api/auth/register
POST /api/auth/login
```

Scenario engine:

```text
GET /api/scenarios/{scenario}?view={view}
```

AI guide:

```text
POST /api/guide
```

Overview:

```text
GET /api/twin/overview
```

Timeline:

```text
GET /api/twin/timeline
```

Futures:

```text
POST /api/twin/futures
```

Stories:

```text
GET /api/twin/stories
```

Model registry:

```text
GET /api/models/status
```

## Data Sources And Intended Real-World Ingestion

The project is designed around public and authorized data sources:

- Sentinel-2 / Landsat: vegetation, water, burn and moisture indices;
- NASA FIRMS: fire detections;
- OpenStreetMap: roads, settlements, water features and access context;
- ERA5-Land: rainfall, temperature and soil-moisture proxies;
- GBIF / iNaturalist / eBird: biodiversity occurrence context;
- camera-trap datasets: wildlife image classification pipeline;
- PostGIS: spatial grid, features, evidence records and simulation outputs.

Current sample data:

```text
data/samples/firms_tipeshwar_sample.csv
data/samples/raster_index_samples.csv
data/registry/datasets.yaml
```

Camera ML processed data:

```text
data/processed/camera_classifier/
```

Model artifacts and reports:

```text
models/
data/models/camera_classifier/
```

## What Is Real Today vs. What Is Planned

### Implemented Today

- React/Vite frontend;
- home/login/register flow;
- dashboard;
- Living Map page;
- MapLibre map integration;
- map overlays;
- seasonal scrubber;
- LLM-connected search endpoint;
- T-Path local simulation engine;
- futures scenario endpoint;
- evidence/source metadata;
- model registry endpoint;
- camera classifier artifact and evaluation report;
- camera workbench UI;
- PDF and GeoJSON export;
- FastAPI docs link;
- backend tests.

### Still Planned / Needs Real Data

- official Tipeshwar sanctuary boundary GeoJSON;
- real Sentinel/Landsat raster processing from raw scenes;
- real FIRMS ingestion for the exact study area;
- production OpenStreetMap/PostGIS feature refresh;
- validated camera-trap classifier trained on a larger licensed dataset;
- real biodiversity ingestion from GBIF/iNaturalist/eBird;
- pgvector or proper retrieval index for richer LLM grounding;
- production authentication;
- production deployment.

## How To Run The Project

Install dependencies:

```bash
npm install
```

Start frontend:

```bash
npm run dev
```

Frontend:

```text
http://127.0.0.1:5173
```

Start backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

## Useful Commands

Run frontend build:

```bash
npm run build
```

Run backend tests:

```bash
npm run test:api
```

Run camera dataset audit:

```bash
npm run ml:audit-data
```

Prepare camera manifests:

```bash
npm run ml:prepare-manifests
```

Train camera classifier:

```bash
npm run ml:train-resnet18
```

Evaluate camera classifier:

```bash
npm run ml:evaluate-resnet18
```

Initialize PostGIS schema:

```bash
npm run db:init
```

Create study grid:

```bash
npm run db:grid
```

Ingest OSM context:

```bash
npm run db:osm
```

## Example API Calls

Scenario API:

```bash
curl "http://127.0.0.1:8000/api/scenarios/baseline?view=connectivity"
```

AI guide:

```bash
curl -X POST "http://127.0.0.1:8000/api/guide" \
  -H "Content-Type: application/json" \
  -d '{"question":"Why does this corridor appear?","scenario":"baseline","view":"connectivity"}'
```

Futures:

```bash
curl -X POST "http://127.0.0.1:8000/api/twin/futures" \
  -H "Content-Type: application/json" \
  -d '{"target_year":2035,"temperature_anomaly_c":2.0,"rainfall_change_pct":-20,"dry_season_days":25,"restoration_pct":10}'
```

Model status:

```bash
curl "http://127.0.0.1:8000/api/models/status"
```

## Interview Talking Points

Use these points if asked to explain the project.

### What problem does it solve?

It helps users understand a forest landscape using geospatial data, simulation, ML, and AI explanations. Instead of a static report, the user gets a map and dashboard where they can inspect current conditions, test future scenarios, and export outputs for field or GIS use.

### What makes it different?

The project is evidence-aware. It does not just show a fancy map. It tracks what is observed, derived, simulated, or generated, so the user can see the confidence and limitations behind each result.

### What is the AI part?

There are two AI/ML directions:

1. An evidence-aware LLM guide that answers questions about the current map, models and evidence.
2. A camera-trap classifier pipeline using ResNet18, with a local smoke-trained artifact and evaluation report.

### What is the model?

The main implemented model is the T-Path resistance and connectivity engine. It simulates how landscape resistance, forest/water context and human pressure can shape movement corridors and conflict exposure.

### Is it real tiger tracking?

No. This is important. The system does not claim live tiger tracking or GPS-collar movement. It shows simulated movement potential and evidence-backed landscape risk.

### What would you build next?

The next highest-value step is replacing approximate/generated map layers with official and live data:

- official Tipeshwar boundary GeoJSON;
- Sentinel/Landsat raster pipeline;
- FIRMS fire ingestion;
- OSM/PostGIS production feature pipeline;
- larger licensed camera-trap training dataset;
- richer retrieval-grounded AI with vector search.

## Project Principle

```text
Real evidence where available.
Simulation where necessary.
Clear uncertainty everywhere.
No fake claims of live tiger tracking.
```

