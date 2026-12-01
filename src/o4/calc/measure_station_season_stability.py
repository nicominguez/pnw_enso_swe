import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.results import update_result_file


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds3.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"
ALPHA = 0.05


def measure_station_season_stability(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "season", "SWE_mm"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "season"]].isna().any().any():
        raise ValueError("station and season identifiers must not be missing")
    if dataset.duplicated(["station_name", "season"]).any():
        raise ValueError("dataset must have one row per station-season")

    dataset = dataset.copy()
    dataset["season"] = pd.to_numeric(dataset["season"], errors="coerce")
    dataset["SWE_mm"] = pd.to_numeric(dataset["SWE_mm"], errors="coerce")
    if dataset[["season", "SWE_mm"]].isna().any().any():
        raise ValueError("season and SWE_mm must contain numeric values")

    station_count = int(dataset["station_name"].nunique())
    station_season_count = int(dataset["season"].nunique())
    if station_count < 2 or station_season_count < 3:
        raise ValueError(
            "station snowiness trend requires at least two stations "
            "and three seasons"
        )

    station_season_variance = _measure_station_season_variance(dataset)

    station_climatology = dataset.groupby("station_name")["SWE_mm"].mean()
    station_seasons = dataset[["station_name", "season"]].copy()
    station_seasons["station_climatology_mm"] = station_seasons[
        "station_name"
    ].map(station_climatology)
    seasonal_roster = (
        station_seasons.groupby("season", as_index=False)
        .agg(
            represented_station_count=("station_name", "nunique"),
            mean_station_climatology_mm=("station_climatology_mm", "mean"),
        )
        .sort_values("season")
    )

    observation_count = len(seasonal_roster)
    max_lags = min(
        observation_count - 1,
        max(1, math.floor(4 * (observation_count / 100) ** (2 / 9))),
    )
    centered_season = seasonal_roster["season"] - seasonal_roster["season"].mean()
    predictors = pd.DataFrame(
        {
            "const": 1.0,
            "season": centered_season,
        }
    )
    fitted_model = sm.OLS(
        seasonal_roster["mean_station_climatology_mm"],
        predictors,
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": max_lags},
        use_t=True,
    )
    slope = float(fitted_model.params["season"])
    standard_error = float(fitted_model.bse["season"])
    statistic = float(fitted_model.tvalues["season"])
    p_value = float(fitted_model.pvalues["season"])
    if not all(np.isfinite(value) for value in (slope, standard_error, statistic, p_value)):
        raise ValueError("station snowiness trend is undefined for the input data")

    conclusion = "reject" if p_value < ALPHA else "fail_to_reject"
    direction = "toward snowier stations" if slope > 0 else "toward less snowy stations"
    if conclusion == "reject":
        interpretation = (
            f"Reject the no-trend hypothesis: the represented station set shifts "
            f"{direction}, at an estimated {slope:.3f} mm/year in mean station "
            "climatological SWE. This changing composition may affect SWE support "
            "and the SWE~ENSO association; it does not measure a change in "
            "within-station SWE or the ENSO effect."
        )
    else:
        interpretation = (
            f"Fail to reject the no-trend hypothesis: there is insufficient "
            f"evidence that the represented station set shifts {direction}. "
            "This does not rule out non-linear or short-term composition changes."
        )

    station_snowiness_trend = {
        "test": "OLS linear trend with HAC standard errors",
        "statistic_name": "t",
        "null_hypothesis": (
            "The mean long-run SWE climatology of represented stations has no "
            "linear trend across seasons."
        ),
        "model": (
            "Seasonal mean station climatology regressed on season year, with "
            "Newey-West HAC standard errors."
        ),
        "station_climatology_definition": (
            "Mean SWE_mm across all observed station-seasons for each station."
        ),
        "seasonal_roster_metric": (
            "Mean station climatology among stations represented in each season."
        ),
        "observation_unit": "season",
        "station_count": station_count,
        "season_count": station_season_count,
        "alpha": ALPHA,
        "hac_max_lags": max_lags,
        "p_value_convention": (
            "Two-sided t-test of the linear trend slope using HAC standard "
            "errors and season_count - 2 residual degrees of freedom. "
            "Extremely small tail probabilities may underflow to 0.0."
        ),
        "slope_mm_per_year": round(slope, 6),
        "standard_error_mm_per_year": round(standard_error, 6),
        "statistic": round(statistic, 6),
        "degrees_of_freedom": int(fitted_model.df_resid),
        "p_value": p_value,
        "conclusion": conclusion,
        "interpretation": interpretation,
        "seasonal_roster_snowiness": [
            {
                "season": int(row.season),
                "represented_station_count": int(row.represented_station_count),
                "mean_station_climatology_mm": round(
                    float(row.mean_station_climatology_mm),
                    6,
                ),
            }
            for row in seasonal_roster.itertuples(index=False)
        ],
    }
    return update_result_file(
        result_path,
        {
            "station_snowiness_trend": station_snowiness_trend,
            "station_season_variance": station_season_variance,
        },
        remove_keys=("station_season_stability",),
    )


