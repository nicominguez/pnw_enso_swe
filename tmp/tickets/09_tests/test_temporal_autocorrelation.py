import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o2.calc import measure_temporal_autocorrelation


class TemporalAutocorrelationTests(unittest.TestCase):
    def test_reports_gap_aware_monthly_and_seasonal_autocorrelation(self):
        monthly_rows = []
        for station_name in ("A", "B"):
            for index in range(36):
                if index == 5:
                    continue
                month = index % 12 + 1
                year = 2000 + index // 12
                swe = (
                    index + 1
                    if station_name == "A"
                    else 100 + 10 * (index % 2)
                )
                monthly_rows.append(
                    {
                        "station_name": station_name,
                        "month": month,
                        "year": year,
                        "SWE_mm": swe,
                        "ENSO_c": float(index),
                    }
                )

        seasons = [2000, 2001, 2002, 2004, 2005, 2006]
        swe_by_station = {
            "A": [1.0, 4.0, 2.0, 5.0, 3.0, 9.0],
            "B": [10.0, 8.0, 7.0, 3.0, 2.0, 1.0],
        }
        seasonal_rows = [
            {
                "station_name": station_name,
                "season": season,
                "SWE_mm": swe,
                "ENSO_c": float(season - 2000),
            }
            for station_name, season_values in swe_by_station.items()
            for season, swe in zip(seasons, season_values)
        ]

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            monthly_path = tmp_path / "ds1.csv"
            seasonal_path = tmp_path / "ds2.csv"
            result_path = tmp_path / "res2.json"
            pd.DataFrame(monthly_rows).to_csv(monthly_path, index=False)
            pd.DataFrame(seasonal_rows).to_csv(seasonal_path, index=False)
            result_path.write_text(
                json.dumps(
                    {
                        "monthly_pearson_r": -0.097615,
                        "seasonal_pearson_r": -0.145457,
                        "selection_bias": {"retained": 1},
                    }
                )
            )

            result = measure_temporal_autocorrelation.measure_temporal_autocorrelation(
                monthly_dataset_path=monthly_path,
                seasonal_dataset_path=seasonal_path,
                result_path=result_path,
            )
            saved_result = json.loads(result_path.read_text())

        temporal = result["temporal_autocorrelation"]
        monthly = temporal["monthly"]
        monthly_swe_lag_1 = monthly["SWE_mm"]["lag_1_month"]
        self.assertEqual(monthly_swe_lag_1["station_count"], 2)
        self.assertEqual(monthly_swe_lag_1["total_valid_pair_count"], 66)
        self.assertEqual(monthly_swe_lag_1["median_station_r"], 0.0)
        self.assertEqual(
            monthly_swe_lag_1["station_r_range"],
            {"min_r": -1.0, "max_r": 1.0},
        )
        self.assertEqual(
            monthly_swe_lag_1["station_results"],
            [
                {"station_name": "A", "r": 1.0, "valid_pair_count": 33},
                {"station_name": "B", "r": -1.0, "valid_pair_count": 33},
            ],
        )

        monthly_swe_lag_12 = monthly["SWE_mm"]["lag_12_months"]
        self.assertEqual(monthly_swe_lag_12["total_valid_pair_count"], 46)
        self.assertTrue(
            all(item["r"] == 1.0 for item in monthly_swe_lag_12["station_results"])
        )
        monthly_anomaly_lag_12 = monthly["SWE_anomaly_mm"]["lag_12_months"]
        self.assertEqual(monthly_anomaly_lag_12["station_results"][0]["r"], 1.0)
        self.assertEqual(
            monthly_anomaly_lag_12["station_results"][0]["valid_pair_count"],
            23,
        )
        self.assertIsNone(monthly_anomaly_lag_12["station_results"][1]["r"])
        self.assertEqual(
            monthly["ENSO_c"]["lag_1_month"]["valid_pair_count"],
            33,
        )
        self.assertEqual(
            monthly["ENSO_c"]["lag_12_months"]["valid_pair_count"],
            23,
        )

        seasonal_swe_lag_1 = temporal["seasonal"]["SWE_peak_mm"]["lag_1_season"]
        self.assertEqual(seasonal_swe_lag_1["total_valid_pair_count"], 8)
        self.assertAlmostEqual(
            seasonal_swe_lag_1["station_results"][0]["r"],
            -0.282494,
        )
        seasonal_swe_lag_2 = temporal["seasonal"]["SWE_peak_mm"]["lag_2_seasons"]
        self.assertEqual(seasonal_swe_lag_2["total_valid_pair_count"], 6)
        self.assertEqual(
            temporal["seasonal"]["ENSO_mean_c"]["lag_1_season"][
                "valid_pair_count"
            ],
            4,
        )
        self.assertEqual(
            temporal["seasonal"]["ENSO_mean_c"]["lag_2_seasons"][
                "valid_pair_count"
            ],
            3,
        )
        self.assertEqual(result["selection_bias"], {"retained": 1})
        self.assertNotIn("monthly_pearson_r", result)
        self.assertNotIn("seasonal_pearson_r", result)
        self.assertEqual(saved_result, result)


if __name__ == "__main__":
    unittest.main()
