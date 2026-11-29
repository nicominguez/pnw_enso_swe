from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]


OUTPUT_COLUMNS = [
    "station_name",
    "season",
    "huc6",
    "elevation_m",
    "SWE_mm",
    "n_SWE_mm",
    "ENSO_c",
    "n_ENSO_c",
    "TAVG_c",
    "n_TAVG_c",
    "PRCP_mm",
    "n_PRCP_mm",
]


def condense_station_seasons(
    dataset_path,
    output_path,
):
    dataset = pd.read_csv(dataset_path)
    required = {
        "station_name",
        "month",
        "year",
        "SWE_mm",
        "TAVG_c",
        "PRCP_mm",
        "elevation_m",
        "huc6",
        "ENSO_c",
    }
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    dataset = dataset.copy()
    dataset["month"] = pd.to_numeric(dataset["month"], errors="coerce")
    dataset["year"] = pd.to_numeric(dataset["year"], errors="coerce")
    dataset["SWE_mm"] = pd.to_numeric(dataset["SWE_mm"], errors="coerce")
    dataset["TAVG_c"] = pd.to_numeric(dataset["TAVG_c"], errors="coerce")
    dataset["PRCP_mm"] = pd.to_numeric(dataset["PRCP_mm"], errors="coerce")
    dataset["ENSO_c"] = pd.to_numeric(dataset["ENSO_c"], errors="coerce")

    enso_by_month = (
        dataset.groupby(["year", "month"], dropna=True)["ENSO_c"]
        .mean()
        .dropna()
        .to_dict()
    )

    winter_months = dataset[
        (dataset["month"].isin([12, 1, 2, 3, 4]))
        & dataset["year"].notna()
        & dataset["month"].notna()
    ].copy()
    winter_months["season"] = winter_months.apply(
        lambda row: int(row["year"]) + 1
        if int(row["month"]) == 12
        else int(row["year"]),
        axis=1,
    )

    rows = []
    for (station_name, season), station_season in winter_months.groupby(
        ["station_name", "season"],
        dropna=False,
    ):
        station_season = station_season.copy()
        swe_values = station_season["SWE_mm"].dropna()
        if swe_values.empty:
            continue

        enso_values = []
        for _, observation in station_season.iterrows():
            month = int(observation["month"])
            year = int(observation["year"])
            if month == 12:
                enso_key = (year, 11)
            elif month == 1:
                enso_key = (year - 1, 12)
            else:
                enso_key = (year, month - 1)
            enso_value = enso_by_month.get(enso_key)
            if enso_value is not None:
                enso_values.append(enso_value)

        tavg_values = station_season["TAVG_c"].dropna()
        prcp_values = station_season["PRCP_mm"].dropna()
        huc_values = station_season["huc6"].dropna()
        elevation_values = station_season["elevation_m"].dropna()

        if swe_values.size < 5 or len(enso_values) < 5:
            continue

        rows.append({
            "station_name": station_name,
            "season": int(season),
            "huc6": huc_values.iloc[0] if not huc_values.empty else None,
            "elevation_m": (
                elevation_values.iloc[0] if not elevation_values.empty else None
            ),
            "SWE_mm": swe_values.max(),
            "n_SWE_mm": int(swe_values.size),
            "ENSO_c": (
                sum(enso_values) / len(enso_values) if enso_values else None
            ),
            "n_ENSO_c": int(len(enso_values)),
            "TAVG_c": (
                tavg_values.mean() if not tavg_values.empty else None
            ),
            "n_TAVG_c": int(tavg_values.size),
            "PRCP_mm": (
                prcp_values.mean() if not prcp_values.empty else None
            ),
            "n_PRCP_mm": int(prcp_values.size),
        })

    result = pd.DataFrame(rows, columns=OUTPUT_COLUMNS)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)


def main():
    dataset_path = ROOT / "data" / "ds1.csv"
    output_path = ROOT / "data" / "ds2.csv"
    condense_station_seasons(dataset_path, output_path)
    print(output_path)


if __name__ == "__main__":
    main()
