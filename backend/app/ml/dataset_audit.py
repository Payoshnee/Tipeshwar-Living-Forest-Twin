from __future__ import annotations

import csv
import json
import zipfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = ROOT / "data" / "raw" / "camera_traps"


def read_coco_zip(path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(path) as archive:
        with archive.open(archive.namelist()[0]) as handle:
            return json.load(handle)


def audit_wcs() -> dict[str, Any]:
    metadata_dir = DATA_ROOT / "WCS" / "metadata"
    species_path = metadata_dir / "WCS Species List.csv"
    annotation_path = metadata_dir / "wcs_camera_traps.json.zip"
    species_rows = []
    if species_path.exists():
        with species_path.open(encoding="utf-8") as handle:
            for row in csv.reader(handle):
                if len(row) >= 2:
                    species_rows.append({"name": row[0], "count": int(row[1])})
    result: dict[str, Any] = {
        "species_list": str(species_path),
        "annotations": str(annotation_path),
        "species_count": len(species_rows),
        "target_counts": {
            row["name"]: row["count"]
            for row in species_rows
            if row["name"] in {"panthera tigris", "panthera pardus", "empty", "human"}
        },
    }
    if annotation_path.exists():
        data = read_coco_zip(annotation_path)
        result.update(
            {
                "images": len(data.get("images", [])),
                "annotations_count": len(data.get("annotations", [])),
                "categories": len(data.get("categories", [])),
            }
        )
    return result


def audit_rajaji() -> dict[str, Any]:
    rajaji_dir = DATA_ROOT / "rajaji"
    multimedia_path = rajaji_dir / "multimedia.txt"
    occurrence_path = rajaji_dir / "occurrence.txt"
    image_urls = 0
    if multimedia_path.exists():
        with multimedia_path.open(encoding="utf-8", errors="replace") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            for row in reader:
                if (row.get("identifier") or "").startswith(("http://", "https://")):
                    image_urls += 1
    occurrences = 0
    if occurrence_path.exists():
        with occurrence_path.open(encoding="utf-8", errors="replace") as handle:
            occurrences = max(0, sum(1 for _ in handle) - 1)
    return {"multimedia": str(multimedia_path), "occurrence": str(occurrence_path), "image_urls": image_urls, "occurrences": occurrences}


def audit_caltech() -> dict[str, Any]:
    metadata_dir = DATA_ROOT / "caltech" / "metadata"
    annotation_path = metadata_dir / "caltech_camera_traps.json.zip"
    split_path = metadata_dir / "CaltechCameraTrapsSplits_v0.json"
    data = read_coco_zip(annotation_path) if annotation_path.exists() else {}
    return {
        "annotations": str(annotation_path),
        "splits": str(split_path),
        "images": len(data.get("images", [])),
        "annotations_count": len(data.get("annotations", [])),
        "categories": [category["name"] for category in data.get("categories", [])],
    }


def main() -> None:
    report = {
        "wcs": audit_wcs(),
        "rajaji": audit_rajaji(),
        "caltech": audit_caltech(),
        "dryad_tiger": {
            "records": str(DATA_ROOT / "dryad_tiger" / "EERecords.csv"),
            "note": "Metadata/activity records only; not an image training dataset in the downloaded files.",
        },
    }
    output = ROOT / "data" / "processed" / "camera_dataset_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
