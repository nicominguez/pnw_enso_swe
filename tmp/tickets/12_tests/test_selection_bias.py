import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.calc.measure_selection_bias import measure_selection_bias


class SelectionBiasTests(unittest.TestCase):
    def test_compares_cell_seasons_using_distinct_season_support(self):
        rows = []
        for season_index in range(20):
            for station_name in ("Eligible low", "Eligible high"):
                rows.append(
                    {
                        "station_name": station_name,
                        "season": 2000 + season_index,
                        "huc6": "111111",
                        "elevation_m": 100.0,
                        "SWE_mm": 10.0 + season_index,
                        "ENSO_c": float(season_index),
                    }
                )
        for season_index in range(19):
            for station_name in ("Excluded low", "Excluded high"):
                rows.append(
                    {
                        "station_name": station_name,
                        "season": 2000 + season_index,
                        "huc6": "222222",
                        "elevation_m": 300.0,
                        "SWE_mm": 1000.0,
                        "ENSO_c": float(season_index),
                    }
                )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds2.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            result_path.write_text(json.dumps({"existing_result": True}))

            result = measure_selection_bias(dataset_path, result_path)

            saved_result = json.loads(result_path.read_text())

        comparison = result["selection_bias"]
        self.assertEqual(comparison["before_filter"]["row_count"], 78)
        self.assertEqual(comparison["before_filter"]["station_count"], 4)
        self.assertEqual(comparison["before_filter"]["cell_season_count"], 39)
        self.assertEqual(comparison["after_filter"]["row_count"], 40)
        self.assertEqual(comparison["after_filter"]["station_count"], 2)
        self.assertEqual(comparison["after_filter"]["cell_season_count"], 20)
        self.assertEqual(comparison["after_filter"]["pearson_r"], 1.0)
        self.assertNotEqual(comparison["before_filter"]["pearson_r"], 1.0)
        self.assertEqual(comparison["support"]["excluded"]["season_count"], 19)
        self.assertEqual(comparison["support"]["excluded"]["min_SWE_mm"], 1000.0)
        self.assertEqual(comparison["support"]["retained"]["max_SWE_mm"], 29.0)
        self.assertEqual(comparison["filter"]["minimum_cell_seasons"], 20)
        self.assertEqual(saved_result["existing_result"], True)
        self.assertEqual(saved_result["selection_bias"], comparison)


if __name__ == "__main__":
    unittest.main()
