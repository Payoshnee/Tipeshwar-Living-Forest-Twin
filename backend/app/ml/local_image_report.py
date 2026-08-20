from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def report(manifest_path: Path) -> dict[str, dict[str, int]]:
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"manifest": 0, "present": 0, "missing": 0})
    with manifest_path.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            key = f"{row['dataset']}:{row['label']}:{row['split']}"
            counts[key]["manifest"] += 1
            local = ROOT / row["local_path"]
            if local.exists() and local.stat().st_size > 0:
                counts[key]["present"] += 1
            else:
                counts[key]["missing"] += 1
    return dict(sorted(counts.items()))


def main() -> None:
    parser = argparse.ArgumentParser(description="Report local image availability for a manifest.")
    parser.add_argument("--manifest", default="data/processed/camera_classifier/training_manifest.csv")
    args = parser.parse_args()
    result = report(ROOT / args.manifest)
    output = ROOT / "data" / "processed" / "camera_classifier" / "local_image_report.json"
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
