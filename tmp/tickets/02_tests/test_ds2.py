import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o2 import ds2


class CondenseStationSeasonsTests(unittest.TestCase):
    def test_main_writes_ds2_next_to_ds1(self):
        frame = pd.DataFrame(
            [
                {
                    "station_name": "Test Peak",
                    "month": month,
                    "year": year,
                    "SWE_mm": swe,
                    "TAVG_c": -2.0,
                    "PRCP_mm": 20.0,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": enso,
                }
                for month, year, swe, enso in [
                    (11, 2024, None, -0.8),
                    (12, 2024, 100.0, -0.6),
                    (1, 2025, 150.0, -0.4),
                    (2, 2025, 140.0, -0.2),
                    (3, 2025, 130.0, 0.0),
                    (4, 2025, 120.0, 0.2),
                ]
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            data_dir.mkdir()
            frame.to_csv(data_dir / "ds1.csv", index=False)

            with patch.object(ds2, "ROOT", root):
                ds2.main()

            result = pd.read_csv(data_dir / "ds2.csv")

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["station_name"], "Test Peak")

    def test_winter_label_lag_peak_mean_and_counts_are_written(self):
        frame = pd.DataFrame(
            [
                {
                    "station_name": "Test Peak",
                    "month": 11,
                    "year": 2024,
                    "SWE_mm": None,
                    "TAVG_c": None,
                    "PRCP_mm": None,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": -0.8,
                },
                {
                    "station_name": "Test Peak",
                    "month": 12,
                    "year": 2024,
                    "SWE_mm": 100.0,
                    "TAVG_c": -5.0,
                    "PRCP_mm": 20.0,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": -0.6,
                },
                {
                    "station_name": "Test Peak",
                    "month": 1,
                    "year": 2025,
                    "SWE_mm": 150.0,
                    "TAVG_c": -4.0,
                    "PRCP_mm": 30.0,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": -0.4,
                },
                {
                    "station_name": "Test Peak",
                    "month": 2,
                    "year": 2025,
                    "SWE_mm": 140.0,
                    "TAVG_c": -3.0,
                    "PRCP_mm": 40.0,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": -0.2,
                },
                {
                    "station_name": "Test Peak",
                    "month": 3,
                    "year": 2025,
                    "SWE_mm": 130.0,
                    "TAVG_c": -2.0,
                    "PRCP_mm": 50.0,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": 0.0,
                },
                {
                    "station_name": "Test Peak",
                    "month": 4,
                    "year": 2025,
                    "SWE_mm": 120.0,
                    "TAVG_c": -1.0,
                    "PRCP_mm": 60.0,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": 0.2,
                },
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "ds1.csv"
            output_path = Path(tmp) / "ds2.csv"
            frame.to_csv(input_path, index=False)

            ds2.condense_station_seasons(input_path, output_path)

            result = pd.read_csv(output_path)

        self.assertEqual(list(result.columns), [
            "station_name",
            "season",
            "huc6",
            "elevation_m",
            "SWE_mm",
            "n_SWE_mm",
            "ENSO_c",
            "n_ENSO_c",
            "TAVG_c",
            "n_TAVG_c",
            "PRCP_mm",
            "n_PRCP_mm",
        ])
        self.assertEqual(len(result), 1)
        row = result.iloc[0]
        self.assertEqual(row["station_name"], "Test Peak")
        self.assertEqual(row["season"], 2025)
        self.assertAlmostEqual(row["SWE_mm"], 150.0)
        self.assertEqual(row["n_SWE_mm"], 5)
        self.assertAlmostEqual(row["ENSO_c"], -0.40)
        self.assertEqual(row["n_ENSO_c"], 5)
        self.assertAlmostEqual(row["TAVG_c"], -3.0)
        self.assertEqual(row["n_TAVG_c"], 5)
        self.assertAlmostEqual(row["PRCP_mm"], 40.0)
        self.assertEqual(row["n_PRCP_mm"], 5)


if __name__ == "__main__":
    unittest.main()
