from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[3]


def download_file(url: str, output: Path, timeout: int) -> None:
    temp = output.with_suffix(output.suffix + ".part")
    with requests.get(url, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        with temp.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    handle.write(chunk)
    temp.replace(output)


def download_manifest(manifest_path: Path, dataset: str | None, limit: int | None, timeout: int) -> tuple[int, int]:
    downloaded = 0
    failed = 0
    with manifest_path.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if dataset and row["dataset"] != dataset:
                continue
            if limit is not None and downloaded >= limit:
                break
            output = ROOT / row["local_path"]
            output.parent.mkdir(parents=True, exist_ok=True)
            if output.exists() and output.stat().st_size > 0:
                downloaded += 1
                continue
            try:
                download_file(row["image_url"], output, timeout)
                downloaded += 1
                print(f"OK {row['dataset']}:{row['label']} {output}")
            except (OSError, requests.RequestException) as exc:
                failed += 1
                print(f"FAILED {row['image_url']}: {exc}")
    return downloaded, failed


def download_balanced_manifest(manifest_path: Path, dataset: str | None, per_label: int, timeout: int) -> tuple[int, int]:
    present_by_label: dict[str, int] = {}
    attempted_by_label: dict[str, int] = {}
    downloaded = 0
    failed = 0
    records_by_label: dict[str, list[dict[str, str]]] = defaultdict(list)
    with manifest_path.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if dataset and row["dataset"] != dataset:
                continue
            records_by_label[row["label"]].append(row)

    labels = sorted(records_by_label)
    max_rows = max((len(rows) for rows in records_by_label.values()), default=0)
    for index in range(max_rows):
        for label in labels:
            if present_by_label.get(label, 0) >= per_label:
                continue
            if index >= len(records_by_label[label]):
                continue
            row = records_by_label[label][index]
            attempted_by_label[label] = attempted_by_label.get(label, 0) + 1
            output = ROOT / row["local_path"]
            output.parent.mkdir(parents=True, exist_ok=True)
            if output.exists() and output.stat().st_size > 0:
                downloaded += 1
                present_by_label[label] = present_by_label.get(label, 0) + 1
                continue
            try:
                download_file(row["image_url"], output, timeout)
                downloaded += 1
                present_by_label[label] = present_by_label.get(label, 0) + 1
                print(f"OK {row['dataset']}:{row['label']} {output}")
            except (OSError, requests.RequestException) as exc:
                failed += 1
                print(f"FAILED {row['image_url']}: {exc}")
        if labels and all(present_by_label.get(label, 0) >= per_label for label in labels):
            break
    print(f"Present per label: {present_by_label}")
    print(f"Attempted per label: {attempted_by_label}")
    return downloaded, failed


def main() -> None:
    parser = argparse.ArgumentParser(description="Download images listed in a camera-classifier manifest.")
    parser.add_argument("--manifest", default="data/processed/camera_classifier/training_manifest.csv")
    parser.add_argument("--dataset", help="Optional dataset filter, e.g. rajaji or wcs.")
    parser.add_argument("--limit", type=int, help="Maximum number of images to download.")
    parser.add_argument("--per-label", type=int, help="Download this many images per label after filters.")
    parser.add_argument("--timeout", type=int, default=20, help="HTTP timeout per image.")
    args = parser.parse_args()
    if args.per_label:
        downloaded, failed = download_balanced_manifest(ROOT / args.manifest, args.dataset, args.per_label, args.timeout)
    else:
        downloaded, failed = download_manifest(ROOT / args.manifest, args.dataset, args.limit, args.timeout)
    print(f"Downloaded/present: {downloaded}; failed: {failed}")


if __name__ == "__main__":
    main()
