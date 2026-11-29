import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o2 import ds2


class FilterIncompleteStationSeasonsTests(unittest.TestCase):
    def test_filters_seasons_below_swe_or_enso_thresholds(self):
        frame = pd.DataFrame(
            [
                {
                    "station_name": "Complete",
                    "month": 11,
                    "year": 2024,
                    "SWE_mm": None,
                    "TAVG_c": None,
                    "PRCP_mm": None,
                    "elevation_m": 1000.0,
                    "huc6": "170300",
                    "ENSO_c": -0.8,
                },
            ]
            + [
                {
                    "station_name": "Complete",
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
                    (12, 2024, 100.0, -0.6),
                    (1, 2025, 150.0, -0.4),
                    (2, 2025, 140.0, -0.2),
                    (3, 2025, 130.0, 0.0),
                    (4, 2025, 120.0, 0.2),
                ]
            ]
            + [
                {
                    "station_name": "Low SWE",
                    "month": month,
                    "year": year,
                    "SWE_mm": swe,
                    "TAVG_c": -3.0,
                    "PRCP_mm": 30.0,
                    "elevation_m": 1100.0,
                    "huc6": "170301",
                    "ENSO_c": enso,
                }
                for month, year, swe, enso in [
                    (12, 2024, 90.0, -0.6),
                    (1, 2025, 100.0, -0.4),
                    (2, 2025, None, -0.2),
                    (3, 2025, 80.0, 0.0),
                    (4, 2025, 70.0, 0.2),
                ]
            ]
            + [
                {
                    "station_name": "Low ENSO",
                    "month": month,
                    "year": year,
                    "SWE_mm": 125.0,
                    "TAVG_c": -4.0,
                    "PRCP_mm": 40.0,
                    "elevation_m": 1200.0,
                    "huc6": "170302",
                    "ENSO_c": enso,
                }
                for month, year, enso in [
                    (12, 2023, None),
                    (1, 2024, -1.0),
                    (2, 2024, -0.9),
                    (3, 2024, -0.8),
                    (4, 2024, -0.7),
                ]
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "ds1.csv"
            output_path = Path(tmp) / "ds2.csv"
            frame.to_csv(input_path, index=False)

            ds2.condense_station_seasons(input_path, output_path)

            result = pd.read_csv(output_path)

        self.assertEqual(len(result), 1)
        row = result.iloc[0]
        self.assertEqual(row["station_name"], "Complete")
        self.assertEqual(row["season"], 2025)
        self.assertEqual(row["huc6"], 170300)
        self.assertEqual(row["elevation_m"], 1000.0)
        self.assertEqual(row["n_SWE_mm"], 5)
        self.assertEqual(row["n_ENSO_c"], 5)


if __name__ == "__main__":
    unittest.main()
