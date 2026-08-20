# Camera Classifier Training Plan

Dataset directory: `data/raw/camera_traps`

## Class Counts

- tiger: 0
- leopard: 0
- prey: 0
- human: 0
- other: 0

## Required Before Training

- Verify image licenses.
- Split train/validation/test without leakage.
- Use ImageNet-pretrained ResNet18 or EfficientNet.
- Report precision, recall, F1 and confusion matrix.
- Keep human verification in the observation pipeline.

No model artifact is produced by this planning command.