import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o3 import ds3


class AssignCellsTests(unittest.TestCase):
    def test_assigns_station_seasons_using_global_tertiles_of_unique_stations(self):
        rows = [
            {
                "station_name": f"Station {index}",
                "season": 2000,
                "huc6": huc6,
                "elevation_m": elevation,
            }
            for index, (huc6, elevation) in enumerate(
                [
                    ("111111", 100),
                    ("111111", 200),
                    ("111111", 300),
                    ("222222", 400),
                    ("222222", 500),
                    ("222222", 600),
                    ("333333", 700),
                    ("333333", 800),
                    ("333333", 900),
                ],
                start=1,
            )
        ]
        rows.extend(
            {
                "station_name": "Station 1",
                "season": season,
                "huc6": "111111",
                "elevation_m": 100,
            }
            for season in range(2001, 2011)
        )
        frame = pd.DataFrame(rows)

        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "ds2.csv"
            output_path = Path(tmp) / "ds3.csv"
            frame.to_csv(input_path, index=False)

            ds3.assign_cells(input_path, output_path)

            result = pd.read_csv(output_path, dtype={"huc6": str, "cell_id": str})

        self.assertEqual(len(result), len(frame))
        self.assertEqual(
            result[["station_name", "season"]].to_dict("records"),
            frame[["station_name", "season"]].to_dict("records"),
        )
        self.assertEqual(
            result.groupby("station_name")["elevation_tertile"].first().to_dict(),
            {
                "Station 1": 1,
                "Station 2": 1,
                "Station 3": 1,
                "Station 4": 2,
                "Station 5": 2,
                "Station 6": 2,
                "Station 7": 3,
                "Station 8": 3,
                "Station 9": 3,
            },
        )
        expected_cell_ids = {
            "Station 1": "111111_1",
            "Station 2": "111111_1",
            "Station 3": "111111_1",
            "Station 4": "222222_2",
            "Station 5": "222222_2",
            "Station 6": "222222_2",
            "Station 7": "333333_3",
            "Station 8": "333333_3",
            "Station 9": "333333_3",
        }
        self.assertEqual(
            result["cell_id"].tolist(),
            [expected_cell_ids[station] for station in result["station_name"]],
        )


if __name__ == "__main__":
    unittest.main()
