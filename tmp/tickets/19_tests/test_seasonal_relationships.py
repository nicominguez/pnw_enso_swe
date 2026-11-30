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
                    "season": season,
                    "SWE_mm": swe,
                    "ENSO_c": enso,
                }
                for station, season, swe, enso in [
                    ("Stampede Pass", 2000, 100.0, -1.5),
                    ("Stampede Pass", 2001, 150.0, 0.2),
                    ("Stampede Pass", 2002, 200.0, 1.5),
                    ("Other Station", 2000, 900.0, 1.8),
                ]
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            dataset_path = Path(tmp) / "ds2.csv"
            output_dir = Path(tmp) / "images"
            frame.to_csv(dataset_path, index=False)

            seasonal_figure, relationship_figure = plot_seasonal_relationships(
                dataset_path,
                output_dir,
            )
            try:
                self.assertTrue((output_dir / "season_vs_swe_with_enso.png").is_file())
                self.assertTrue(
                    (output_dir / "enso_vs_swe_sampede-pass.png").is_file()
                )

                season_axis = seasonal_figure.axes[0]
                relationship_axis = relationship_figure.axes[0]
                self.assertEqual(season_axis.get_xlabel(), "Winter season ending year")
                self.assertEqual(season_axis.get_ylabel(), "SWE (mm)")
                self.assertEqual(
                    relationship_axis.get_xlabel(),
                    "Seasonal ENSO anomaly (°C)",
                )
                self.assertEqual(relationship_axis.get_ylabel(), "SWE (mm)")
                self.assertEqual(
                    season_axis.collections[0].get_offsets().tolist(),
                    [[2000.0, 100.0], [2001.0, 150.0], [2002.0, 200.0]],
                )
                self.assertEqual(
                    relationship_axis.collections[0].get_offsets().tolist(),
                    [[-1.5, 100.0], [0.2, 150.0], [1.5, 200.0]],
                )

                for figure in (seasonal_figure, relationship_figure):
                    caption = " ".join(text.get_text() for text in figure.texts)
                    self.assertIn("temporal term", caption)
                    self.assertIn("final model", caption)
            finally:
                plt.close(seasonal_figure)
                plt.close(relationship_figure)


if __name__ == "__main__":
    unittest.main()
