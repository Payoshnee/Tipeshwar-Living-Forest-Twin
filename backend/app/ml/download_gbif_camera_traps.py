from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


RAJAJI_TIGER_DATASET_KEY = "e61455a4-352d-4c55-83ea-dbca254e3b29"
GBIF_SEARCH_URL = "https://api.gbif.org/v1/occurrence/search"


def fetch_occurrences(dataset_key: str, limit: int) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    offset = 0
    page_size = min(100, limit)
    while len(records) < limit:
        params = urllib.parse.urlencode(
            {
                "datasetKey": dataset_key,
                "mediaType": "StillImage",
                "limit": page_size,
                "offset": offset,
            }
        )
        with urllib.request.urlopen(f"{GBIF_SEARCH_URL}?{params}", timeout=45) as response:
            payload = json.load(response)
        for result in payload.get("results", []):
            if media_url(result):
                records.append(result)
                if len(records) >= limit:
                    break
        if payload.get("endOfRecords") or not payload.get("results"):
            break
        offset += page_size
    return records


def media_url(record: dict[str, Any]) -> str | None:
    for item in record.get("media", []):
        if item.get("type") == "StillImage" and item.get("identifier"):
            return item["identifier"]
    return None


def extension_from_url(url: str) -> str:
    suffix = Path(urllib.parse.urlparse(url).path).suffix.lower()
    return suffix if suffix in {".jpg", ".jpeg", ".png", ".webp"} else ".jpg"


def download_file(url: str, destination: Path) -> bool:
    request = urllib.request.Request(url, headers={"User-Agent": "TipeshwarLivingForestTwin/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            destination.write_bytes(response.read())
        return True
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"Skipped {url}: {error}")
        return False


def download_dataset(output_dir: Path, limit: int, delay_seconds: float) -> dict[str, Any]:
    class_dir = output_dir / "tiger"
    class_dir.mkdir(parents=True, exist_ok=True)
    records = fetch_occurrences(RAJAJI_TIGER_DATASET_KEY, limit)
    manifest: list[dict[str, Any]] = []
    for record in records:
        url = media_url(record)
        if not url:
            continue
        occurrence_key = record.get("key") or record.get("gbifID")
        filename = f"gbif_{occurrence_key}{extension_from_url(url)}"
        destination = class_dir / filename
        ok = destination.exists() or download_file(url, destination)
        if ok:
            manifest.append(
                {
                    "class_name": "tiger",
                    "file": str(destination),
                    "source_url": url,
                    "gbif_key": occurrence_key,
                    "dataset_key": record.get("datasetKey"),
                    "scientific_name": record.get("scientificName"),
                    "license": record.get("license"),
                    "basis_of_record": record.get("basisOfRecord"),
                    "event_date": record.get("eventDate"),
                    "country": record.get("country"),
                }
            )
        time.sleep(delay_seconds)
    metadata = {
        "dataset": "Camera trap database of Tiger from Rajaji National Park",
        "dataset_key": RAJAJI_TIGER_DATASET_KEY,
        "source": "GBIF occurrence API",
        "license": "CC BY-NC 4.0 as reported per occurrence by GBIF",
        "commercial_use": "not permitted without separate permission",
        "downloaded_records": len(manifest),
        "records": manifest,
    }
    (output_dir / "gbif_rajaji_tiger_manifest.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Download a capped GBIF tiger camera-trap subset into class folders.")
    parser.add_argument("--output-dir", default="data/raw/camera_traps")
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--delay-seconds", type=float, default=0.2)
    args = parser.parse_args()
    metadata = download_dataset(Path(args.output_dir), args.limit, args.delay_seconds)
    print(f"Downloaded {metadata['downloaded_records']} tiger images.")
    print(f"Manifest: {Path(args.output_dir) / 'gbif_rajaji_tiger_manifest.json'}")


if __name__ == "__main__":
    main()
