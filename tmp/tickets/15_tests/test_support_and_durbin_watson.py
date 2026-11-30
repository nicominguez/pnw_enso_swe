import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.stattools import durbin_watson


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.calc.measure_support_and_durbin_watson import (
    measure_support_and_durbin_watson,
)


class SupportAndDurbinWatsonTests(unittest.TestCase):
    def test_reports_support_counts_and_one_durbin_watson_per_cell(self):
        rows = []
        for cell_id, swe_base in (("111111_1", 100.0), ("222222_2", 200.0)):
            for season_index in range(5):
                season = 2000 + season_index
                enso = float(season_index - 2)
                swe = swe_base + 10.0 * enso + (
                    0.0 if season_index % 2 == 0 else 4.0
                )
                for station_name in ("Station A", "Station B"):
                    rows.append(
                        {
                            "station_name": station_name,
                            "season": season,
                            "cell_id": cell_id,
                            "ENSO_c": enso,
                            "cell_SWE_c": swe,
                            "log1pSWE_mm": __import__("math").log1p(swe),
                        }
                    )

        before_rows = [
            {
                "station_name": station_name,
                "season": season,
            }
            for station_name in ("Station A", "Station B")
            for season in range(2000, 2005)
        ]

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            before_path = tmp_path / "ds2.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            pd.DataFrame(before_rows).to_csv(before_path, index=False)
            result_path.write_text(json.dumps({"existing_result": True}))

            result = measure_support_and_durbin_watson(
                dataset_path,
                result_path,
                pre_condensation_dataset_path=before_path,
            )
            saved_result = json.loads(result_path.read_text())

        analysis = result["support_and_durbin_watson"]
        self.assertEqual(analysis["before_condensation"]["station_count"], 2)
        self.assertEqual(analysis["before_condensation"]["season_count"], 5)
        self.assertEqual(analysis["before_condensation"]["row_count"], 10)
        self.assertEqual(analysis["after_condensation"]["station_count"], 2)
        self.assertEqual(analysis["after_condensation"]["season_count"], 5)
        self.assertEqual(analysis["after_condensation"]["point_count"], 10)
        self.assertEqual(analysis["after_condensation"]["cell_count"], 2)
        self.assertEqual(
            set(analysis["durbin_watson"]["by_cell"]),
            {"111111_1", "222222_2"},
        )

        frame = pd.DataFrame(rows)
        unique = (
            frame.drop_duplicates(["cell_id", "season"])
            .sort_values(["cell_id", "season"])
        )
        for cell_id, cell_rows in unique.groupby("cell_id"):
            exog = sm.add_constant(cell_rows["ENSO_c"].astype(float))
            residuals = sm.OLS(
                cell_rows["log1pSWE_mm"].astype(float),
                exog,
            ).fit().resid
            expected = round(float(durbin_watson(residuals)), 6)
            self.assertEqual(
                analysis["durbin_watson"]["by_cell"][cell_id]["statistic"],
                expected,
            )
        self.assertTrue(saved_result["existing_result"])
        self.assertEqual(saved_result["support_and_durbin_watson"], analysis)


if __name__ == "__main__":
    unittest.main()
