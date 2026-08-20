CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TYPE evidence_class AS ENUM (
  'OBSERVED',
  'REPORTED',
  'DERIVED',
  'MODELLED',
  'SIMULATED',
  'GENERATED',
  'UNKNOWN'
);

CREATE TABLE study_region (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  geometry geometry(MultiPolygon, 4326) NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE data_source (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  provider text NOT NULL,
  license text,
  evidence_class evidence_class NOT NULL,
  url text,
  limitation text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE grid_cell (
  id bigserial PRIMARY KEY,
  region_id uuid REFERENCES study_region(id),
  resolution_m integer NOT NULL,
  geometry geometry(Polygon, 4326) NOT NULL,
  forest_cover double precision NOT NULL DEFAULT 0,
  ndvi double precision NOT NULL DEFAULT 0,
  water_proximity double precision NOT NULL DEFAULT 0,
  road_exposure double precision NOT NULL DEFAULT 0,
  settlement_exposure double precision NOT NULL DEFAULT 0,
  fragmentation double precision NOT NULL DEFAULT 0,
  slope double precision NOT NULL DEFAULT 0,
  fire_exposure double precision NOT NULL DEFAULT 0,
  data_coverage double precision NOT NULL DEFAULT 0,
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX grid_cell_geom_idx ON grid_cell USING gist (geometry);

CREATE TABLE fire_detection (
  id bigserial PRIMARY KEY,
  source text NOT NULL,
  acquisition_date date NOT NULL,
  confidence text,
  frp double precision,
  brightness double precision,
  geometry geometry(Point, 4326) NOT NULL,
  raw jsonb NOT NULL,
  ingested_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX fire_detection_geom_idx ON fire_detection USING gist (geometry);
CREATE INDEX fire_detection_date_idx ON fire_detection (acquisition_date);

CREATE TABLE raster_index_sample (
  id bigserial PRIMARY KEY,
  source text NOT NULL,
  index_name text NOT NULL,
  captured_at date,
  grid_cell_id bigint REFERENCES grid_cell(id),
  value double precision NOT NULL,
  evidence_class evidence_class NOT NULL DEFAULT 'DERIVED',
  raw jsonb NOT NULL DEFAULT '{}'::jsonb,
  ingested_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX raster_index_sample_cell_idx ON raster_index_sample (grid_cell_id, index_name);

CREATE TABLE resistance_surface (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  model_version text NOT NULL,
  scenario_name text NOT NULL,
  parameters jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE resistance_cell (
  surface_id uuid REFERENCES resistance_surface(id) ON DELETE CASCADE,
  grid_cell_id bigint REFERENCES grid_cell(id),
  resistance double precision NOT NULL,
  evidence jsonb NOT NULL,
  PRIMARY KEY (surface_id, grid_cell_id)
);

CREATE TABLE simulation_run (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  surface_id uuid REFERENCES resistance_surface(id),
  model_version text NOT NULL,
  random_seed integer NOT NULL,
  trajectory_count integer NOT NULL,
  start_region text,
  end_region text,
  parameters jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE synthetic_track_point (
  run_id uuid REFERENCES simulation_run(id) ON DELETE CASCADE,
  track_id uuid NOT NULL,
  sequence integer NOT NULL,
  timestamp_simulated timestamptz,
  grid_cell_id bigint REFERENCES grid_cell(id),
  geometry geometry(Point, 4326) NOT NULL,
  resistance double precision NOT NULL,
  movement_probability double precision NOT NULL,
  evidence_class evidence_class NOT NULL DEFAULT 'SIMULATED',
  PRIMARY KEY (run_id, track_id, sequence)
);

CREATE INDEX synthetic_track_point_geom_idx ON synthetic_track_point USING gist (geometry);

CREATE TABLE movement_consensus (
  run_id uuid REFERENCES simulation_run(id) ON DELETE CASCADE,
  grid_cell_id bigint REFERENCES grid_cell(id),
  consensus_score double precision NOT NULL,
  uncertainty double precision NOT NULL,
  PRIMARY KEY (run_id, grid_cell_id)
);

CREATE TABLE conflict_zone (
  run_id uuid REFERENCES simulation_run(id) ON DELETE CASCADE,
  grid_cell_id bigint REFERENCES grid_cell(id),
  movement_score double precision NOT NULL,
  settlement_score double precision NOT NULL,
  road_score double precision NOT NULL,
  agriculture_score double precision NOT NULL,
  exposure_score double precision NOT NULL,
  uncertainty double precision NOT NULL,
  model_version text NOT NULL,
  PRIMARY KEY (run_id, grid_cell_id)
);

CREATE TABLE intervention (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  type text NOT NULL,
  geometry geometry(Geometry, 4326),
  parameters jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE evidence_record (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  subject_type text NOT NULL,
  subject_id text NOT NULL,
  evidence_class evidence_class NOT NULL,
  source_id uuid REFERENCES data_source(id),
  model_version text,
  confidence text NOT NULL,
  explanation text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
