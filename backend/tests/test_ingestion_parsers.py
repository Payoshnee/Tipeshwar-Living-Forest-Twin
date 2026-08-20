import unittest
from datetime import date

from app.ingestion.ingest_firms import row_to_record


class IngestionParserTest(unittest.TestCase):
    def test_firms_row_to_record(self):
        row = {
            "latitude": "20.01",
            "longitude": "78.33",
            "acq_date": "2026-01-15",
            "confidence": "nominal",
            "frp": "12.5",
            "bright_ti4": "331.2",
        }
        record = row_to_record(row, "NASA FIRMS")
        self.assertEqual(record["source"], "NASA FIRMS")
        self.assertEqual(record["acquisition_date"], date(2026, 1, 15))
        self.assertEqual(record["latitude"], 20.01)
        self.assertEqual(record["longitude"], 78.33)
        self.assertEqual(record["frp"], 12.5)


if __name__ == "__main__":
    unittest.main()
