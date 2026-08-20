from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a ResNet18 camera-trap classifier.")
    parser.add_argument("--data-dir", default="data/processed/camera_classifier/imagefolder/test")
    parser.add_argument("--model", default="data/models/camera_classifier/resnet18_camera_classifier.pt")
    parser.add_argument("--output", default="models/camera_classifier_eval_report.json")
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    try:
        import torch
        from torch import nn
        from torch.utils.data import DataLoader
        from torchvision import datasets, models, transforms
    except ImportError as exc:
        raise SystemExit("PyTorch/torchvision are required for evaluation.") from exc

    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        raise SystemExit(f"Missing test directory: {data_dir}")

    checkpoint = torch.load(args.model, map_location="cpu")
    classes = checkpoint["classes"]
    transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    dataset = datasets.ImageFolder(data_dir, transform=transform)
    loader = DataLoader(dataset, batch_size=args.batch_size)

    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    confusion = [[0 for _ in classes] for _ in classes]
    total = 0
    correct = 0
    with torch.no_grad():
        for images, labels in loader:
            predictions = model(images).argmax(dim=1)
            for expected, predicted in zip(labels.tolist(), predictions.tolist()):
                confusion[expected][predicted] += 1
                total += 1
                correct += int(expected == predicted)

    per_class = {}
    for index, class_name in enumerate(classes):
        tp = confusion[index][index]
        fp = sum(confusion[row][index] for row in range(len(classes)) if row != index)
        fn = sum(confusion[index][col] for col in range(len(classes)) if col != index)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[class_name] = {"precision": precision, "recall": recall, "f1": f1, "support": sum(confusion[index])}

    report = {
        "model": args.model,
        "data_dir": args.data_dir,
        "classes": classes,
        "accuracy": correct / total if total else 0.0,
        "total_images": total,
        "per_class": per_class,
        "confusion_matrix": confusion,
        "note": "Smoke evaluation on a tiny downloaded WCS subset; not a production model quality claim.",
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
