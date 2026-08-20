import tempfile
import unittest
from pathlib import Path

from app.ml.camera_classifier import validate_dataset_layout


class CameraClassifierTest(unittest.TestCase):
    def test_validate_dataset_layout_counts_images(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            tiger = root / "tiger"
            tiger.mkdir()
            (tiger / "a.jpg").write_text("fake", encoding="utf-8")
            (tiger / "note.txt").write_text("not image", encoding="utf-8")
            counts = validate_dataset_layout(root)
            self.assertEqual(counts["tiger"], 1)
            self.assertEqual(counts["leopard"], 0)


if __name__ == "__main__":
    unittest.main()
