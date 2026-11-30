import json
from pathlib import Path
import tempfile

import pandas as pd

from src.o3 import ds3
from src.o3.calc.elevation_tertiles import derive_elevation_tertiles


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds2.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"
MINIMUM_CELL_SEASONS = 20


def _cell_seasons(dataset):
    station_seasons = dataset.drop_duplicates(
        ["cell_id", "season", "station_name"]
    ).copy()
    station_seasons["ENSO_c"] = pd.to_numeric(
        station_seasons["ENSO_c"],
        errors="coerce",
    )
    return (
        station_seasons.groupby(["cell_id", "season"], as_index=False)
        .agg(
            cell_SWE_c=("cell_SWE_c", "first"),
            ENSO_c=("ENSO_c", "mean"),
        )
    )


def _pearson_r(cell_seasons):
    pairs = cell_seasons[["cell_SWE_c", "ENSO_c"]].dropna()
    if len(pairs) < 2:
        return None
    correlation = pairs["cell_SWE_c"].corr(pairs["ENSO_c"])
    return None if pd.isna(correlation) else round(float(correlation), 6)


def _summary(dataset, cell_seasons):
    return {
        "row_count": int(len(dataset)),
        "station_count": int(dataset["station_name"].nunique(dropna=True)),
        "cell_season_count": int(len(cell_seasons)),
        "pearson_r": _pearson_r(cell_seasons),
    }


def _swe_support(cell_seasons):
    swe = cell_seasons["cell_SWE_c"].dropna()
    if swe.empty:
        return {
            "season_count": 0,
            "mean_SWE_mm": None,
            "median_SWE_mm": None,
            "min_SWE_mm": None,
            "max_SWE_mm": None,
        }
    return {
            "season_count": int(len(swe)),
        "mean_SWE_mm": round(float(swe.mean()), 3),
        "median_SWE_mm": round(float(swe.median()), 3),
        "min_SWE_mm": round(float(swe.min()), 3),
        "max_SWE_mm": round(float(swe.max()), 3),
    }


def _write_result(result_path, selection_bias):
    result_path = Path(result_path)
    contents = result_path.read_text() if result_path.exists() else ""
    if contents.strip():
        results = json.loads(contents)
        if not isinstance(results, dict):
            raise ValueError(f"result file must contain a JSON object: {result_path}")
    else:
        results = {}

    results["selection_bias"] = selection_bias
    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(results, indent=2) + "\n")
    temporary_path.replace(result_path)
    return results


def measure_selection_bias(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset = pd.read_csv(dataset_path)
    if "ENSO_c" not in dataset.columns:
        raise ValueError("missing required columns: ENSO_c")
    cut_points = derive_elevation_tertiles(dataset)["cut_points_m"]

    with tempfile.TemporaryDirectory() as temporary_directory:
        temporary_path = Path(temporary_directory)
        cells_path = temporary_path / "cells.csv"
        means_path = temporary_path / "cell_season_means.csv"
        filtered_path = temporary_path / "filtered_cell_seasons.csv"

        ds3.assign_cells(dataset_path, cells_path, cut_points)
        ds3.calculate_cell_season_means(cells_path, means_path)
        ds3.filter_cells_by_season_support(means_path, filtered_path)
        before = pd.read_csv(means_path)
        after = pd.read_csv(filtered_path)

    before_cell_seasons = _cell_seasons(before)
    after_cell_seasons = _cell_seasons(after)
    retained_keys = after_cell_seasons[["cell_id", "season"]].drop_duplicates()
    excluded_cell_seasons = before_cell_seasons.merge(
        retained_keys.assign(_retained=True),
        on=["cell_id", "season"],
        how="left",
    )
    excluded_cell_seasons = excluded_cell_seasons[
        excluded_cell_seasons["_retained"].isna()
    ].drop(columns="_retained")

    selection_bias = {
        "before_filter": _summary(before, before_cell_seasons),
        "after_filter": _summary(after, after_cell_seasons),
        "support": {
            "unit": "unique cell_id-season pairs",
            "retained": _swe_support(after_cell_seasons),
            "excluded": _swe_support(excluded_cell_seasons),
        },
        "filter": {
            "minimum_cell_seasons": MINIMUM_CELL_SEASONS,
        },
        "interpretation": (
            "Pearson r and SWE support summarize unique cell-seasons; row and "
            "station counts describe the member station-season records. These "
            "comparisons are descriptive and show how the support filter "
            "changes observed SWE support and its correlation with ENSO."
        ),
    }
    return _write_result(result_path, selection_bias)


def main():
    measure_selection_bias()


if __name__ == "__main__":
    main()
