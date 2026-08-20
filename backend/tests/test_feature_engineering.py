import unittest

from app.feature_engineering import (
    CellFeatures,
    conflict_exposure,
    distance_score,
    movement_consensus_from_resistance,
    resistance_from_features,
)


class FeatureEngineeringTest(unittest.TestCase):
    def test_distance_score_decays_with_distance(self):
        self.assertGreater(distance_score(100, 1000), distance_score(2000, 1000))
        self.assertEqual(distance_score(None, 1000), 0.0)

    def test_forest_and_water_reduce_resistance(self):
        connected_habitat = CellFeatures(0.9, 0.8, 0.8, 0.1, 0.1, 0.2, 0.2, 0.1, 0.9)
        exposed_matrix = CellFeatures(0.1, 0.2, 0.1, 0.8, 0.8, 0.6, 0.4, 0.5, 0.7)
        self.assertLess(resistance_from_features(connected_habitat), resistance_from_features(exposed_matrix))

    def test_conflict_requires_movement_and_human_exposure(self):
        features = CellFeatures(0.2, 0.3, 0.2, 0.9, 0.9, 0.5, 0.2, 0.2, 0.8)
        protected = CellFeatures(0.9, 0.8, 0.7, 0.1, 0.1, 0.2, 0.2, 0.1, 0.9)
        resistance = resistance_from_features(features)
        movement = movement_consensus_from_resistance(resistance, features)
        protected_resistance = resistance_from_features(protected)
        protected_movement = movement_consensus_from_resistance(protected_resistance, protected)
        self.assertGreater(conflict_exposure(movement, features), conflict_exposure(protected_movement, protected))


if __name__ == "__main__":
    unittest.main()
