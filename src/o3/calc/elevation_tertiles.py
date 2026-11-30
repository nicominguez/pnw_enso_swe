import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds2.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res3.json"


def derive_elevation_tertiles(dataset):
    required = {"station_name", "elevation_m"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    if dataset[["station_name", "elevation_m"]].isna().any().any():
        raise ValueError("station names and elevations must not be missing")

    elevations = pd.to_numeric(dataset["elevation_m"], errors="coerce")
    if elevations.isna().any():
        raise ValueError("elevation_m must contain numeric values")

    station_elevations = pd.DataFrame(
        {"station_name": dataset["station_name"], "elevation_m": elevations}
    ).drop_duplicates("station_name")["elevation_m"]
    if station_elevations.empty:
        raise ValueError("at least one eligible station is required")

    lower_cut, upper_cut = station_elevations.quantile([1 / 3, 2 / 3])
    return {
        "eligible_station_count": int(len(station_elevations)),
        "cut_points_m": {
            "lower": float(lower_cut),
            "upper": float(upper_cut),
        },
    }


def calculate_elevation_tertiles(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset = pd.read_csv(dataset_path)
    elevation_tertiles = derive_elevation_tertiles(dataset)

    result_path = Path(result_path)
    result_contents = result_path.read_text() if result_path.exists() else ""
    if result_contents.strip():
        results = json.loads(result_contents)
        if not isinstance(results, dict):
            raise ValueError(f"result file must contain a JSON object: {result_path}")
    else:
        results = {}

    results["elevation_tertiles"] = elevation_tertiles
    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(results, indent=2) + "\n")
    temporary_path.replace(result_path)
    return elevation_tertiles["cut_points_m"]


def main():
    calculate_elevation_tertiles()


if __name__ == "__main__":
    main()
