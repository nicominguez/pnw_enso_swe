import math
import tempfile
from pathlib import Path

import pandas as pd

from src.o3.calc.elevation_tertiles import (
    calculate_elevation_tertiles,
    derive_elevation_tertiles,
)


ROOT = Path(__file__).resolve().parents[2]


def assign_cells(
    dataset_path,
    output_path,
    cut_points=None,
):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "season", "huc6", "elevation_m"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[list(required)].isna().any().any():
        raise ValueError(
            "station-season cell identifiers and elevations must not be missing"
        )

    dataset = dataset.copy()
    dataset["elevation_m"] = pd.to_numeric(
        dataset["elevation_m"],
        errors="coerce",
    )
    if dataset["elevation_m"].isna().any():
        raise ValueError("elevation_m must contain numeric values")

    if cut_points is None:
        cut_points = derive_elevation_tertiles(dataset)["cut_points_m"]
    lower_cut = cut_points["lower"]
    upper_cut = cut_points["upper"]
    dataset["elevation_tertile"] = (
        1
        + (dataset["elevation_m"] > lower_cut).astype(int)
        + (dataset["elevation_m"] > upper_cut).astype(int)
    )
    dataset["cell_id"] = (
        dataset["huc6"].astype(str)
        + "_"
        + dataset["elevation_tertile"].astype(str)
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(output_path, index=False)


def calculate_cell_season_means(
    dataset_path,
    output_path,
):
    dataset = pd.read_csv(dataset_path)
    required = {
        "station_name",
        "season",
        "cell_id",
        "SWE_mm",
    }
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "season", "cell_id"]].isna().any().any():
        raise ValueError(
            "station-season cell identifiers must not be missing"
        )

    dataset = dataset.copy()
    dataset["SWE_mm"] = pd.to_numeric(
        dataset["SWE_mm"],
        errors="coerce",
    )

    station_seasons = (
        dataset.dropna(subset=["SWE_mm"])
        .drop_duplicates(["cell_id", "season", "station_name"], keep="first")
    )
    summaries = (
        station_seasons.groupby(["cell_id", "season"], as_index=False)
        .agg(
            **{
                "cell_SWE_c": ("SWE_mm", "mean"),
                "cell_n_station-seasons": ("station_name", "count"),
            }
        )
    )

    dataset = dataset.merge(
        summaries,
        on=["cell_id", "season"],
        how="left",
        validate="many_to_one",
    )
    dataset["cell_n_station-seasons"] = (
        dataset["cell_n_station-seasons"].fillna(0).astype(int)
    )
    dataset["log1pSWE_mm"] = dataset["cell_SWE_c"].map(math.log1p)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(output_path, index=False)


def filter_cells_by_season_support(
    dataset_path,
    output_path,
):
    dataset = pd.read_csv(dataset_path)
    required = {"cell_id", "season"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[list(required)].isna().any().any():
        raise ValueError("cell identifiers and seasons must not be missing")

    season_counts = dataset.groupby("cell_id")["season"].nunique()
    eligible_cells = season_counts[season_counts >= 20].index
    dataset = dataset[dataset["cell_id"].isin(eligible_cells)]

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(output_path, index=False)


def main(
    dataset_path=ROOT / "data" / "ds2.csv",
    output_path=ROOT / "data" / "ds3.csv",
    result_path=ROOT / "results" / "res3.json",
):
    with tempfile.TemporaryDirectory() as temporary_directory:
        cells_path = Path(temporary_directory) / "cells.csv"
        means_path = Path(temporary_directory) / "cell_season_means.csv"
        cut_points = calculate_elevation_tertiles(dataset_path, result_path)
        assign_cells(dataset_path, cells_path, cut_points)
        calculate_cell_season_means(cells_path, means_path)
        filter_cells_by_season_support(means_path, output_path)

    print(output_path)


if __name__ == "__main__":
    main()