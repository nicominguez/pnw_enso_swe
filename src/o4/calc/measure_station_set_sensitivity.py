import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.results import update_result_file


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds3.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"
PRESENCE_FRACTION = 0.9
MINIMUM_CELL_SEASONS = 20


def _fit_cell_model(observations):
    observations = observations.sort_values("season")
    seasons = observations["season"].to_numpy(dtype=int)
    if not np.array_equal(seasons, np.arange(seasons[0], seasons[-1] + 1)):
        raise ValueError("cell seasons must be consecutive for HAC estimation")

    exog = pd.DataFrame(
        {
            "const": 1.0,
            "ENSO_c": observations["ENSO_c"].astype(float),
            "centered_season_year": (
                observations["season"] - observations["season"].mean()
            ).astype(float),
        },
        index=observations.index,
    )
    if np.linalg.matrix_rank(exog.to_numpy()) < exog.shape[1]:
        raise ValueError("station-set sensitivity model is not identified")

    count = len(observations)
    max_lags = min(
        count - 1,
        max(1, math.floor(4 * (count / 100) ** (2 / 9))),
    )
    model = sm.OLS(np.log1p(observations["SWE_mm"]), exog).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": max_lags, "use_correction": True},
        use_t=False,
    )
    beta = float(model.params["ENSO_c"])
    if not np.isfinite(beta):
        raise ValueError("station-set sensitivity coefficient is undefined")
    return beta


def measure_station_set_sensitivity(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "season", "cell_id", "SWE_mm", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[list(required)].isna().any().any():
        raise ValueError("station, season, cell, SWE, and Niño values must not be missing")

    dataset = dataset.copy()
    dataset["season"] = pd.to_numeric(dataset["season"], errors="coerce")
    for column in ("SWE_mm", "ENSO_c"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")
    if dataset[["season", "SWE_mm", "ENSO_c"]].isna().any().any():
        raise ValueError("season, SWE, and Niño values must be numeric")
    if dataset.duplicated(["cell_id", "station_name", "season"]).any():
        raise ValueError("dataset must have one row per station-season within each cell")

    by_cell = {}
    total_points = 0
    retained_points = 0
    for cell_id, station_seasons in dataset.groupby("cell_id", sort=True):
        season_count = int(station_seasons["season"].nunique())
        if season_count < MINIMUM_CELL_SEASONS:
            raise ValueError(f"cell has insufficient seasonal support: {cell_id}")
        minimum_presence = math.ceil(PRESENCE_FRACTION * season_count)
        station_presence = station_seasons.groupby("station_name")["season"].nunique()
        retained_stations = set(
            station_presence[station_presence >= minimum_presence].index
        )
        aligned_rows = station_seasons[
            station_seasons["station_name"].isin(retained_stations)
        ]
        if aligned_rows.empty:
            raise ValueError(f"no stations meet the presence criterion: {cell_id}")

        def cell_season_means(rows):
            return (
                rows.groupby("season", as_index=False)
                .agg(SWE_mm=("SWE_mm", "mean"), ENSO_c=("ENSO_c", "mean"))
                .sort_values("season")
                .reset_index(drop=True)
            )

        full_means = cell_season_means(station_seasons)
        aligned_means = cell_season_means(aligned_rows)
        full_beta = _fit_cell_model(full_means)
        aligned_beta = _fit_cell_model(aligned_means)
        full_effect = 100 * math.expm1(full_beta)
        aligned_effect = 100 * math.expm1(aligned_beta)
        if not all(np.isfinite(value) for value in (full_effect, aligned_effect)):
            raise ValueError(f"back-transformed sensitivity is undefined: {cell_id}")

        by_cell[str(cell_id)] = {
            "station_count": int(station_seasons["station_name"].nunique()),
            "retained_station_count": len(retained_stations),
            "minimum_seasons_present": minimum_presence,
            "full_station_season_count": int(len(station_seasons)),
            "retained_station_season_count": int(len(aligned_rows)),
            "season_count": int(len(aligned_means)),
            "full_beta_ENSO": round(full_beta, 6),
            "retained_beta_ENSO": round(aligned_beta, 6),
            "beta_difference": round(aligned_beta - full_beta, 6),
            "full_effect_percent": round(full_effect, 6),
            "retained_effect_percent": round(aligned_effect, 6),
            "effect_difference_percentage_points": round(
                aligned_effect - full_effect,
                6,
            ),
        }
        total_points += len(station_seasons)
        retained_points += len(aligned_rows)

    effect_differences = {
        cell: abs(values["effect_difference_percentage_points"])
        for cell, values in by_cell.items()
    }
    largest_change_cell = max(effect_differences, key=effect_differences.get)
    analysis = {
        "criterion": (
            "Retain stations observed in at least 90% of the cell's available "
            "seasons; exploratory sensitivity analysis."
        ),
        "hac_kernel": "Bartlett (Newey-West)",
        "hac_lag_rule": "floor(4 * (T / 100) ** (2 / 9))",
        "hac_small_sample_correction": True,
        "reference_distribution": "normal",
        "cell_count": len(by_cell),
        "station_season_count_full": total_points,
        "station_season_count_retained": retained_points,
        "station_season_rows_lost": total_points - retained_points,
        "fraction_station_season_rows_lost": round(
            (total_points - retained_points) / total_points,
            6,
        ),
        "median_absolute_effect_change_percentage_points": round(
            float(np.median(list(effect_differences.values()))),
            6,
        ),
        "maximum_absolute_effect_change_percentage_points": round(
            effect_differences[largest_change_cell],
            6,
        ),
        "cell_with_largest_absolute_effect_change": largest_change_cell,
        "negative_effect_count_full": sum(
            values["full_beta_ENSO"] < 0 for values in by_cell.values()
        ),
        "negative_effect_count_retained": sum(
            values["retained_beta_ENSO"] < 0 for values in by_cell.values()
        ),
        "by_cell": by_cell,
    }
    return update_result_file(
        result_path,
        {"station_set_sensitivity": analysis},
    )


def main():
    measure_station_set_sensitivity()


if __name__ == "__main__":
    main()
