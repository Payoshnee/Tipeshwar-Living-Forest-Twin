# T-Path Resistance Model Card

## Model Name

`tpath-0.4-local-engine`

## Purpose

Estimate landscape movement resistance, movement consensus and potential conflict exposure from public-data-derived grid-cell features.

## Inputs

Each grid cell may contain:

- forest cover
- NDVI
- water proximity
- road exposure
- settlement exposure
- fragmentation
- slope
- fire exposure
- data coverage

## Current Implementation

The current model is a documented rule-based model, not a trained ML model.

Code:

- `backend/app/feature_engineering.py`
- `backend/app/simulation.py`

Conceptually:

```text
resistance =
  base
  - habitat bonuses
  + road/settlement/fragmentation/slope/fire penalties
  + data uncertainty penalty
```

Conflict exposure is separate:

```text
conflict_exposure =
  movement_consensus
  * human_exposure
```

## Outputs

- resistance score
- movement consensus
- conflict exposure
- uncertainty
- evidence metadata

## Limitations

- Not calibrated with real Tipeshwar tiger GPS-collar data.
- Synthetic movement is not real tiger tracking.
- Coefficients are first-pass assumptions and must be literature-backed/calibrated before scientific use.
- Public datasets may be incomplete or biased.

## Next Model Upgrade

1. Build real PostGIS grid features from OSM/FIRMS/Sentinel.
2. Add literature-backed parameter table.
3. Run sensitivity analysis.
4. Add validation against authorized movement/conflict observations if available.
