import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.stattools import durbin_watson


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds3.csv"
DEFAULT_PRE_CONDENSATION_PATH = ROOT / "data" / "ds2.csv"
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


def _post_condensation_support(dataset):
    required = {"station_name", "season", "cell_id", "ENSO_c", "log1pSWE_mm"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "season", "cell_id"]].isna().any().any():
        raise ValueError("station, season, and cell identifiers must not be missing")

    dataset = dataset.copy()
    for column in ("ENSO_c", "log1pSWE_mm"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")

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
            "point_count": int(len(cell_seasons)),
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
        if len(observations) < 3:
            raise ValueError(
                f"not enough complete cell-seasons for Durbin-Watson: {cell_id}"
            )

        exog = sm.add_constant(observations["ENSO_c"].astype(float))
        if exog.shape[1] != 2 or np.linalg.matrix_rank(exog.to_numpy()) < 2:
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


def _write_result(result_path, analysis):
    result_path = Path(result_path)
    contents = result_path.read_text() if result_path.exists() else ""
    if contents.strip():
        results = json.loads(contents)
        if not isinstance(results, dict):
            raise ValueError(f"result file must contain a JSON object: {result_path}")
    else:
        results = {}

    results["support_and_durbin_watson"] = analysis
    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(results, indent=2) + "\n")
    temporary_path.replace(result_path)
    return results


def measure_support_and_durbin_watson(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
    pre_condensation_dataset_path=DEFAULT_PRE_CONDENSATION_PATH,
):
    before = pd.read_csv(pre_condensation_dataset_path)
    after = pd.read_csv(dataset_path)

    before_support = _support(before, "station_season")
    after_support, cell_seasons = _post_condensation_support(after)
    by_cell = _durbin_watson_by_cell(cell_seasons)

    analysis = {
        "before_condensation": before_support,
        "after_condensation": after_support,
        "durbin_watson": {
            "test": "Durbin-Watson",
            "statistic_name": "Durbin-Watson statistic",
            "model": (
                "OLS of log1pSWE_mm on ENSO_c fit separately within each "
                "cell_id, with seasons ordered for the residual sequence."
            ),
            "observation_unit": "unique cell_id-season pair",
            "by_cell": by_cell,
        },
        "interpretation": (
            "The per-cell Durbin-Watson statistics describe temporal residual "
            "dependence after adjusting for ENSO_c. They support one model per "
            "cell and justify the temporal HAC settings for subsequent fits "
            "without introducing an unspecified spatial term."
        ),
    }
    return _write_result(result_path, analysis)


def main():
    measure_support_and_durbin_watson()


if __name__ == "__main__":
    main()
