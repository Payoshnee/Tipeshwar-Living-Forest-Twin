from __future__ import annotations

import argparse
import csv
import os
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def build_imagefolder(manifest: Path, output_dir: Path, copy: bool) -> dict[str, int]:
    counts: dict[str, int] = {}
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with manifest.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            source = ROOT / row["local_path"]
            if not source.exists() or source.stat().st_size == 0:
                continue
            split = row["split"]
            if split not in {"train", "val", "test"}:
                continue
            label = row["label"]
            target_dir = output_dir / split / label
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / f"{row['dataset']}_{row['source_id'].replace('/', '_')}{source.suffix.lower()}"
            if copy:
                shutil.copy2(source, target)
            else:
                os.symlink(os.path.relpath(source, target_dir), target)
            counts[f"{split}/{label}"] = counts.get(f"{split}/{label}", 0) + 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an ImageFolder dataset from locally downloaded manifest images.")
    parser.add_argument("--manifest", default="data/processed/camera_classifier/training_manifest.csv")
    parser.add_argument("--output-dir", default="data/processed/camera_classifier/imagefolder")
    parser.add_argument("--copy", action="store_true", help="Copy files instead of creating symlinks.")
    args = parser.parse_args()
    counts = build_imagefolder(ROOT / args.manifest, ROOT / args.output_dir, args.copy)
    for key, value in sorted(counts.items()):
        print(f"{key}: {value}")
    print(f"Wrote {ROOT / args.output_dir}")


if __name__ == "__main__":
    main()
