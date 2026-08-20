from __future__ import annotations

import argparse
from pathlib import Path


CLASSES = ["tiger", "leopard", "prey", "human", "other"]


def validate_dataset_layout(data_dir: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for class_name in CLASSES:
        class_dir = data_dir / class_name
        if not class_dir.exists():
            counts[class_name] = 0
            continue
        counts[class_name] = sum(1 for path in class_dir.rglob("*") if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    return counts


def write_training_plan(data_dir: Path, output_path: Path) -> None:
    counts = validate_dataset_layout(data_dir)
    output_path.write_text(
        "\n".join(
            [
                "# Camera Classifier Training Plan",
                "",
                f"Dataset directory: `{data_dir}`",
                "",
                "## Class Counts",
                "",
                *[f"- {class_name}: {count}" for class_name, count in counts.items()],
                "",
                "## Required Before Training",
                "",
                "- Verify image licenses.",
                "- Split train/validation/test without leakage.",
                "- Use ImageNet-pretrained ResNet18 or EfficientNet.",
                "- Report precision, recall, F1 and confusion matrix.",
                "- Keep human verification in the observation pipeline.",
                "",
                "No model artifact is produced by this planning command.",
            ]
        ),
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate camera-trap dataset layout and write a training plan.")
    parser.add_argument("--data-dir", default="data/raw/camera_traps")
    parser.add_argument("--output", default="models/camera_classifier_training_plan.md")
    args = parser.parse_args()
    write_training_plan(Path(args.data_dir), Path(args.output))
    print(f"Wrote camera-classifier training plan to {args.output}.")


if __name__ == "__main__":
    main()
