from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]


def plot_seasonal_relationships(dataset_path, output_dir):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "cell_id", "season", "cell_SWE_c", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    station_rows = dataset[dataset["station_name"] == "Stampede Pass"]
    if station_rows.empty:
        raise ValueError("dataset contains no Stampede Pass seasons")
    cell_ids = station_rows["cell_id"].dropna().unique()
    if len(cell_ids) != 1:
        raise ValueError("Stampede Pass must belong to exactly one cell")

    cell_data = (
        dataset[dataset["cell_id"] == cell_ids[0]]
        .drop_duplicates(subset=["cell_id", "season"])
        .copy()
    )
    seasonal_data = cell_data.dropna(subset=["season", "cell_SWE_c", "ENSO_c"])
    relationship_data = cell_data.dropna(subset=["ENSO_c", "cell_SWE_c"])
    if seasonal_data.empty:
        raise ValueError("Stampede Pass's cell has no complete seasons")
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
        seasonal_data["cell_SWE_c"],
        s=25,
        c=colors,
        alpha=0.6,
    )
    seasonal_axis.set_xlabel("Season")
    seasonal_axis.set_ylabel("SWE (mm)")
    seasonal_axis.grid(alpha=0.25)
    seasonal_axis.legend(
        handles=[
            seasonal_axis.scatter([], [], color="tab:red", label="El Niño"),
            seasonal_axis.scatter([], [], color="tab:blue", label="La Niña"),
            seasonal_axis.scatter([], [], color="0.55", label="Neutral"),
        ]
    )
    seasonal_figure.tight_layout()
    seasonal_figure.savefig(
        output_dir / "season_vs_swe_with_enso.png",
        dpi=200,
    )

    slope, intercept = np.polyfit(
        relationship_data["ENSO_c"],
        relationship_data["cell_SWE_c"],
        1,
    )
    x_values = np.linspace(
        relationship_data["ENSO_c"].min(),
        relationship_data["ENSO_c"].max(),
        100,
    )

    relationship_figure, relationship_axis = plt.subplots(figsize=(7, 4.5))
    relationship_axis.scatter(
        relationship_data["ENSO_c"],
        relationship_data["cell_SWE_c"],
        s=25,
        color="0.45",
        alpha=0.6,
    )
    relationship_axis.plot(x_values, slope * x_values + intercept, color="tab:red")
    relationship_axis.axvline(0, color="0.55", linestyle="--", linewidth=0.8)
    relationship_axis.set_xlabel("Seasonal Niño 3.4 anomaly (°C)")
    relationship_axis.set_ylabel("SWE (mm)")
    relationship_axis.grid(alpha=0.25)
    relationship_figure.tight_layout()
    relationship_figure.savefig(
        output_dir / "enso_vs_swe_stampede-pass.png",
        dpi=200,
    )

    return seasonal_figure, relationship_figure


def main():
    seasonal_figure, relationship_figure = plot_seasonal_relationships(
        ROOT / "data" / "ds3.csv",
        ROOT / "images" / "o2",
    )
    plt.close(seasonal_figure)
    plt.close(relationship_figure)


if __name__ == "__main__":
    main()
