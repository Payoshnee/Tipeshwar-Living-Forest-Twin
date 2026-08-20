# Data Pipeline Plan

## Public Data Sources

- Sentinel-2: NDVI, NDWI, NDMI, NBR and vegetation condition.
- Landsat: historical change and longer time-series context.
- OpenStreetMap: roads, settlements, water and infrastructure context.
- NASA FIRMS: historical fire detections.
- ERA5 / ERA5-Land: climate and soil-moisture proxies.
- Global Forest Watch: forest-cover and disturbance context.
- GBIF / iNaturalist / eBird: public biodiversity context with sensitive points generalized.
- LILA BC or similar licensed datasets: camera-trap ML demonstration data.

## Processing Stages

1. Download or query source data for the Tipeshwar landscape.
2. Validate licenses, spatial coverage, timestamps and quality.
3. Reproject and clip all data to the study region.
4. Build a 250 m or 500 m grid.
5. Calculate normalized grid-cell features.
6. Generate resistance surfaces with model-versioned parameters.
7. Run connectivity and synthetic dispersal simulations.
8. Store consensus, conflict exposure and uncertainty.
9. Attach `evidence_record` rows for inspectability.

## Implemented Local Ingestion Commands

The repository includes a first real-data ingestion path:

```bash
export DATABASE_URL="postgresql://user:password@localhost:5432/tipeshwar"
cd backend
PYTHONPATH=. .venv/bin/python -m app.ingestion.init_db
PYTHONPATH=. .venv/bin/python -m app.ingestion.create_grid --resolution-m 500
PYTHONPATH=. .venv/bin/python -m app.ingestion.ingest_osm
PYTHONPATH=. .venv/bin/python -m app.ingestion.update_grid_features
```

This creates the PostGIS schema, builds a Tipeshwar-area grid, fetches OpenStreetMap context through Overpass, stores raw OSM geometries and derives grid-cell road, settlement, water and forest-context features.

## FIRMS Fire Disturbance

Download a CSV from NASA FIRMS for the study area, then run:

```bash
PYTHONPATH=. .venv/bin/python -m app.ingestion.ingest_firms path/to/firms.csv
PYTHONPATH=. .venv/bin/python -m app.ingestion.update_fire_exposure --days 3650
```

The raw detections are stored in `fire_detection`. The grid update calculates `fire_exposure` from detection proximity and FRP.

## Sentinel-Style Raster Indices

The project now supports file-based ingestion of precomputed raster samples:

```bash
PYTHONPATH=. .venv/bin/python -m app.ingestion.ingest_raster_samples path/to/samples.csv --index-name ndvi
PYTHONPATH=. .venv/bin/python -m app.ingestion.update_raster_features
```

Expected CSV:

```csv
grid_cell_id,index_name,value,captured_at
1,ndvi,0.72,2026-01-15
1,ndwi,0.41,2026-01-15
2,forest_cover,0.84,2026-01-15
```

This intentionally separates raster processing from database ingestion. A later GDAL/Rasterio job can generate this sample CSV from Sentinel-2 or Landsat rasters.

ERA5 ingestion should follow the same pattern: keep raw/source-derived records, calculate normalized grid-cell features, version the transformation and attach evidence records.

## Camera-Trap ML

The first model should use transfer learning, not a from-scratch CNN:

- detector or crop stage where practical;
- ImageNet-pretrained ResNet18 or EfficientNet;
- classes: tiger, leopard, prey, human, other;
- metrics: precision, recall, F1, confusion matrix, calibration.

This module demonstrates observation ingestion. It is not an official Tipeshwar camera-trap model until validated on authorized local data.
