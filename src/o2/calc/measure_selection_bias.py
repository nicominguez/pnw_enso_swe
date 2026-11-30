from pathlib import Path

import pandas as pd

from src.results import update_result_file


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MONTHLY_DATASET_PATH = ROOT / "data" / "ds1.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res2.json"
MINIMUM_OBSERVATIONS = 5
MINIMUM_REFERENCE_OBSERVATIONS = 20
WINTER_MONTHS = [12, 1, 2, 3, 4]


def _station_seasons(monthly_dataset_path):
    dataset = pd.read_csv(monthly_dataset_path)
    required = {"station_name", "month", "year", "SWE_mm", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    dataset = dataset.copy()
    for column in ("month", "year", "SWE_mm", "ENSO_c"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")

    enso_by_month = (
        dataset.groupby(["year", "month"], dropna=True)["ENSO_c"]
        .mean()
        .dropna()
        .to_dict()
    )
    winter = dataset[
        dataset["month"].isin(WINTER_MONTHS)
        & dataset["year"].notna()
        & dataset["month"].notna()
    ].copy()
    winter["season"] = winter["year"] + winter["month"].eq(12).astype(int)

    seasons = []
    for (station_name, season), observations in winter.groupby(
        ["station_name", "season"],
        dropna=False,
    ):
        swe_values = observations["SWE_mm"].dropna()
        if swe_values.empty:
            continue

        enso_values = []
        for _, observation in observations.iterrows():
            month = int(observation["month"])
            year = int(observation["year"])
            if month == 12:
                enso_key = (year, 11)
            elif month == 1:
                enso_key = (year - 1, 12)
            else:
                enso_key = (year, month - 1)
            enso = enso_by_month.get(enso_key)
            if enso is not None:
                enso_values.append(enso)

        seasons.append(
            {
                "station_name": station_name,
                "season": int(season),
                "SWE_mm": float(swe_values.max()),
                "n_SWE_mm": int(swe_values.size),
                "ENSO_c": (
                    float(sum(enso_values) / len(enso_values))
                    if enso_values
                    else None
                ),
                "n_ENSO_c": len(enso_values),
            }
        )
    return pd.DataFrame(
        seasons,
        columns=[
            "station_name",
            "season",
            "SWE_mm",
            "n_SWE_mm",
            "ENSO_c",
            "n_ENSO_c",
        ],
    )


def _pearson_r(seasons):
    pairs = seasons[["SWE_mm", "ENSO_c"]].dropna()
    if len(pairs) < 2:
        return None
    correlation = pairs["SWE_mm"].corr(pairs["ENSO_c"])
    return None if pd.isna(correlation) else round(float(correlation), 6)


def _summary(seasons):
    return {
        "row_count": int(len(seasons)),
        "station_count": int(seasons["station_name"].nunique(dropna=True)),
        "pearson_r": _pearson_r(seasons),
    }


def _swe_support(seasons):
    swe = seasons["SWE_mm"]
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


def _monthly_swe_selection_bias(monthly_dataset_path, retained):
    dataset = pd.read_csv(monthly_dataset_path)
    for column in ("month", "year", "SWE_mm"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")

    winter = dataset[
        dataset["month"].isin(WINTER_MONTHS)
        & dataset["year"].notna()
        & dataset["month"].notna()
        & dataset["SWE_mm"].notna()
    ].copy()
    winter["season"] = winter["year"] + winter["month"].eq(12).astype(int)
    retained_seasons = retained[["station_name", "season"]].drop_duplicates()
    winter = winter.merge(
        retained_seasons.assign(_retained=True),
        on=["station_name", "season"],
        how="left",
    )
    winter["_retained"] = winter["_retained"].notna()

    strata = []
    for (station_name, month), observations in winter.groupby(
        ["station_name", "month"],
        dropna=False,
    ):
        retained_values = observations.loc[
            observations["_retained"], "SWE_mm"
        ]
        excluded_values = observations.loc[
            ~observations["_retained"], "SWE_mm"
        ]
        available = len(retained_values) >= MINIMUM_REFERENCE_OBSERVATIONS
        if available:
            p10 = float(retained_values.quantile(0.1))
            p90 = float(retained_values.quantile(0.9))
        else:
            p10 = p90 = None

        def tail_rates(values):
            if not available:
                return {
                    "below_p10_count": None,
                    "below_p10_fraction": None,
                    "above_p90_count": None,
                    "above_p90_fraction": None,
                }
            below_count = int((values < p10).sum())
            above_count = int((values > p90).sum())
            return {
                "below_p10_count": below_count,
                "below_p10_fraction": (
                    round(below_count / len(values), 6) if len(values) else None
                ),
                "above_p90_count": above_count,
                "above_p90_fraction": (
                    round(above_count / len(values), 6) if len(values) else None
                ),
            }

        strata.append(
            {
                "station_name": (
                    str(station_name) if pd.notna(station_name) else None
                ),
                "month": int(month),
                "status": "available" if available else "unavailable",
                "retained_reference_count": int(len(retained_values)),
                "excluded_observation_count": int(len(excluded_values)),
                "retained_observation_count": int(len(retained_values)),
                "reference_thresholds_mm": {
                    "p10": p10,
                    "p90": p90,
                },
                "excluded": tail_rates(excluded_values),
                "retained": tail_rates(retained_values),
            }
        )

    return {
        "minimum_retained_reference_readings": MINIMUM_REFERENCE_OBSERVATIONS,
        "tail_definition": (
            "Below p10 and above p90 are strict comparisons to each "
            "station-month's retained-reading thresholds."
        ),
        "interpretation": (
            "Exploratory descriptive comparisons only; no significance test "
            "is performed, and these results do not establish randomness or "
            "characterize unobserved SWE."
        ),
        "strata": strata,
    }


def measure_selection_bias(
    monthly_dataset_path=DEFAULT_MONTHLY_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    full = _station_seasons(monthly_dataset_path)
    retained = full[
        (full["n_SWE_mm"] >= MINIMUM_OBSERVATIONS)
        & (full["n_ENSO_c"] >= MINIMUM_OBSERVATIONS)
    ]
    excluded = full.drop(retained.index)

    selection_bias = {
        "before_filter": _summary(full),
        "after_filter": _summary(retained),
        "support": {
            "retained": _swe_support(retained),
            "excluded": _swe_support(excluded),
        },
        "monthly_swe": _monthly_swe_selection_bias(
            monthly_dataset_path,
            retained,
        ),
        "filter": {
            "minimum_SWE_observations": MINIMUM_OBSERVATIONS,
            "minimum_ENSO_observations": MINIMUM_OBSERVATIONS,
        },
    }
    return update_result_file(
        result_path,
        {"selection_bias": selection_bias},
        remove_keys=(
            "monthly_pearson_r",
            "seasonal_pearson_r",
            "lag_months",
            "pairing",
            "interpretation",
        ),
    )


def main():
    measure_selection_bias()


if __name__ == "__main__":
    main()
