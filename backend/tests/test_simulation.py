import unittest

from app.simulation import build_cells, build_tracks, evidence_sources, scenario_stats


class SimulationEngineTest(unittest.TestCase):
    def test_scenario_stats_are_bounded(self):
        stats = scenario_stats("crossing")
        self.assertGreater(stats.connectivity, scenario_stats("baseline").connectivity)
        for value in [stats.resistance, stats.connectivity, stats.consensus, stats.conflict, stats.uncertainty]:
            self.assertGreaterEqual(value, 0)
            self.assertLessEqual(value, 1)

    def test_grid_shape_and_cell_fields(self):
        cells = build_cells("conflict", "baseline")
        self.assertEqual(len(cells), 216)
        first = cells[0]
        self.assertIn("resistance", first)
        self.assertIn("movement_consensus", first)
        self.assertIn("conflict_exposure", first)

    def test_tracks_are_simulated_evidence(self):
        tracks = build_tracks("baseline")
        self.assertEqual(len(tracks), 9)
        self.assertEqual(tracks[0].evidence_class, "SIMULATED")
        self.assertGreater(len(tracks[0].points), 0)

    def test_evidence_sources_include_synthetic_warning(self):
        sources = evidence_sources()
        limitations = " ".join(source.limitation for source in sources)
        self.assertIn("Synthetic trajectories are not real tiger GPS tracks", limitations)


if __name__ == "__main__":
    unittest.main()
