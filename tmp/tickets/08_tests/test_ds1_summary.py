import sys
import tempfile
import unittest
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o1.calc import summarize_ds1


class SummarizeDs1Tests(unittest.TestCase):
    def test_summarizes_distinct_dimensions_and_writes_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds1.csv"
            result_path = tmp_path / "res1.json"
            pd.DataFrame(
                {
                    "station_name": ["North", "South", "North", None, "West"],
                    "month": [3, 3, 4, 4, 5],
                    "year": [1981, 1981, 1982, None, 1982],
                    "elevation_m": [1000.0, 1200.0, 1100.0, "invalid", None],
                    "huc6": [170300, 170400, 170300, None, None],
                }
            ).to_csv(dataset_path, index=False)

            result = summarize_ds1.summarize_ds1(
                dataset_path=dataset_path,
                result_path=result_path,
            )

            expected = {
                "row_count": 5,
                "station_count": 3,
                "season_count": 2,
                "zone_count": 2,
                "elevation_range_m": {
                    "min": 1000.0,
                    "max": 1200.0,
                },
            }
            self.assertEqual(result, expected)
            self.assertEqual(json.loads(result_path.read_text()), expected)


if __name__ == "__main__":
    unittest.main()
