import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o3 import ds3


class MainTests(unittest.TestCase):
    def test_writes_log1p_swe_without_changing_station_season_rows(self):
        rows = [
            {
                "station_name": "Station",
                "season": 2000 + index,
                "huc6": "111111",
                "elevation_m": 100.0,
                "SWE_mm": swe,
                "n_SWE_mm": 5,
                "ENSO_c": 0.1,
                "n_ENSO_c": 5,
                "TAVG_c": 2.0,
                "n_TAVG_c": 5,
                "PRCP_mm": 10.0,
                "n_PRCP_mm": 5,
            }
            for index, swe in enumerate([99.0, 0.0, None, *([9.0] * 17)])
        ]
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

            result = pd.read_csv(output_path)

        self.assertEqual(len(result), len(frame))
        self.assertEqual(
            result[["station_name", "season"]].to_dict("records"),
            frame[["station_name", "season"]].to_dict("records"),
        )
        self.assertTrue(
            {
                *frame.columns,
                "elevation_tertile",
                "cell_id",
                "cell_SWE_c",
                "cell_n_station-seasons",
                "log1pSWE_mm",
            }.issubset(result.columns)
        )
        self.assertEqual(result.loc[0, "cell_SWE_c"], 99.0)
        self.assertAlmostEqual(result.loc[0, "log1pSWE_mm"], 4.605170185988092)
        self.assertEqual(result.loc[1, "cell_SWE_c"], 0.0)
        self.assertEqual(result.loc[1, "log1pSWE_mm"], 0.0)
        self.assertTrue(pd.isna(result.loc[2, "cell_SWE_c"]))
        self.assertTrue(pd.isna(result.loc[2, "log1pSWE_mm"]))


if __name__ == "__main__":
    unittest.main()
