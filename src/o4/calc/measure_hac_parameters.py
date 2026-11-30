import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds3.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"


def _write_result(result_path, analysis):
    result_path = Path(result_path)
    contents = result_path.read_text() if result_path.exists() else ""
    if contents.strip():
        results = json.loads(contents)
        if not isinstance(results, dict):
            raise ValueError(f"result file must contain a JSON object: {result_path}")
    else:
        results = {}

    results["hac_parameters"] = analysis
    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(results, indent=2) + "\n")
    temporary_path.replace(result_path)
    return results


def measure_hac_parameters(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset = pd.read_csv(dataset_path)
    required = {
        "station_name",
        "season",
        "cell_id",
        "ENSO_c",
        "log1pSWE_mm",
    }
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "season", "cell_id"]].isna().any().any():
        raise ValueError("station, season, and cell identifiers must not be missing")

    dataset = dataset.copy()
    dataset["season"] = pd.to_numeric(dataset["season"], errors="coerce")
    for column in ("ENSO_c", "log1pSWE_mm"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")
    if dataset[["season", "ENSO_c", "log1pSWE_mm"]].isna().any().any():
        raise ValueError("season, ENSO_c, and log1pSWE_mm must contain numeric values")

    lag_rule = "floor(4 * (T / 100) ** (2 / 9))"
    by_cell = {}
    for cell_id, observations in dataset.groupby("cell_id", sort=True):
        observations = (
            observations.drop_duplicates(["cell_id", "season"], keep="first")
            .sort_values("season")
        )
        season_values = observations["season"].to_numpy(dtype=int)
        if len(observations) < 3:
            raise ValueError(
                f"not enough complete cell-seasons for HAC: {cell_id}"
            )
        if len(season_values) != len(np.unique(season_values)):
            raise ValueError(f"duplicate seasons for cell: {cell_id}")

        expected_seasons = np.arange(season_values[0], season_values[-1] + 1)
        if not np.array_equal(season_values, expected_seasons):
            raise ValueError(
                f"calendar gaps prevent equally-spaced HAC for cell: {cell_id}"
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
        if exog.shape[1] != 3 or np.linalg.matrix_rank(exog.to_numpy()) < 3:
            raise ValueError(f"HAC model is not identified for cell: {cell_id}")

        observation_count = len(observations)
        max_lags = min(
            observation_count - 1,
            max(1, math.floor(4 * (observation_count / 100) ** (2 / 9))),
        )
        fitted_model = sm.OLS(
            observations["log1pSWE_mm"].astype(float),
            exog,
        ).fit(
            cov_type="HAC",
            cov_kwds={
                "maxlags": max_lags,
                "use_correction": True,
            },
            use_t=False,
        )

        coefficients = {
            name: round(float(fitted_model.params[name]), 6)
            for name in exog.columns
        }
        with np.errstate(over="ignore", invalid="ignore"):
            smearing_factor = float(np.exp(fitted_model.resid.to_numpy()).mean())
            naive_inverse_prediction = float(
                np.expm1(float(fitted_model.params["const"]))
            )
            smearing_adjusted_mean_prediction = float(
                np.exp(float(fitted_model.params["const"])) * smearing_factor - 1
            )
        if not all(
            np.isfinite(value)
            for value in (
                smearing_factor,
                naive_inverse_prediction,
                smearing_adjusted_mean_prediction,
            )
        ):
            raise ValueError(f"retransformation is undefined for cell: {cell_id}")
        standard_errors = {
            name: round(float(fitted_model.bse[name]), 6)
            for name in exog.columns
        }
        confidence_intervals = {
            name: [
                round(float(fitted_model.conf_int().loc[name, 0]), 6),
                round(float(fitted_model.conf_int().loc[name, 1]), 6),
            ]
            for name in exog.columns
        }
        values = list(coefficients.values()) + list(standard_errors.values())
        if not all(np.isfinite(value) for value in values):
            raise ValueError(f"HAC parameters are undefined for cell: {cell_id}")

        enso_slope = coefficients["ENSO_c"]
        by_cell[str(cell_id)] = {
            "observation_count": int(observation_count),
            "first_season": int(season_values[0]),
            "last_season": int(season_values[-1]),
            "hac_max_lags": int(max_lags),
            "coefficients": coefficients,
            "hac_standard_errors": standard_errors,
            "normal_confidence_intervals": confidence_intervals,
            "back_transformed_enso_effect": {
                "method": "100 * expm1(beta_ENSO)",
                "estimand": "percent_change_in_one_plus_cell_mean_SWE_mm",
                "estimate_percent": round(100 * math.expm1(enso_slope), 6),
                "normal_confidence_interval_percent": [
                    round(100 * math.expm1(endpoint), 6)
                    for endpoint in confidence_intervals["ENSO_c"]
                ],
            },
            "retransformation": {
                "method": "Duan nonparametric smearing",
                "reference_prediction": (
                    "ENSO_c = 0 and centered_season_year = 0"
                ),
                "smearing_factor": round(smearing_factor, 6),
                "naive_inverse_prediction_mm": round(
                    naive_inverse_prediction,
                    6,
                ),
                "smearing_adjusted_mean_prediction_mm": round(
                    smearing_adjusted_mean_prediction,
                    6,
                ),
            },
            "r_squared": round(float(fitted_model.rsquared), 6),
            "interpretation": (
                f"One OLS model was fitted within cell {cell_id}; the ENSO_c "
                f"HAC-adjusted slope is {enso_slope:.6f} on the log1p SWE scale."
            ),
        }

    analysis = {
        "test": "OLS with Newey-West HAC standard errors",
        "kernel": "Bartlett (Newey-West)",
        "lag_rule": lag_rule,
        "lag_convention": (
            "The maximum lag for each cell is computed from that cell's "
            "contiguous observation count T."
        ),
        "small_sample_correction": True,
        "reference_distribution": "normal",
        "model": (
            "OLS of log1pSWE_mm on ENSO_c and centered season year, "
            "fit separately per cell"
        ),
        "observation_unit": "unique cell_id-season pair",
        "calendar_support": (
            "Only consecutive, equally-spaced winter seasons are used; "
            "calendar gaps are rejected rather than compressed."
        ),
        "retransformation_note": (
            "Duan's nonparametric smearing estimator corrects retransformation "
            "bias when estimating conditional arithmetic mean SWE from log1p "
            "predictions. It is not a finite-sample guarantee of exact "
            "unbiasedness. The naive inverse prediction is reported for "
            "comparison and is not interpreted as that mean."
        ),
        "by_cell": by_cell,
    }
    return _write_result(result_path, analysis)


def main():
    measure_hac_parameters()


if __name__ == "__main__":
    main()
