import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o3 import ds3


class FilterCellsBySeasonSupportTests(unittest.TestCase):
    def test_retains_cells_with_20_distinct_seasons_and_all_member_rows(self):
        rows = []
        for cell_id, season_count in (
            ("eligible", 20),
            ("ineligible", 19),
        ):
            for season in range(2000, 2000 + season_count):
                for station_number in (1, 2):
                    rows.append(
                        {
                            "station_name": f"Station {station_number}",
                            "season": season,
                            "huc6": cell_id[:6],
                            "elevation_m": 100.0,
                            "SWE_mm": float(season - 1999),
                            "n_SWE_mm": 5,
                            "ENSO_c": 0.1,
                            "n_ENSO_c": 5,
                            "TAVG_c": 2.0,
                            "n_TAVG_c": 5,
                            "PRCP_mm": 10.0,
                            "n_PRCP_mm": 5,
                            "cell_SWE_c": float(season - 1999),
                            "cell_n_station-seasons": 2,
                            "cell_id": cell_id,
                        }
                    )

        frame = pd.DataFrame(rows)

        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "cell_seasons.csv"
            output_path = Path(tmp) / "ds3.csv"
            frame.to_csv(input_path, index=False)

            ds3.filter_cells_by_season_support(input_path, output_path)

            result = pd.read_csv(
                output_path,
                dtype={"huc6": str, "cell_id": str},
            )

        expected = frame[frame["cell_id"] == "eligible"].reset_index(drop=True)
        pd.testing.assert_frame_equal(result, expected)


class MainTests(unittest.TestCase):
    def test_writes_final_ds3_from_ds2_input(self):
        rows = [
            {
                "station_name": "Low",
                "season": season,
                "huc6": "111111",
                "elevation_m": 100.0,
                "SWE_mm": 100.0,
                "n_SWE_mm": 5,
                "ENSO_c": 0.1,
                "n_ENSO_c": 5,
                "TAVG_c": 2.0,
                "n_TAVG_c": 5,
                "PRCP_mm": 10.0,
                "n_PRCP_mm": 5,
            }
            for season in range(2000, 2020)
        ]
        rows.extend(
            {
                "station_name": station_name,
                "season": 2000,
                "huc6": "111111",
                "elevation_m": elevation_m,
                "SWE_mm": 100.0,
                "n_SWE_mm": 5,
                "ENSO_c": 0.1,
                "n_ENSO_c": 5,
                "TAVG_c": 2.0,
                "n_TAVG_c": 5,
                "PRCP_mm": 10.0,
                "n_PRCP_mm": 5,
            }
            for station_name, elevation_m in (("Mid", 200.0), ("High", 300.0))
        )
        frame = pd.DataFrame(rows)

        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "ds2.csv"
            output_path = Path(tmp) / "ds3.csv"
            result_path = Path(tmp) / "res3.json"
            frame.to_csv(input_path, index=False)

            ds3.main(
                dataset_path=input_path,
                output_path=output_path,
                result_path=result_path,
            )

            result = pd.read_csv(
                output_path,
                dtype={"huc6": str, "cell_id": str},
            )

        self.assertEqual(len(result), 20)
        self.assertEqual(set(result["station_name"]), {"Low"})
        self.assertEqual(set(result["season"]), set(range(2000, 2020)))
        self.assertEqual(set(result["cell_id"]), {"111111_1"})
        self.assertTrue((result["cell_n_station-seasons"] == 1).all())
        self.assertTrue(
            {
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
                "cell_SWE_c",
                "cell_n_station-seasons",
            }.issubset(result.columns)
        )


if __name__ == "__main__":
    unittest.main()
