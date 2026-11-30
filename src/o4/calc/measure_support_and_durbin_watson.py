from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.stattools import durbin_watson

from src.results import update_result_file


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds3.csv"
DEFAULT_PRE_CONDENSATION_PATH = ROOT / "data" / "ds1.csv"
DEFAULT_POST_CONDENSATION_PATH = ROOT / "data" / "ds2.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"


def _support(dataset, point_kind):
    required = {"station_name", "season"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[list(required)].isna().any().any():
        raise ValueError("station and season identifiers must not be missing")

    return {
        "row_count": int(len(dataset)),
        "station_count": int(dataset["station_name"].nunique()),
        "season_count": int(dataset["season"].nunique()),
        "point_kind": point_kind,
    }


def _pre_condensation_support(dataset):
    required = {"station_name", "year", "month"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset["station_name"].isna().any():
        raise ValueError("station identifiers must not be missing")

    dataset = dataset.copy()
    for column in ("year", "month"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")
    if dataset[["year", "month"]].isna().any().any():
        raise ValueError("year and month must contain numeric values")

    winter_months = dataset[dataset["month"].isin([12, 1, 2, 3, 4])].copy()
    winter_months["season"] = winter_months["year"] + (
        winter_months["month"] == 12
    )
    support = _support(winter_months, "station_month")
    support["station_season_count"] = int(
        winter_months[["station_name", "season"]].drop_duplicates().shape[0]
    )
    return support


def _cell_support(dataset):
    required = {"station_name", "season", "cell_id", "ENSO_c", "log1pSWE_mm"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "season", "cell_id"]].isna().any().any():
        raise ValueError("station, season, and cell identifiers must not be missing")

    dataset = dataset.copy()
    dataset["season"] = pd.to_numeric(dataset["season"], errors="coerce")
    for column in ("ENSO_c", "log1pSWE_mm"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")
    if dataset["season"].isna().any():
        raise ValueError("season must contain numeric values")

    cell_seasons = (
        dataset.drop_duplicates(["cell_id", "season"])
        .groupby(["cell_id", "season"], as_index=False)
        .agg(
            ENSO_c=("ENSO_c", "first"),
            log1pSWE_mm=("log1pSWE_mm", "first"),
        )
    )
    support = _support(dataset, "station_season")
    support.update(
        {
            "cell_count": int(dataset["cell_id"].nunique()),
            "cell_season_count": int(len(cell_seasons)),
        }
    )
    return support, cell_seasons


def _durbin_watson_by_cell(cell_seasons):
    by_cell = {}
    for cell_id, observations in cell_seasons.groupby("cell_id", sort=True):
        observations = observations.sort_values("season").dropna(
            subset=["ENSO_c", "log1pSWE_mm"]
        )
        if len(observations) < 4:
            raise ValueError(
                f"not enough complete cell-seasons for Durbin-Watson: {cell_id}"
            )

        centered_season = observations["season"] - observations["season"].mean()
        exog = pd.DataFrame(
            {
                "const": 1.0,
                "ENSO_c": observations["ENSO_c"].astype(float),
                "centered_season_year": centered_season.astype(float),
            },
            index=observations.index,
        )
        if np.linalg.matrix_rank(exog.to_numpy()) < exog.shape[1]:
            raise ValueError(
                f"Durbin-Watson model is not identified for cell: {cell_id}"
            )
        fitted_model = sm.OLS(
            observations["log1pSWE_mm"].astype(float),
            exog,
        ).fit()
        statistic = float(durbin_watson(fitted_model.resid))
        if not np.isfinite(statistic):
            raise ValueError(
                f"Durbin-Watson statistic is undefined for cell: {cell_id}"
            )

        by_cell[str(cell_id)] = {
            "observation_count": int(len(observations)),
            "statistic": round(statistic, 6),
        }
    return by_cell


def measure_support_and_durbin_watson(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
    pre_condensation_dataset_path=DEFAULT_PRE_CONDENSATION_PATH,
    post_condensation_dataset_path=DEFAULT_POST_CONDENSATION_PATH,
):
    before = pd.read_csv(pre_condensation_dataset_path)
    post_condensation = pd.read_csv(post_condensation_dataset_path)
    after = pd.read_csv(dataset_path)

    before_support = _pre_condensation_support(before)
    after_support = _support(post_condensation, "station_season")
    if post_condensation.duplicated(["station_name", "season"]).any():
        raise ValueError("post-condensation data must have one row per station-season")
    after_support["point_count"] = int(len(post_condensation))
    cell_support, cell_seasons = _cell_support(after)
    by_cell = _durbin_watson_by_cell(cell_seasons)

    analysis = {
        "before_condensation": before_support,
        "after_condensation": after_support,
        "after_cell_support_filter": cell_support,
        "durbin_watson": {
            "test": "Durbin-Watson",
            "statistic_name": "Durbin-Watson statistic",
            "model": (
                "OLS of log1pSWE_mm on ENSO_c and centered season year, fit "
                "separately within each cell_id, with seasons ordered for "
                "the residual sequence."
            ),
            "observation_unit": "unique cell_id-season pair",
            "by_cell": by_cell,
        },
        "interpretation": (
            "The per-cell Durbin-Watson statistics describe temporal residual "
            "dependence after adjusting for ENSO_c and the general season "
            "trend. They support one model per cell and justify the temporal "
            "HAC settings for subsequent fits without introducing an "
            "unspecified spatial term."
        ),
    }
    return update_result_file(result_path, {"support_and_durbin_watson": analysis})


def main():
    measure_support_and_durbin_watson()


if __name__ == "__main__":
    main()
