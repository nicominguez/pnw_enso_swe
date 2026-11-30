import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds3.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"
ALPHA = 0.05
TEST_NAME = "Koenker studentized Breusch-Pagan"


def _cell_seasons(dataset):
    required = {
        "station_name",
        "season",
        "cell_id",
        "ENSO_c",
        "cell_SWE_c",
        "log1pSWE_mm",
    }
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "season", "cell_id"]].isna().any().any():
        raise ValueError("station, season, and cell identifiers must not be missing")

    station_seasons = dataset.drop_duplicates(
        ["cell_id", "season", "station_name"]
    ).copy()
    for column in ("ENSO_c", "cell_SWE_c", "log1pSWE_mm"):
        station_seasons[column] = pd.to_numeric(
            station_seasons[column],
            errors="coerce",
        )

    cell_seasons = station_seasons.groupby(
        ["cell_id", "season"],
        as_index=False,
    ).agg(
        ENSO_c=("ENSO_c", "mean"),
        cell_SWE_c=("cell_SWE_c", "first"),
        log1pSWE_mm=("log1pSWE_mm", "first"),
    )
    return cell_seasons


def _test_scale(cell_seasons, response):
    observations = cell_seasons[["cell_id", "ENSO_c", response]].dropna()
    if observations.empty:
        raise ValueError(f"no complete observations for {response}")

    cell_effects = pd.get_dummies(
        observations["cell_id"],
        drop_first=True,
        dtype=float,
    )
    exog = pd.concat(
        [
            pd.Series(1.0, index=observations.index, name="const"),
            observations[["ENSO_c"]],
            cell_effects,
        ],
        axis=1,
    ).astype(float)
    if len(observations) <= exog.shape[1]:
        raise ValueError(
            f"not enough observations to test homoscedasticity for {response}"
        )
    if np.linalg.matrix_rank(exog.to_numpy()) < exog.shape[1]:
        raise ValueError(f"model predictors are not full rank for {response}")

    fitted_model = sm.OLS(observations[response], exog).fit()
    statistic, p_value, _, _ = het_breuschpagan(
        fitted_model.resid,
        exog,
        robust=True,
    )
    if not np.isfinite(statistic) or not np.isfinite(p_value):
        raise ValueError(f"homoscedasticity test is undefined for {response}")

    return {
        "observation_count": int(len(observations)),
        "statistic": round(float(statistic), 6),
        "p_value": float(p_value),
        "auxiliary_degrees_of_freedom": int(exog.shape[1] - 1),
        "conclusion": (
            "reject"
            if p_value < ALPHA
            else "fail_to_reject"
        ),
    }


def _write_result(result_path, homoscedasticity):
    result_path = Path(result_path)
    contents = result_path.read_text() if result_path.exists() else ""
    if contents.strip():
        results = json.loads(contents)
        if not isinstance(results, dict):
            raise ValueError(f"result file must contain a JSON object: {result_path}")
    else:
        results = {}

    results["homoscedasticity"] = homoscedasticity
    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(results, indent=2) + "\n")
    temporary_path.replace(result_path)
    return results


def measure_homoscedasticity(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset = pd.read_csv(dataset_path)
    cell_seasons = _cell_seasons(dataset)
    homoscedasticity = {
        "test": TEST_NAME,
        "statistic_name": "studentized LM statistic",
        "null_hypothesis": (
            "The OLS residual variance is constant conditional on ENSO_c and "
            "cell fixed effects."
        ),
        "model": (
            "OLS with ENSO_c and cell fixed effects, fit separately to "
            "cell_SWE_c and log1pSWE_mm."
        ),
        "observation_unit": "unique cell_id-season pair",
        "alpha": ALPHA,
        "p_value_convention": (
            "The studentized Breusch-Pagan LM statistic is compared with a "
            "chi-square distribution using the auxiliary regression degrees "
            "of freedom."
        ),
        "serial_dependence_note": (
            "These diagnostic p-values do not adjust for temporal dependence."
        ),
        "raw": _test_scale(cell_seasons, "cell_SWE_c"),
        "log1p": _test_scale(cell_seasons, "log1pSWE_mm"),
    }
    return _write_result(result_path, homoscedasticity)


def main():
    measure_homoscedasticity()


if __name__ == "__main__":
    main()
