from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
CAPTION = "A temporal term is needed in the final model."


def plot_seasonal_relationships(dataset_path, output_dir):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "season", "SWE_mm", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    station_data = dataset[dataset["station_name"] == "Stampede Pass"].copy()
    if station_data.empty:
        raise ValueError("dataset contains no Stampede Pass seasons")

    seasonal_data = station_data.dropna(subset=["season", "SWE_mm"])
    relationship_data = station_data.dropna(subset=["ENSO_c", "SWE_mm"])
    if seasonal_data.empty:
        raise ValueError("Stampede Pass has no seasons with both season and SWE")
    if len(relationship_data) < 2 or relationship_data["ENSO_c"].nunique() < 2:
        raise ValueError("at least two distinct ENSO values are required")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    colors = seasonal_data["ENSO_c"].map(
        lambda value: (
            "tab:red" if value >= 1 else "tab:blue" if value <= -1 else "0.55"
        )
    )
    seasonal_figure, seasonal_axis = plt.subplots(figsize=(7, 4.5))
    seasonal_axis.scatter(
        seasonal_data["season"],
        seasonal_data["SWE_mm"],
        s=25,
        c=colors,
        alpha=0.6,
    )
    seasonal_axis.set_xlabel("Winter season ending year")
    seasonal_axis.set_ylabel("SWE (mm)")
    seasonal_axis.grid(alpha=0.25)
    seasonal_axis.legend(
        handles=[
            seasonal_axis.scatter([], [], color="tab:red", label="El Niño"),
            seasonal_axis.scatter([], [], color="tab:blue", label="La Niña"),
            seasonal_axis.scatter([], [], color="0.55", label="Neutral"),
        ]
    )
    seasonal_figure.tight_layout(rect=(0, 0.14, 1, 1))
    seasonal_figure.text(0.5, 0.02, CAPTION, ha="center", va="bottom", fontsize=9)
    seasonal_figure.savefig(
        output_dir / "season_vs_swe_with_enso.png",
        dpi=200,
    )

    slope, intercept = np.polyfit(
        relationship_data["ENSO_c"],
        relationship_data["SWE_mm"],
        1,
    )
    correlation = relationship_data["ENSO_c"].corr(relationship_data["SWE_mm"])
    x_values = np.linspace(
        relationship_data["ENSO_c"].min(),
        relationship_data["ENSO_c"].max(),
        100,
    )

    relationship_figure, relationship_axis = plt.subplots(figsize=(7, 4.5))
    relationship_axis.scatter(
        relationship_data["ENSO_c"],
        relationship_data["SWE_mm"],
        s=25,
        color="0.45",
        alpha=0.6,
    )
    relationship_axis.plot(x_values, slope * x_values + intercept, color="tab:red")
    relationship_axis.axvline(0, color="0.55", linestyle="--", linewidth=0.8)
    relationship_axis.set_xlabel("Seasonal ENSO anomaly (°C)")
    relationship_axis.set_ylabel("SWE (mm)")
    relationship_axis.text(
        0.04,
        0.95,
        f"Pearson r = {correlation:.2f}",
        transform=relationship_axis.transAxes,
        va="top",
    )
    relationship_axis.grid(alpha=0.25)
    relationship_figure.tight_layout(rect=(0, 0.14, 1, 1))
    relationship_figure.text(
        0.5,
        0.02,
        CAPTION,
        ha="center",
        va="bottom",
        fontsize=9,
    )
    relationship_figure.savefig(
        output_dir / "enso_vs_swe_sampede-pass.png",
        dpi=200,
    )

    return seasonal_figure, relationship_figure


def main():
    seasonal_figure, relationship_figure = plot_seasonal_relationships(
        ROOT / "data" / "ds2.csv",
        ROOT / "images" / "o2",
    )
    plt.close(seasonal_figure)
    plt.close(relationship_figure)


if __name__ == "__main__":
    main()
