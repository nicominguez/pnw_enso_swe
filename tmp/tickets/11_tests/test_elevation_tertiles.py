import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o3 import ds3


class ElevationTertileTests(unittest.TestCase):
    def test_main_records_unique_station_cut_points_used_across_huc6_groups(self):
        rows = []
        expected_tertiles = {}
        for huc6 in ("111111", "222222"):
            for elevation_m in (100, 200, 300, 400, 500, 600):
                station_name = f"{huc6}-{elevation_m}"
                expected_tertiles[station_name] = (
                    1 if elevation_m <= 200 else
                    2 if elevation_m <= 400 else
                    3
                )
                seasons = (
                    range(2000, 2100)
                    if (huc6, elevation_m) == ("111111", 100)
                    else range(2000, 2020)
                )
                rows.extend(
                    {
                        "station_name": station_name,
                        "season": season,
                        "huc6": huc6,
                        "elevation_m": elevation_m,
                        "SWE_mm": 100.0,
                    }
                    for season in seasons
                )
        frame = pd.DataFrame(rows)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds2.csv"
            output_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res3.json"
            frame.to_csv(dataset_path, index=False)

            ds3.main(dataset_path, output_path, result_path)

            result = pd.read_csv(output_path, dtype={"huc6": str, "cell_id": str})
            saved_results = json.loads(result_path.read_text())

        self.assertEqual(
            saved_results["elevation_tertiles"]["eligible_station_count"],
            12,
        )
        cut_points = saved_results["elevation_tertiles"]["cut_points_m"]
        self.assertAlmostEqual(cut_points["lower"], 266.6666666667)
        self.assertAlmostEqual(cut_points["upper"], 433.3333333333)
        self.assertEqual(
            result.groupby("station_name")["elevation_tertile"].first().to_dict(),
            expected_tertiles,
        )


if __name__ == "__main__":
    unittest.main()
