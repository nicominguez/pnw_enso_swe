import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.calc.measure_homoscedasticity import measure_homoscedasticity


class HomoscedasticityTests(unittest.TestCase):
    def test_reports_raw_and_transformed_tests_per_unique_cell_season(self):
        rows = []
        for season_index in range(24):
            enso = (season_index % 8) - 3.5
            error_sign = (-1) ** (season_index // 8)
            error_scale = 1 + 0.8 * (enso + 3.5) ** 2
            swe = 100 + 10 * enso + error_sign * error_scale
            for station_name in ("Station A", "Station B"):
                rows.append(
                    {
                        "station_name": station_name,
                        "season": 2000 + season_index,
                        "cell_id": "111111_1",
                        "ENSO_c": enso,
                        "cell_SWE_c": swe,
                        "log1pSWE_mm": math.log1p(swe),
                    }
                )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            result_path.write_text(json.dumps({"existing_result": True}))

            result = measure_homoscedasticity(dataset_path, result_path)

            saved_result = json.loads(result_path.read_text())

        analysis = result["homoscedasticity"]
        self.assertEqual(analysis["alpha"], 0.05)
        self.assertEqual(analysis["test"], "Koenker studentized Breusch-Pagan")
        self.assertEqual(analysis["statistic_name"], "studentized LM statistic")
        for scale in ("raw", "log1p"):
            scale_result = analysis[scale]
            self.assertEqual(scale_result["observation_count"], 24)
            self.assertIsInstance(scale_result["statistic"], float)
            self.assertIsInstance(scale_result["p_value"], float)
            self.assertIn(scale_result["conclusion"], ("reject", "fail_to_reject"))
            self.assertEqual(
                scale_result["conclusion"],
                "reject"
                if scale_result["p_value"] < analysis["alpha"]
                else "fail_to_reject",
            )
        self.assertEqual(analysis["raw"]["conclusion"], "reject")
        self.assertTrue(saved_result["existing_result"])
        self.assertEqual(saved_result["homoscedasticity"], analysis)


if __name__ == "__main__":
    unittest.main()
