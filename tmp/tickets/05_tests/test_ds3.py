import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o3 import ds3


class CalculateCellSeasonMeansTests(unittest.TestCase):
    def test_calculates_equal_weighted_means_and_repeats_cell_season_values(self):
        frame = pd.DataFrame(
            [
                {
                    "station_name": "Station 1",
                    "season": 2000,
                    "cell_id": "111111_1",
                    "SWE_mm": 100.0,
                },
                {
                    "station_name": "Station 1",
                    "season": 2000,
                    "cell_id": "111111_1",
                    "SWE_mm": 100.0,
                },
                {
                    "station_name": "Station 2",
                    "season": 2000,
                    "cell_id": "111111_1",
                    "SWE_mm": 300.0,
                },
                {
                    "station_name": "Station 3",
                    "season": 2000,
                    "cell_id": "111111_1",
                    "SWE_mm": None,
                },
                {
                    "station_name": "Station 4",
                    "season": 2001,
                    "cell_id": "111111_1",
                    "SWE_mm": 50.0,
                },
                {
                    "station_name": "Station 5",
                    "season": 2001,
                    "cell_id": "111111_1",
                    "SWE_mm": 150.0,
                },
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "ds2.csv"
            output_path = Path(tmp) / "ds3.csv"
            frame.to_csv(input_path, index=False)

            ds3.calculate_cell_season_means(input_path, output_path)

            result = pd.read_csv(output_path)

        self.assertEqual(len(result), len(frame))
        season_2000 = result[result["season"] == 2000]
        self.assertTrue(
            (season_2000["cell_SWE_c"] == 200.0).all()
        )
        self.assertTrue(
            (season_2000["cell_n_station-seasons"] == 2).all()
        )
        season_2001 = result[result["season"] == 2001]
        self.assertTrue(
            (season_2001["cell_SWE_c"] == 100.0).all()
        )
        self.assertTrue(
            (season_2001["cell_n_station-seasons"] == 2).all()
        )


if __name__ == "__main__":
    unittest.main()
