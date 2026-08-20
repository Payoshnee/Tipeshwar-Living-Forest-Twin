# AI Forest Guide

The AI layer is a grounded explanation system, not a free-form claim generator.

## Retrieval Inputs

For every spatial answer, retrieve:

- selected grid cells;
- feature values and resistance scores;
- simulation run metadata;
- movement consensus and uncertainty;
- conflict exposure components;
- evidence records;
- data-source limitations;
- model version and random seed.

## Answer Rules

The guide must:

- distinguish observed, reported, derived, modelled, simulated and generated information;
- say when no real tiger GPS-collar data is available;
- avoid individual animal predictions;
- cite datasets and model outputs used for the answer;
- expose uncertainty and calibration limits;
- refuse unsupported claims about real-time tiger presence.

## Example Safe Answer

This area appears as a high-consensus simulated corridor because the current resistance surface assigns lower movement resistance to connected forest and water-proximate cells, while nearby road and settlement features increase conflict exposure. The result comes from a synthetic T-Path ensemble, not from real tiger telemetry.
