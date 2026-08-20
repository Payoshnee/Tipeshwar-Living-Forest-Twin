from __future__ import annotations

import argparse
import json
from typing import Any

import requests

from app.config import settings
from app.db import connect


TIPESHWAR_BBOX = (19.78, 78.20, 20.05, 78.55)


def overpass_query(bbox: tuple[float, float, float, float]) -> str:
    south, west, north, east = bbox
    return f"""
    [out:json][timeout:60];
    (
      way["highway"]({south},{west},{north},{east});
      node["place"~"village|hamlet|town"]({south},{west},{north},{east});
      way["natural"="water"]({south},{west},{north},{east});
      way["waterway"]({south},{west},{north},{east});
      way["landuse"~"forest|farmland|orchard"]({south},{west},{north},{east});
      relation["landuse"~"forest|farmland|orchard"]({south},{west},{north},{east});
    );
    out geom;
    """


def fetch_osm(bbox: tuple[float, float, float, float]) -> dict[str, Any]:
    response = requests.post(settings.overpass_url, data={"data": overpass_query(bbox)}, timeout=90)
    response.raise_for_status()
    return response.json()


def insert_osm_features(payload: dict[str, Any]) -> int:
    rows = []
    for element in payload.get("elements", []):
        tags = element.get("tags", {})
        geometry = geometry_from_element(element)
        if not geometry:
            continue
        rows.append({"source": "OpenStreetMap", "external_id": f"{element['type']}/{element['id']}", "tags": json.dumps(tags), "geojson": json.dumps(geometry)})

    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS osm_feature (
              id bigserial PRIMARY KEY,
              source text NOT NULL,
              external_id text UNIQUE NOT NULL,
              tags jsonb NOT NULL,
              geometry geometry(Geometry, 4326) NOT NULL,
              ingested_at timestamptz NOT NULL DEFAULT now()
            )
            """
        )
        with connection.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO osm_feature (source, external_id, tags, geometry)
                VALUES (%(source)s, %(external_id)s, %(tags)s::jsonb, ST_SetSRID(ST_GeomFromGeoJSON(%(geojson)s), 4326))
                ON CONFLICT (external_id)
                DO UPDATE SET tags = EXCLUDED.tags, geometry = EXCLUDED.geometry, ingested_at = now()
                """,
                rows,
            )
        connection.commit()
    return len(rows)


def geometry_from_element(element: dict[str, Any]) -> dict[str, Any] | None:
    if element["type"] == "node" and "lat" in element and "lon" in element:
        return {"type": "Point", "coordinates": [element["lon"], element["lat"]]}
    coords = [[point["lon"], point["lat"]] for point in element.get("geometry", []) if "lon" in point and "lat" in point]
    if len(coords) < 2:
        return None
    if coords[0] == coords[-1] and len(coords) >= 4:
        return {"type": "Polygon", "coordinates": [coords]}
    return {"type": "LineString", "coordinates": coords}


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch OSM roads, settlements, water and land-use context via Overpass.")
    parser.add_argument("--offline-json", help="Use a saved Overpass JSON response instead of calling the network.")
    args = parser.parse_args()
    payload = json.load(open(args.offline_json, encoding="utf-8")) if args.offline_json else fetch_osm(TIPESHWAR_BBOX)
    count = insert_osm_features(payload)
    print(f"Upserted {count} OSM features.")


if __name__ == "__main__":
    main()
