from __future__ import annotations

import csv
import json
import random
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = ROOT / "data" / "raw" / "camera_traps"
OUT_DIR = ROOT / "data" / "processed" / "camera_classifier"
WCS_IMAGE_BASE = "https://storage.googleapis.com/public-datasets-lila/wcs-unzipped/"
CALTECH_IMAGE_BASE = "https://storage.googleapis.com/public-datasets-lila/caltech-unzipped/cct_images/"
TARGET_CLASSES = {"tiger", "leopard", "prey", "other_animal", "empty"}


WCS_CLASS_MAP = {
    "panthera tigris": "tiger",
    "panthera pardus": "leopard",
    "empty": "empty",
}
WCS_PREY_TERMS = (
    "cervus",
    "axis",
    "deer",
    "muntiacus",
    "boselaphus",
    "sus scrofa",
    "rusa",
    "antilocapra",
    "mazama",
)


def read_coco_zip(path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(path) as archive:
        with archive.open(archive.namelist()[0]) as handle:
            return json.load(handle)


def map_wcs_category(name: str) -> str:
    lowered = name.lower()
    if lowered in WCS_CLASS_MAP:
        return WCS_CLASS_MAP[lowered]
    if any(term in lowered for term in WCS_PREY_TERMS):
        return "prey"
    if lowered != "human":
        return "other_animal"
    return "skip"


def build_wcs_records(max_per_class: int) -> list[dict[str, str]]:
    path = DATA_ROOT / "WCS" / "metadata" / "wcs_camera_traps.json.zip"
    if not path.exists():
        return []
    data = read_coco_zip(path)
    images = {image["id"]: image for image in data["images"]}
    categories = {category["id"]: category["name"] for category in data["categories"]}
    by_class: dict[str, list[dict[str, str]]] = defaultdict(list)
    seen_images: set[str] = set()
    for annotation in data["annotations"]:
        image_id = annotation["image_id"]
        if image_id in seen_images:
            continue
        image = images.get(image_id)
        if not image:
            continue
        label = map_wcs_category(categories[annotation["category_id"]])
        if label == "skip" or label not in TARGET_CLASSES:
            continue
        seen_images.add(image_id)
        by_class[label].append(
            {
                "dataset": "wcs",
                "source_id": str(image_id),
                "label": label,
                "image_url": WCS_IMAGE_BASE + image["file_name"],
                "local_path": f"data/raw/camera_traps/WCS/images/{image['file_name']}",
                "split": "unassigned",
            }
        )
    return sample_records(by_class, max_per_class)


def build_rajaji_records() -> list[dict[str, str]]:
    multimedia = DATA_ROOT / "rajaji" / "multimedia.txt"
    if not multimedia.exists():
        return []
    records = []
    with multimedia.open(encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            image_url = row.get("identifier", "")
            if image_url.startswith(("http://", "https://")):
                source_id = row["id"]
                records.append(
                    {
                        "dataset": "rajaji",
                        "source_id": source_id,
                        "label": "tiger",
                        "image_url": image_url,
                        "local_path": f"data/raw/camera_traps/rajaji/images/{source_id}.jpg",
                        "split": "unassigned",
                    }
                )
    return records


def build_caltech_records(max_per_class: int) -> list[dict[str, str]]:
    path = DATA_ROOT / "caltech" / "metadata" / "caltech_camera_traps.json.zip"
    if not path.exists():
        return []
    data = read_coco_zip(path)
    images = {image["id"]: image for image in data["images"]}
    categories = {category["id"]: category["name"] for category in data["categories"]}
    by_class: dict[str, list[dict[str, str]]] = defaultdict(list)
    for annotation in data["annotations"]:
        image = images.get(annotation["image_id"])
        if not image:
            continue
        category = categories[annotation["category_id"]].lower()
        label = "empty" if category == "empty" else "other_animal"
        by_class[label].append(
            {
                "dataset": "caltech",
                "source_id": str(image["id"]),
                "label": label,
                "image_url": CALTECH_IMAGE_BASE + image["file_name"],
                "local_path": f"data/raw/camera_traps/caltech/images/{image['file_name']}",
                "split": "benchmark",
            }
        )
    return sample_records(by_class, max_per_class)


def sample_records(by_class: dict[str, list[dict[str, str]]], max_per_class: int) -> list[dict[str, str]]:
    rng = random.Random(4219)
    records = []
    for label, rows in sorted(by_class.items()):
        rng.shuffle(rows)
        records.extend(rows[:max_per_class])
    return records


def assign_splits(records: list[dict[str, str]]) -> list[dict[str, str]]:
    rng = random.Random(4219)
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for record in records:
        if record["split"] == "benchmark":
            continue
        grouped[record["label"]].append(record)
    for rows in grouped.values():
        rng.shuffle(rows)
        for index, record in enumerate(rows):
            ratio = index / max(1, len(rows))
            record["split"] = "train" if ratio < 0.7 else "val" if ratio < 0.85 else "test"
    return records


def write_manifest(records: list[dict[str, str]], name: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["dataset", "source_id", "label", "image_url", "local_path", "split"])
        writer.writeheader()
        writer.writerows(records)
    return path


def main() -> None:
    training_records = assign_splits(build_wcs_records(max_per_class=1200) + build_rajaji_records())
    benchmark_records = build_caltech_records(max_per_class=500)
    training_path = write_manifest(training_records, "training_manifest.csv")
    benchmark_path = write_manifest(benchmark_records, "benchmark_manifest.csv")
    summary = defaultdict(int)
    for record in training_records:
        summary[(record["dataset"], record["label"], record["split"])] += 1
    print(f"Wrote {training_path} ({len(training_records)} records)")
    print(f"Wrote {benchmark_path} ({len(benchmark_records)} records)")
    for key, value in sorted(summary.items()):
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