def _measure_station_season_variance(dataset):
    swe_values = dataset["SWE_mm"].to_numpy(dtype=float)
    if not np.isfinite(swe_values).all() or (swe_values < 0).any():
        raise ValueError("SWE_mm must be finite and nonnegative")
    log_swe = np.log1p(swe_values)
    total_sum_squares = float(np.sum((log_swe - log_swe.mean()) ** 2))
    if total_sum_squares <= 0:
        raise ValueError("station-season SWE must have nonzero variance")

    station_effects = pd.get_dummies(
        dataset["station_name"].astype("category"),
        drop_first=True,
        dtype=float,
    ).add_prefix("station_")
    season_effects = pd.get_dummies(
        dataset["season"].astype("category"),
        drop_first=True,
        dtype=float,
    ).add_prefix("season_")
    intercept = pd.DataFrame({"const": 1.0}, index=dataset.index)

    station_only = sm.OLS(
        log_swe,
        pd.concat([intercept, station_effects], axis=1),
    ).fit()
    season_only = sm.OLS(
        log_swe,
        pd.concat([intercept, season_effects], axis=1),
    ).fit()
    combined = sm.OLS(
        log_swe,
        pd.concat([intercept, station_effects, season_effects], axis=1),
    ).fit()

    def conditional_share(reduced_sum_squares):
        explained_sum_squares = float(reduced_sum_squares - combined.ssr)
        tolerance = np.finfo(float).eps * total_sum_squares * 100
        if explained_sum_squares < -tolerance:
            raise ValueError(
                "combined model explains less variance than a reduced model"
            )
        explained_sum_squares = max(explained_sum_squares, 0.0)
        if reduced_sum_squares <= tolerance:
            partial_r_squared = 0.0
        else:
            partial_r_squared = explained_sum_squares / reduced_sum_squares
        return (
            explained_sum_squares / total_sum_squares,
            partial_r_squared,
        )

    station_total_share, station_partial_r_squared = conditional_share(
        season_only.ssr
    )
    season_total_share, season_partial_r_squared = conditional_share(
        station_only.ssr
    )
    return {
        "model": (
            "Descriptive OLS variance decomposition of log1p(SWE_mm) using "
            "additive station and season fixed effects."
        ),
        "observation_unit": "station-season",
        "observation_count": len(dataset),
        "station_count": int(dataset["station_name"].nunique()),
        "season_count": int(dataset["season"].nunique()),
        "station_only_r_squared": round(
            1 - float(station_only.ssr) / total_sum_squares,
            6,
        ),
        "season_only_r_squared": round(
            1 - float(season_only.ssr) / total_sum_squares,
            6,
        ),
        "combined_r_squared": round(
            1 - float(combined.ssr) / total_sum_squares,
            6,
        ),
        "station_incremental_share_of_total_variance": round(
            station_total_share,
            6,
        ),
        "station_partial_r_squared_given_season": round(
            station_partial_r_squared,
            6,
        ),
        "season_incremental_share_of_total_variance": round(
            season_total_share,
            6,
        ),
        "season_partial_r_squared_given_station": round(
            season_partial_r_squared,
            6,
        ),
        "inference": (
            "Descriptive only. No F-test p-values are reported because the "
            "station-season rows share station and season effects and seasons "
            "may be serially dependent; an independent-row F test would not "
            "provide valid inference."
        ),
    }


def main():
    measure_station_season_stability()


if __name__ == "__main__":
    main()
