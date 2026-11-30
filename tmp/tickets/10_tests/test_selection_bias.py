import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o2.calc import measure_selection_bias
from src.o2.calc import measure_temporal_autocorrelation


def _station_season(station, season, swe, enso, months):
    rows = []
    for year, month in [
        (season - 1, 11),
        (season - 1, 12),
        (season, 1),
        (season, 2),
        (season, 3),
        (season, 4),
    ]:
        rows.append(
            {
                "station_name": station,
                "month": month,
                "year": year,
                "SWE_mm": swe if month in months else None,
                "ENSO_c": enso,
            }
        )
    return rows


class SelectionBiasTests(unittest.TestCase):
    def test_reports_unavailable_strata_when_no_seasons_are_retained(self):
        rows = _station_season("Excluded only", 2000, 99.0, 0.0, [1])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            monthly_path = tmp_path / "ds1.csv"
            result_path = tmp_path / "res2.json"
            pd.DataFrame(rows).to_csv(monthly_path, index=False)
            result = measure_selection_bias.measure_selection_bias(
                monthly_dataset_path=monthly_path,
                result_path=result_path,
            )

        jan = next(
            stratum
            for stratum in result["selection_bias"]["monthly_swe"]["strata"]
            if stratum["station_name"] == "Excluded only"
            and stratum["month"] == 1
        )
        self.assertEqual(result["selection_bias"]["after_filter"]["row_count"], 0)
        self.assertEqual(jan["status"], "unavailable")
        self.assertEqual(jan["retained_reference_count"], 0)
        self.assertEqual(jan["excluded_observation_count"], 1)

    def test_marks_station_month_strata_unavailable_below_reference_minimum(self):
        rows = _station_season("Sparse", 2000, 50.0, 0.0, [12, 1, 2, 3, 4])
        rows.extend(_station_season("Sparse", 2001, 999.0, 0.0, [1]))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            monthly_path = tmp_path / "ds1.csv"
            result_path = tmp_path / "res2.json"
            pd.DataFrame(rows).to_csv(monthly_path, index=False)
            result = measure_selection_bias.measure_selection_bias(
                monthly_dataset_path=monthly_path,
                result_path=result_path,
            )

        jan = next(
            stratum
            for stratum in result["selection_bias"]["monthly_swe"]["strata"]
            if stratum["station_name"] == "Sparse" and stratum["month"] == 1
        )
        self.assertEqual(jan["status"], "unavailable")
        self.assertEqual(jan["retained_reference_count"], 1)
        self.assertEqual(jan["excluded_observation_count"], 1)
        self.assertEqual(
            jan["reference_thresholds_mm"],
            {"p10": None, "p90": None},
        )
        self.assertIsNone(jan["excluded"]["below_p10_fraction"])
        self.assertIsNone(jan["retained"]["above_p90_fraction"])

    def test_reports_monthly_swe_tails_against_retained_station_month_reference(
        self,
    ):
        rows = []
        rows.extend(
            row
            for season in range(2000, 2020)
            for row in _station_season(
                "Reference",
                season,
                (season - 2000) * 10.0,
                0.0,
                [12, 1, 2, 3, 4],
            )
        )
        rows.extend(_station_season("Reference", 2020, -10.0, 0.0, [1]))
        rows.extend(_station_season("Reference", 2021, 200.0, 0.0, [1]))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            monthly_path = tmp_path / "ds1.csv"
            result_path = tmp_path / "res2.json"
            pd.DataFrame(rows).to_csv(monthly_path, index=False)

            result = measure_selection_bias.measure_selection_bias(
                monthly_dataset_path=monthly_path,
                result_path=result_path,
            )

        jan = next(
            stratum
            for stratum in result["selection_bias"]["monthly_swe"]["strata"]
            if stratum["station_name"] == "Reference" and stratum["month"] == 1
        )
        interpretation = result["selection_bias"]["monthly_swe"]["interpretation"]
        self.assertIn("no significance test", interpretation)
        self.assertIn("do not establish randomness", interpretation)
        self.assertIn("unobserved SWE", interpretation)
        self.assertEqual(jan["status"], "available")
        self.assertEqual(jan["retained_reference_count"], 20)
        self.assertEqual(jan["excluded_observation_count"], 2)
        self.assertEqual(jan["retained_observation_count"], 20)
        self.assertEqual(
            jan["reference_thresholds_mm"],
            {"p10": 19.0, "p90": 171.0},
        )
        self.assertEqual(
            jan["excluded"],
            {
                "below_p10_count": 1,
                "below_p10_fraction": 0.5,
                "above_p90_count": 1,
                "above_p90_fraction": 0.5,
            },
        )
        self.assertEqual(
            jan["retained"],
            {
                "below_p10_count": 2,
                "below_p10_fraction": 0.1,
                "above_p90_count": 2,
                "above_p90_fraction": 0.1,
            },
        )

    def test_reports_zero_support_when_dataset_has_no_winter_observations(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            monthly_path = tmp_path / "ds1.csv"
            result_path = tmp_path / "res2.json"
            pd.DataFrame(
                [
                    {
                        "station_name": "Test",
                        "month": 7,
                        "year": 2000,
                        "SWE_mm": 1.0,
                        "ENSO_c": 0.0,
                    }
                ]
            ).to_csv(monthly_path, index=False)

            result = measure_selection_bias.measure_selection_bias(
                monthly_dataset_path=monthly_path,
                result_path=result_path,
            )

            self.assertEqual(result["selection_bias"]["before_filter"]["row_count"], 0)
            self.assertIsNone(result["selection_bias"]["before_filter"]["pearson_r"])
            self.assertEqual(
                result["selection_bias"]["support"]["excluded"]["season_count"],
                0,
            )

    def test_compares_filtered_station_seasons_and_preserves_existing_results(self):
        rows = []
        rows.extend(_station_season("Low", 2000, 100.0, -1.0, [12, 1, 2, 3, 4]))
        rows.extend(_station_season("Middle", 2001, 200.0, 1.0, [12, 1, 2, 3, 4]))
        rows.extend(_station_season("Snowy", 2002, 400.0, 0.0, [12, 1, 2, 3]))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            monthly_path = tmp_path / "ds1.csv"
            result_path = tmp_path / "res2.json"
            pd.DataFrame(rows).to_csv(monthly_path, index=False)
            result_path.write_text(json.dumps({"monthly_pearson_r": -0.097615}))

            result = measure_selection_bias.measure_selection_bias(
                monthly_dataset_path=monthly_path,
                result_path=result_path,
            )

            comparison = result["selection_bias"]
            self.assertEqual(comparison["before_filter"]["row_count"], 3)
            self.assertEqual(comparison["before_filter"]["station_count"], 3)
            self.assertEqual(comparison["after_filter"]["row_count"], 2)
            self.assertEqual(comparison["after_filter"]["station_count"], 2)
            self.assertAlmostEqual(
                comparison["before_filter"]["pearson_r"],
                0.327327,
                places=6,
            )
            self.assertEqual(comparison["after_filter"]["pearson_r"], 1.0)
            self.assertEqual(comparison["support"]["excluded"]["season_count"], 1)
            self.assertEqual(comparison["support"]["excluded"]["mean_SWE_mm"], 400.0)
            self.assertEqual(comparison["support"]["retained"]["mean_SWE_mm"], 150.0)
            self.assertNotIn("monthly_pearson_r", result)
            self.assertEqual(json.loads(result_path.read_text()), result)

            seasonal_path = tmp_path / "ds2.csv"
            pd.DataFrame(
                {
                    "station_name": ["Test Peak"] * 3,
                    "season": [2000, 2001, 2002],
                    "SWE_mm": [1.0, 2.0, 3.0],
                    "ENSO_c": [-1.0, 0.0, 1.0],
                }
            ).to_csv(seasonal_path, index=False)
            temporal_result = (
                measure_temporal_autocorrelation.measure_temporal_autocorrelation(
                    monthly_dataset_path=monthly_path,
                    seasonal_dataset_path=seasonal_path,
                    result_path=result_path,
                )
            )
            self.assertEqual(temporal_result["selection_bias"], comparison)
            self.assertIn("temporal_autocorrelation", temporal_result)
            self.assertEqual(
                json.loads(result_path.read_text())["selection_bias"],
                comparison,
            )
            self.assertNotIn("monthly_pearson_r", temporal_result)


if __name__ == "__main__":
    unittest.main()
