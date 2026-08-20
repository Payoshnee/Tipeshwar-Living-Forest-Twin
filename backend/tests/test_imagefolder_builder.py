import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.ml.build_local_imagefolder import build_imagefolder


class ImageFolderBuilderTest(unittest.TestCase):
    def test_build_imagefolder_uses_only_present_images(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            image = root / "present.jpg"
            image.write_bytes(b"fake")
            manifest = root / "manifest.csv"
            with manifest.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["dataset", "source_id", "label", "image_url", "local_path", "split"])
                writer.writeheader()
                writer.writerow({"dataset": "x", "source_id": "1", "label": "tiger", "image_url": "", "local_path": "present.jpg", "split": "train"})
                writer.writerow({"dataset": "x", "source_id": "2", "label": "tiger", "image_url": "", "local_path": "missing.jpg", "split": "train"})

            with patch("app.ml.build_local_imagefolder.ROOT", root):
                counts = build_imagefolder(manifest, root / "out", copy=True)

            self.assertEqual(counts["train/tiger"], 1)
            self.assertTrue((root / "out" / "train" / "tiger").exists())


if __name__ == "__main__":
    unittest.main()
