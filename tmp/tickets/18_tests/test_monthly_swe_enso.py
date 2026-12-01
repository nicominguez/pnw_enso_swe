import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib
import pandas as pd


matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o2.graphs.monthly_swe_enso import plot_monthly_swe_enso


class MonthlySweEnsoPlotTests(unittest.TestCase):
    def test_saves_shaded_seasons_with_lagged_monthly_enso(self):
        swe_by_month = {
            "2023-11": 5.0,
            "2023-12": 10.0,
            "2024-01": 20.0,
            "2024-03": 40.0,
            "2024-04": 50.0,
            "2024-12": 15.0,
            "2025-01": 25.0,
            "2025-02": 35.0,
            "2025-03": 45.0,
            "2025-04": 60.0,
            "2025-12": 3.0,
            "2026-01": 4.0,
            "2026-02": 5.0,
            "2026-03": 6.0,
            "2026-04": 70.0,
        }
        enso_by_month = {
            "2023-11": -0.5,
            "2023-12": 0.2,
            "2024-01": 0.8,
            "2024-03": 0.3,
        }
        rows = []
        for date in pd.date_range("2023-10-01", "2026-04-01", freq="MS"):
            month_key = date.strftime("%Y-%m")
            if month_key == "2024-02":
                continue
            row = {
                "month": date.month,
                "year": date.year,
                "SWE_mm": swe_by_month.get(month_key, 1.0),
                "ENSO_c": enso_by_month.get(month_key, 0.25),
            }
            rows.append({"station_name": "Stampede Pass", **row})
            rows.append(
                {
                    "station_name": "Other Station",
                    **{**row, "SWE_mm": 500.0},
                }
            )
        frame = pd.DataFrame(rows)

        with tempfile.TemporaryDirectory() as tmp:
            dataset_path = Path(tmp) / "ds1.csv"
            output_path = Path(tmp) / "swe_enso_monthly_stampede-pass.png"
            frame.to_csv(dataset_path, index=False)

            figure = plot_monthly_swe_enso(dataset_path, output_path)
            try:
                self.assertTrue(output_path.is_file())
                swe_axis, enso_axis = figure.axes
                self.assertEqual(swe_axis.get_ylabel(), "SWE (mm)")
                self.assertEqual(
                    enso_axis.get_ylabel(),
                    "Niño 3.4 (°C; previous month)",
                )
                self.assertEqual(enso_axis.get_xlabel(), "Month")

                swe_line = swe_axis.lines[0]
                enso_line = enso_axis.lines[0]
                self.assertEqual(swe_line.get_color(), "0.55")
                self.assertEqual(enso_line.get_color(), "0.55")
                self.assertEqual(
                    pd.to_datetime(swe_line.get_xdata()).tolist(),
                    pd.date_range("2023-11-01", "2026-04-01", freq="MS").tolist(),
                )
                swe_values = pd.Series(swe_line.get_ydata())
                self.assertEqual(swe_values.iloc[:3].tolist(), [5.0, 10.0, 20.0])
                self.assertTrue(pd.isna(swe_values.iloc[3]))
                self.assertEqual(swe_values.iloc[4], 40.0)
                self.assertEqual(swe_values.iloc[5], 50.0)
                enso_values = pd.Series(enso_line.get_ydata())
                self.assertEqual(
                    enso_values.iloc[:3].tolist(),
                    [0.25, -0.5, 0.2],
                )
                self.assertEqual(enso_values.iloc[3], 0.8)
                self.assertTrue(pd.isna(enso_values.iloc[4]))
                self.assertEqual(enso_values.iloc[5], 0.3)

                self.assertEqual(len(swe_axis.patches), 3)
                self.assertEqual(len(enso_axis.patches), 3)
                self.assertEqual(
                    [
                        line.get_color()
                        for line in swe_axis.lines
                        if line.get_color().startswith("tab:")
                    ],
                    ["tab:blue", "tab:orange", "tab:green"],
                )
                self.assertTrue(
                    {
                        "Season 2024",
                        "Season 2025",
                        "Season 2026",
                        "peak 50",
                        "peak 60",
                        "peak 70",
                    }.issubset({text.get_text() for text in swe_axis.texts})
                )
                self.assertTrue(
                    {"mean 0.20", "mean 0.25"}.issubset(
                        {text.get_text() for text in enso_axis.texts}
                    )
                )
            finally:
                plt.close(figure)


if __name__ == "__main__":
    unittest.main()
