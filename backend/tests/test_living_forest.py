import unittest

from app.living_forest import futures, model_statuses, timeline, twin_overview
from app.schemas import FuturesRequest


class LivingForestTest(unittest.TestCase):
    def test_overview_reports_project_status(self):
        overview = twin_overview()
        self.assertIn("Living Map", overview.pillars)
        self.assertIn("camera_classifier", overview.coverage)

    def test_timeline_has_present_year(self):
        years = [point.year for point in timeline()]
        self.assertIn(2026, years)

    def test_futures_responds_to_hot_dry_scenario(self):
        mild = futures(FuturesRequest(temperature_anomaly_c=0.5, rainfall_change_pct=-2, restoration_pct=0))
        harsh = futures(FuturesRequest(temperature_anomaly_c=2.5, rainfall_change_pct=-20, restoration_pct=0))
        self.assertGreater(harsh.fire_vulnerability, mild.fire_vulnerability)

    def test_model_status_reads_camera_model(self):
        statuses = model_statuses()
        names = [status.name for status in statuses]
        self.assertIn("Camera-Trap ResNet18 Classifier", names)


if __name__ == "__main__":
    unittest.main()
