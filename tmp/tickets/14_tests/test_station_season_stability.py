import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.calc.measure_station_season_stability import (
    measure_station_season_stability,
)


class StationSeasonStabilityTests(unittest.TestCase):
    def test_detects_roster_shift_toward_higher_swe_stations(self):
        rows = []
        for season in range(2000, 2020):
            if season < 2010:
                stations = (("Low SWE", 50.0), ("Middle SWE", 100.0))
            else:
                stations = (("Middle SWE", 100.0), ("High SWE", 150.0))
            rows.extend(
                {
                    "station_name": station_name,
                    "season": season,
                    "SWE_mm": swe,
                }
                for station_name, swe in stations
            )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            result_path.write_text(json.dumps({
                "existing_result": True,
                "station_season_stability": {"test": "Cochran's Q"},
            }))

            result = measure_station_season_stability(
                dataset_path,
                result_path,
            )
            saved_result = json.loads(result_path.read_text())

        analysis = result["station_snowiness_trend"]
        variance = result["station_season_variance"]
        self.assertEqual(analysis["test"], "OLS linear trend with HAC standard errors")
        self.assertEqual(analysis["station_count"], 3)
        self.assertEqual(analysis["season_count"], 20)
        self.assertAlmostEqual(analysis["slope_mm_per_year"], 3.759398, places=6)
        self.assertGreater(analysis["slope_mm_per_year"], 0)
        self.assertLess(analysis["p_value"], analysis["alpha"])
        self.assertEqual(analysis["conclusion"], "reject")
        self.assertIn("snowier", analysis["interpretation"])
        self.assertIn("SWE~ENSO", analysis["interpretation"])
        self.assertTrue(saved_result["existing_result"])
        self.assertNotIn("station_season_stability", saved_result)
        self.assertEqual(saved_result["station_snowiness_trend"], analysis)
        self.assertEqual(variance["observation_unit"], "station-season")
        self.assertEqual(variance["station_count"], 3)
        self.assertEqual(variance["season_count"], 20)
        self.assertGreaterEqual(
            variance["combined_r_squared"],
            variance["station_only_r_squared"],
        )
        self.assertGreaterEqual(
            variance["combined_r_squared"],
            variance["season_only_r_squared"],
        )
        self.assertGreaterEqual(
            variance["station_incremental_share_of_total_variance"],
            0,
        )
        self.assertGreaterEqual(
            variance["season_incremental_share_of_total_variance"],
            0,
        )
        self.assertNotIn("p_value", variance)
        self.assertIn("independent-row F test", variance["inference"])
        self.assertEqual(saved_result["station_season_variance"], variance)


if __name__ == "__main__":
    unittest.main()
