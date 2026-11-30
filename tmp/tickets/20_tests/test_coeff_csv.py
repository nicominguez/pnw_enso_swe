import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o4.coeff import write_coefficients


class CoeffCSVTests(unittest.TestCase):
    def test_writes_back_transformed_hac_estimates_and_intervals_by_cell(self):
        fixture = {
            "hac_parameters": {
                "by_cell": {
                    "010101_1": {
                        "back_transformed_enso_effect": {
                            "estimate_percent": 12.5,
                            "normal_confidence_interval_percent": [4.0, 22.0],
                        }
                    },
                    "171200_3": {
                        "back_transformed_enso_effect": {
                            "estimate_percent": -7.0,
                            "normal_confidence_interval_percent": [-15.0, 2.0],
                        }
                    },
                }
            }
        }

        with tempfile.TemporaryDirectory() as tmp:
            results_path = Path(tmp) / "res4.json"
            output_path = Path(tmp) / "coeff.csv"
            results_path.write_text(json.dumps(fixture))

            write_coefficients(results_path, output_path)

            with output_path.open(newline="") as output_file:
                reader = csv.DictReader(output_file)
                self.assertEqual(
                    reader.fieldnames,
                    [
                        "zone",
                        "elevation_tercile",
                        "estimation",
                        "CI lower bound",
                        "CI upper bound",
                    ],
                )
                self.assertEqual(
                    list(reader),
                    [
                        {
                            "zone": "010101",
                            "elevation_tercile": "1",
                            "estimation": "12.5",
                            "CI lower bound": "4.0",
                            "CI upper bound": "22.0",
                        },
                        {
                            "zone": "171200",
                            "elevation_tercile": "3",
                            "estimation": "-7.0",
                            "CI lower bound": "-15.0",
                            "CI upper bound": "2.0",
                        },
                    ],
                )


if __name__ == "__main__":
    unittest.main()
