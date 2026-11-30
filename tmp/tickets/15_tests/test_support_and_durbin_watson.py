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
        cells = (
            ("111111_1", 100.0, ("Station A", "Station B")),
            ("222222_2", 200.0, ("Station C", "Station D")),
        )
        for cell_id, swe_base, stations in cells:
            for season_index in range(5):
                season = 2000 + season_index
                enso = (-2.0, 1.0, -1.0, 2.0, 0.0)[season_index]
                swe = swe_base + 10.0 * enso + (
                    0.0 if season_index % 2 == 0 else 4.0
                )
                for station_name in stations:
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

        before_rows = []
        for station_name in ("Station A", "Station B", "Station C", "Station D"):
            for season in range(2000, 2005):
                before_rows.extend(
                    [
                        {"station_name": station_name, "year": season - 1, "month": 12},
                        {"station_name": station_name, "year": season, "month": 1},
                    ]
                )
        before_rows.extend(
            [
                {"station_name": "Station E", "year": 2004, "month": 12},
                {"station_name": "Station E", "year": 2005, "month": 1},
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            before_path = tmp_path / "ds1.csv"
            post_condensation_path = tmp_path / "ds2.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            pd.DataFrame(before_rows).to_csv(before_path, index=False)
            post_rows = pd.DataFrame(rows).drop_duplicates(
                ["station_name", "season"]
            )[["station_name", "season"]].to_dict("records")
            post_rows.append({"station_name": "Station E", "season": 2005})
            pd.DataFrame(post_rows).to_csv(post_condensation_path, index=False)
            result_path.write_text(json.dumps({"existing_result": True}))

            result = measure_support_and_durbin_watson(
                dataset_path,
                result_path,
                pre_condensation_dataset_path=before_path,
                post_condensation_dataset_path=post_condensation_path,
            )
            saved_result = json.loads(result_path.read_text())

        analysis = result["support_and_durbin_watson"]
        self.assertEqual(analysis["before_condensation"]["station_count"], 5)
        self.assertEqual(analysis["before_condensation"]["season_count"], 6)
        self.assertEqual(analysis["before_condensation"]["station_season_count"], 21)
        self.assertEqual(analysis["before_condensation"]["row_count"], 42)
        self.assertEqual(analysis["after_condensation"]["station_count"], 5)
        self.assertEqual(analysis["after_condensation"]["season_count"], 6)
        self.assertEqual(analysis["after_condensation"]["point_count"], 21)
        self.assertEqual(analysis["after_condensation"]["row_count"], 21)
        self.assertEqual(
            analysis["after_cell_support_filter"]["row_count"],
            20,
        )
        self.assertEqual(analysis["after_cell_support_filter"]["cell_count"], 2)
        self.assertEqual(
            analysis["after_cell_support_filter"]["cell_season_count"],
            10,
        )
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
            centered_season = cell_rows["season"] - cell_rows["season"].mean()
            exog = pd.DataFrame(
                {
                    "const": 1.0,
                    "ENSO_c": cell_rows["ENSO_c"].astype(float),
                    "centered_season_year": centered_season.astype(float),
                },
                index=cell_rows.index,
            )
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
