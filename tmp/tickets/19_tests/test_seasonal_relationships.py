import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib
import pandas as pd


matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.o2.graphs.seasonal_relationships import plot_seasonal_relationships


class SeasonalRelationshipsPlotTests(unittest.TestCase):
    def test_saves_both_stampede_relationship_plots_with_clear_labels(self):
        frame = pd.DataFrame(
            [
                {
                    "station_name": station,
                    "cell_id": cell_id,
                    "season": season,
                    "SWE_mm": swe,
                    "cell_SWE_c": cell_swe,
                    "ENSO_c": enso,
                }
                for station, cell_id, season, swe, cell_swe, enso in [
                    ("Stampede Pass", "171100_1", 2000, 100.0, 80.0, -1.5),
                    ("Other Station", "171100_1", 2000, 900.0, 80.0, -1.5),
                    ("Stampede Pass", "171100_1", 2001, 150.0, 120.0, 0.2),
                    ("Stampede Pass", "171100_1", 2002, 200.0, 220.0, 1.5),
                    ("Other Station", "other_cell", 2000, 9000.0, 9000.0, 2.0),
                ]
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            dataset_path = Path(tmp) / "ds3.csv"
            output_dir = Path(tmp) / "images"
            frame.to_csv(dataset_path, index=False)

            seasonal_figure, relationship_figure = plot_seasonal_relationships(
                dataset_path,
                output_dir,
            )
            try:
                self.assertTrue((output_dir / "season_vs_swe_with_enso.png").is_file())
                self.assertTrue(
                    (output_dir / "enso_vs_swe_stampede-pass.png").is_file()
                )

                season_axis = seasonal_figure.axes[0]
                relationship_axis = relationship_figure.axes[0]
                self.assertEqual(season_axis.get_xlabel(), "Season")
                self.assertEqual(season_axis.get_ylabel(), "SWE (mm)")
                self.assertEqual(
                    relationship_axis.get_xlabel(),
                    "Seasonal Niño 3.4 anomaly (°C)",
                )
                self.assertEqual(relationship_axis.get_ylabel(), "SWE (mm)")
                self.assertEqual(
                    season_axis.collections[0].get_offsets().tolist(),
                    [[2000.0, 80.0], [2001.0, 120.0], [2002.0, 220.0]],
                )
                self.assertEqual(
                    relationship_axis.collections[0].get_offsets().tolist(),
                    [[-1.5, 80.0], [0.2, 120.0], [1.5, 220.0]],
                )

                self.assertEqual(seasonal_figure.texts, [])
                self.assertEqual(relationship_figure.texts, [])
            finally:
                plt.close(seasonal_figure)
                plt.close(relationship_figure)


if __name__ == "__main__":
    unittest.main()
