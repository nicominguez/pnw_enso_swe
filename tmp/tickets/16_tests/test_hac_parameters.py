import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.calc.measure_hac_parameters import measure_hac_parameters


class HACParametersTests(unittest.TestCase):
    def test_rejects_calendar_gaps_instead_of_compressing_them(self):
        rows = [
            {
                "station_name": f"Station {season}",
                "season": season,
                "cell_id": "111111_1",
                "ENSO_c": float(season - 2001),
                "log1pSWE_mm": float(season),
            }
            for season in (2000, 2001, 2003)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)

            with self.assertRaisesRegex(ValueError, "calendar gaps"):
                measure_hac_parameters(dataset_path, result_path)

    def test_reports_per_cell_contiguous_season_hac_parameters(self):
        rows = []
        for cell_id in ("111111_1", "222222_2"):
            for season_index, season in enumerate(range(2000, 2024)):
                enso = float((season_index % 6) - 2.5)
                swe = 10.0 + 2.0 * enso + 0.05 * (season_index - 11.5)
                rows.append(
                    {
                        "station_name": f"Station {season}",
                        "season": season,
                        "cell_id": cell_id,
                        "ENSO_c": enso,
                        "log1pSWE_mm": math.log1p(swe),
                    }
                )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            result_path.write_text(
                json.dumps({"existing_result": True})
            )

            result = measure_hac_parameters(dataset_path, result_path)
            saved = json.loads(result_path.read_text())

        analysis = result["hac_parameters"]
        self.assertEqual(
            analysis["kernel"],
            "Bartlett (Newey-West)",
        )
        self.assertEqual(analysis["lag_rule"], "floor(4 * (T / 100) ** (2 / 9))")
        self.assertEqual(analysis["small_sample_correction"], True)
        self.assertEqual(analysis["reference_distribution"], "normal")
        self.assertEqual(analysis["model"], "OLS of log1pSWE_mm on ENSO_c and centered season year, fit separately per cell")

        self.assertEqual(set(analysis["by_cell"]), {"111111_1", "222222_2"})
        for cell_id in analysis["by_cell"]:
            cell = analysis["by_cell"][cell_id]
            self.assertEqual(cell["observation_count"], 24)
            self.assertEqual(cell["hac_max_lags"], 2)
            self.assertEqual(cell["first_season"], 2000)
            self.assertEqual(cell["last_season"], 2023)
            self.assertEqual(set(cell["coefficients"]), {"const", "ENSO_c", "centered_season_year"})
            self.assertGreater(cell["coefficients"]["ENSO_c"], 0.1)
            self.assertLess(cell["coefficients"]["ENSO_c"], 0.3)
            self.assertIn("interpretation", cell)

        self.assertTrue(saved["existing_result"])
        self.assertEqual(saved["hac_parameters"], analysis)


if __name__ == "__main__":
    unittest.main()
