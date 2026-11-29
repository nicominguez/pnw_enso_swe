import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o1 import ds1


class FetchSnapshotTests(unittest.TestCase):
    def test_fetch_snapshot_writes_unit_explicit_station_month_data_and_overwrites(self):
        stations = [
            {
                "stationTriplet": "TEST:WA:SNTL",
                "name": "Test Peak",
                "elevation": 3281,
                "latitude": 47.25,
                "longitude": -121.25,
                "huc": "170300",
            }
        ]
        observations = [
            {
                "stationTriplet": "TEST:WA:SNTL",
                "stationName": "Test Peak",
                "elements": [
                    {
                        "elementCode": "WTEQ",
                        "values": [{"date": "2024-12-01", "value": 12.0}],
                    },
                    {
                        "elementCode": "PRCP",
                        "values": [{"date": "2024-12-01", "value": 2.0}],
                    },
                    {
                        "elementCode": "TAVG",
                        "values": [{"date": "2024-12-01", "value": 68.0}],
                    },
                ],
            }
        ]
        nino = b"Date,Anomaly\n2024-12-01,1.25\n"

        def response(url, params=None):
            if url.endswith("/stations"):
                return json.dumps(stations).encode()
            if url.endswith("/data"):
                return json.dumps(observations).encode()
            if url.endswith("nino34.long.anom.csv"):
                return nino
            raise AssertionError(f"Unexpected URL: {url}")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            config_path = tmp_path / "config.json"
            snapshots_dir = tmp_path / "snapshots"
            dataset_path = tmp_path / "data" / "ds1.csv"
            config_path.write_text(
                json.dumps(
                    {
                        "study_area": {"huc2": "17"},
                        "elevation_m": {"min": 500, "max": 4500},
                        "elements": ["WTEQ", "TAVG", "PRCP"],
                        "date_range": {
                            "start": "2024-12-01",
                            "end": "2024-12-31",
                        },
                    }
                )
            )
            dataset_path.parent.mkdir()
            dataset_path.write_text("obsolete,stale,row\n")

            with patch.object(ds1, "_get_response", side_effect=response):
                ds1.fetch_snapshot(
                    config_path=config_path,
                    snapshots_dir=snapshots_dir,
                    dataset_path=dataset_path,
                )

            self.assertFalse(snapshots_dir.exists())
            result = pd.read_csv(dataset_path)
            self.assertEqual(list(result.columns), [
                "station_name",
                "month",
                "year",
                "SWE_mm",
                "TAVG_c",
                "PRCP_mm",
                "latitude",
                "longitude",
                "elevation_m",
                "huc6",
                "ENSO_c",
            ])
            self.assertEqual(len(result), 1)
            self.assertEqual(result.loc[0, "station_name"], "Test Peak")
            self.assertEqual(result.loc[0, "month"], 12)
            self.assertEqual(result.loc[0, "year"], 2024)
            self.assertAlmostEqual(result.loc[0, "SWE_mm"], 304.8)
            self.assertAlmostEqual(result.loc[0, "TAVG_c"], 20.0)
            self.assertAlmostEqual(result.loc[0, "PRCP_mm"], 50.8)
            self.assertAlmostEqual(result.loc[0, "elevation_m"], 1000.0488)
            self.assertAlmostEqual(result.loc[0, "ENSO_c"], 1.25)


if __name__ == "__main__":
    unittest.main()
