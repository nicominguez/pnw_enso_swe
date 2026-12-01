import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.calc.measure_station_set_sensitivity import (
    measure_station_set_sensitivity,
)


class StationSetSensitivityTests(unittest.TestCase):
    def test_retains_stations_present_in_at_least_ninety_percent_of_seasons(self):
        rows = []
        for season in range(1982, 2027):
            enso = np.sin((season - 1982) / 3)
            for station, offset in (("A", 0), ("B", 25)):
                rows.append(
                    {
                        "station_name": station,
                        "season": season,
                        "cell_id": "170101_1",
                        "SWE_mm": 300 + 2 * (season - 1982) + offset,
                        "ENSO_c": enso,
                    }
                )
            if season < 2022:
                rows.append(
                    {
                        "station_name": "C",
                        "season": season,
                        "cell_id": "170101_1",
                        "SWE_mm": 450 + 2 * (season - 1982),
                        "ENSO_c": enso,
                    }
                )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dataset_path = tmp_path / "ds3.csv"
            result_path = tmp_path / "res4.json"
            pd.DataFrame(rows).to_csv(dataset_path, index=False)
            result_path.write_text(json.dumps({"existing_result": True}))

            result = measure_station_set_sensitivity(dataset_path, result_path)

        analysis = result["station_set_sensitivity"]
        cell = analysis["by_cell"]["170101_1"]
        self.assertEqual(cell["minimum_seasons_present"], 41)
        self.assertEqual(cell["station_count"], 3)
        self.assertEqual(cell["retained_station_count"], 2)
        self.assertEqual(cell["full_station_season_count"], 130)
        self.assertEqual(cell["retained_station_season_count"], 90)
        self.assertEqual(analysis["station_season_rows_lost"], 40)
        self.assertTrue(result["existing_result"])


if __name__ == "__main__":
    unittest.main()
