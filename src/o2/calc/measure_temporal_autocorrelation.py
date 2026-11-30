from pathlib import Path

import pandas as pd

from src.results import update_result_file


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MONTHLY_DATASET_PATH = ROOT / "data" / "ds1.csv"
DEFAULT_SEASONAL_DATASET_PATH = ROOT / "data" / "ds2.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res2.json"
MONTHLY_LAGS = (1, 12)
SEASONAL_LAGS = (1, 2)


def _read_monthly_dataset(dataset_path):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "month", "year", "SWE_mm", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    dataset = dataset.copy()
    for column in ("month", "year", "SWE_mm", "ENSO_c"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")
    valid_time = (
        dataset["month"].between(1, 12)
        & dataset["month"].mod(1).eq(0)
        & dataset["year"].notna()
        & dataset["year"].mod(1).eq(0)
    )
    dataset = dataset[valid_time].copy()
    dataset["_time"] = (
        dataset["year"].astype(int) * 12 + dataset["month"].astype(int) - 1
    )
    dataset["SWE_anomaly_mm"] = dataset["SWE_mm"] - dataset.groupby(
        ["station_name", "month"]
    )["SWE_mm"].transform("mean")
    return dataset


def _read_seasonal_dataset(dataset_path):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "season", "SWE_mm", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    dataset = dataset.copy()
    dataset["season"] = pd.to_numeric(dataset["season"], errors="coerce")
    for column in ("SWE_mm", "ENSO_c"):
        dataset[column] = pd.to_numeric(dataset[column], errors="coerce")
    valid_season = (
        dataset["season"].notna() & dataset["season"].mod(1).eq(0)
    )
    dataset = dataset[valid_season].copy()
    dataset["_time"] = dataset["season"].astype(int)
    return dataset


def _lagged_pairs(values_by_time, lag):
    pairs = []
    for time, current_value in values_by_time.items():
        previous_value = values_by_time.get(time - lag)
        if pd.notna(current_value) and pd.notna(previous_value):
            pairs.append((float(current_value), float(previous_value)))
    return pairs


def _correlation(pairs):
    if len(pairs) < 2:
        return None
    values = pd.DataFrame(pairs, columns=["current", "lagged"])
    if values["current"].nunique() < 2 or values["lagged"].nunique() < 2:
        return None
    correlation = values["current"].corr(values["lagged"])
    return None if pd.isna(correlation) else round(float(correlation), 6)


def _single_series_result(series, lag):
    pairs = _lagged_pairs(series.to_dict(), lag)
    return {
        "r": _correlation(pairs),
        "valid_pair_count": len(pairs),
    }


def _station_series_results(dataset, value_column, lags):
    station_names = sorted(dataset["station_name"].dropna().unique())
    results = {}
    for lag in lags:
        station_results = []
        for station_name in station_names:
            observations = dataset[dataset["station_name"] == station_name]
            series = observations.groupby("_time")[value_column].mean()
            lag_result = _single_series_result(series, lag)
            station_results.append(
                {
                    "station_name": str(station_name),
                    **lag_result,
                }
            )

        valid_rs = [
            item["r"] for item in station_results if item["r"] is not None
        ]
        results[lag] = {
            "station_count": len(station_results),
            "stations_with_valid_r": len(valid_rs),
            "total_valid_pair_count": sum(
                item["valid_pair_count"] for item in station_results
            ),
            "median_station_r": (
                round(float(pd.Series(valid_rs).median()), 6)
                if valid_rs
                else None
            ),
            "station_r_range": (
                {
                    "min_r": min(valid_rs),
                    "max_r": max(valid_rs),
                }
                if valid_rs
                else None
            ),
            "station_results": station_results,
        }
    return results


def _lag_key(lag, unit):
    plural = "" if lag == 1 else "s"
    return f"lag_{lag}_{unit}{plural}"


def _series_results(series, lags, unit):
    return {
        _lag_key(lag, unit): _single_series_result(series, lag)
        for lag in lags
    }


def measure_temporal_autocorrelation(
    monthly_dataset_path=DEFAULT_MONTHLY_DATASET_PATH,
    seasonal_dataset_path=DEFAULT_SEASONAL_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    monthly = _read_monthly_dataset(monthly_dataset_path)
    monthly_swe_results = _station_series_results(
        monthly,
        "SWE_mm",
        MONTHLY_LAGS,
    )
    monthly_anomaly_results = _station_series_results(
        monthly,
        "SWE_anomaly_mm",
        MONTHLY_LAGS,
    )
    monthly_enso = monthly.groupby("_time")["ENSO_c"].mean().dropna()
    monthly_enso_results = _series_results(
        monthly_enso,
        MONTHLY_LAGS,
        "month",
    )

    seasonal = _read_seasonal_dataset(seasonal_dataset_path)
    seasonal_swe_results = _station_series_results(
        seasonal,
        "SWE_mm",
        SEASONAL_LAGS,
    )
    seasonal_enso = seasonal.groupby("_time")["ENSO_c"].mean().dropna()
    seasonal_enso_results = _series_results(
        seasonal_enso,
        SEASONAL_LAGS,
        "season",
    )

    temporal_autocorrelation = {
        "method": (
            "Pearson correlation of a series with itself at the specified "
            "exact time lag."
        ),
        "definitions": {
            "SWE_anomaly_mm": (
                "Monthly SWE_mm minus that station's mean SWE_mm for the "
                "same calendar month across all available monthly records."
            ),
            "monthly_ENSO": (
                "One ENSO_c value per month, averaging station-replicated "
                "monthly values."
            ),
            "seasonal_SWE_peak_mm": (
                "Station-season peak SWE_mm from the condensed dataset."
            ),
            "seasonal_ENSO_mean_c": (
                "One ENSO_c value per season, averaging station-season "
                "records; ENSO_c is the mean of antecedent November-March "
                "values."
            ),
            "missing_time_steps": (
                "A lag pair is included only when both values exist at "
                "exactly the requested month or season difference; missing "
                "steps are never bridged."
            ),
        },
        "monthly": {
            "SWE_mm": {
                _lag_key(lag, "month"): monthly_swe_results[lag]
                for lag in MONTHLY_LAGS
            },
            "SWE_anomaly_mm": {
                _lag_key(lag, "month"): monthly_anomaly_results[lag]
                for lag in MONTHLY_LAGS
            },
            "ENSO_c": monthly_enso_results,
        },
        "seasonal": {
            "SWE_peak_mm": {
                _lag_key(lag, "season"): seasonal_swe_results[lag]
                for lag in SEASONAL_LAGS
            },
            "ENSO_mean_c": seasonal_enso_results,
        },
    }

    return update_result_file(
        result_path,
        {"temporal_autocorrelation": temporal_autocorrelation},
        remove_keys=(
            "monthly_pearson_r",
            "seasonal_pearson_r",
            "lag_months",
            "pairing",
            "interpretation",
        ),
    )


def main():
    measure_temporal_autocorrelation()


if __name__ == "__main__":
    main()
