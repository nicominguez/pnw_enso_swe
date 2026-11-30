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


def _fixture_rows():
    rows = []
    residuals = (0.03, -0.01, 0.02, -0.025, 0.01, -0.015)
    enso_values = (-2.0, 0.0, 1.5, 2.0, -1.0, 0.5)
    for season_index, season in enumerate(range(2000, 2024)):
        enso = enso_values[season_index % len(enso_values)]
        response = (
            4.0
            + 0.12 * enso
            + 0.003 * (season_index - 11.5)
            + residuals[season_index % len(residuals)]
        )
        rows.append(
            {
                "station_name": f"Station {season}",
                "season": season,
                "cell_id": "111111_1",
                "ENSO_c": enso,
                "log1pSWE_mm": response,
            }
        )
    return rows


class BackTransformConfidenceIntervalsTests(unittest.TestCase):
    def test_reports_back_transformed_enso_estimate_and_hac_interval(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(_fixture_rows()).to_csv(dataset_path, index=False)
            result = measure_hac_parameters(dataset_path, result_path)
            saved = json.loads(result_path.read_text())

        analysis = result["hac_parameters"]
        cell = analysis["by_cell"]["111111_1"]
        transformed_estimate = cell["coefficients"]["ENSO_c"]
        transformed_interval = cell["normal_confidence_intervals"]["ENSO_c"]
        effect = cell["back_transformed_enso_effect"]

        self.assertEqual(
            effect["estimand"],
            "percent_change_in_one_plus_cell_mean_SWE_mm",
        )
        self.assertEqual(effect["method"], "100 * expm1(beta_ENSO)")
        self.assertAlmostEqual(
            effect["estimate_percent"],
            round(100 * math.expm1(transformed_estimate), 6),
        )
        self.assertEqual(
            effect["normal_confidence_interval_percent"],
            [
                round(100 * math.expm1(endpoint), 6)
                for endpoint in transformed_interval
            ],
        )
        self.assertEqual(saved["hac_parameters"], analysis)
        self.assertIn(
            "Duan's nonparametric smearing estimator",
            analysis["retransformation_note"],
        )

    def test_reports_duan_smearing_adjusted_mean_separately_from_naive_inverse(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(_fixture_rows()).to_csv(dataset_path, index=False)
            result = measure_hac_parameters(dataset_path, result_path)

        retransformation = result["hac_parameters"]["by_cell"]["111111_1"][
            "retransformation"
        ]
        self.assertEqual(
            retransformation["method"],
            "Duan nonparametric smearing",
        )
        self.assertAlmostEqual(
            retransformation["naive_inverse_prediction_mm"],
            53.768172,
        )
        self.assertAlmostEqual(
            retransformation["smearing_adjusted_mean_prediction_mm"],
            53.774833,
        )
        self.assertGreater(
            retransformation["smearing_adjusted_mean_prediction_mm"],
            retransformation["naive_inverse_prediction_mm"],
        )


if __name__ == "__main__":
    unittest.main()
