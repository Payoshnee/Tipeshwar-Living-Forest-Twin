# Camera-Trap Classifier Model Card

## Status

Training pipeline implemented. A first smoke-test model artifact exists.

Current local data status:

- WCS metadata downloaded and parsed.
- WCS sample images downloaded for smoke training.
- Rajaji source archive downloaded and parsed, but current multimedia image URLs return HTTP 404.
- Dryad tiger files are metadata/activity records, not image files.
- Caltech metadata downloaded for benchmarking.

Current smoke model:

- artifact: `data/models/camera_classifier/resnet18_camera_classifier.pt`
- evaluation report: `models/camera_classifier_eval_report.json`
- classes: empty, leopard, other_animal, prey, tiger
- test accuracy: 0.788 on 33 local test images
- tiger F1: 0.667 on 4 local tiger test images

This metric is only a pipeline smoke result because the downloaded local sample is tiny.

## Intended Architecture

- ImageNet-pretrained ResNet18 or EfficientNet
- Transfer learning
- Classes:
  - tiger
  - leopard
  - prey
  - human
  - other

## Dataset Requirement

Before training, select a properly licensed dataset such as LILA BC and verify:

- tiger images exist;
- leopard/prey/human classes exist;
- class balance is acceptable;
- license permits use;
- geographic bias is documented;
- train/validation/test split avoids leakage.

## Evaluation

Report:

- precision
- recall
- F1
- confusion matrix
- per-class accuracy
- calibration

## Safety Limitation

The current classifier demonstrates the observation-ingestion and training pipeline. It should not be presented as an official Tipeshwar camera-trap model unless trained on a much larger curated dataset and validated on authorized local data.

## Implemented Commands

```bash
npm run ml:audit-data
npm run ml:prepare-manifests
npm run ml:download-wcs-sample
npm run ml:image-report
npm run ml:build-imagefolder
npm run ml:train-resnet18
npm run ml:evaluate-resnet18
```

`ml:train-resnet18` requires PyTorch and torchvision.
