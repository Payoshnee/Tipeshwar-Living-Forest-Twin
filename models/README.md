# Models

This directory documents the project models.

## Implemented Now

- `tpath_resistance_model.md`: the current rule-based landscape resistance and conflict exposure model.
- Backend implementation:
  - `backend/app/feature_engineering.py`
  - `backend/app/simulation.py`

## Planned

- Camera-trap classifier training pipeline.
- Model artifacts under `data/models/` or object storage after training.
- MLflow or equivalent model registry for versioned model runs.

No trained camera-trap `.pt` model is included yet because no licensed training dataset has been downloaded or curated in this repo.
