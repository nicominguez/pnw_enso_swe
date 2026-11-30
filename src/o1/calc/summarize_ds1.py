import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "data" / "ds1.csv"
DEFAULT_RESULT_PATH = ROOT / "results" / "res1.json"


def summarize_ds1(
    dataset_path=DEFAULT_DATASET_PATH,
    result_path=DEFAULT_RESULT_PATH,
):
    dataset_path = Path(dataset_path)
    result_path = Path(result_path)
    dataset = pd.read_csv(dataset_path)

    elevations = pd.to_numeric(dataset["elevation_m"], errors="coerce").dropna()
    result = {
        "row_count": int(len(dataset)),
        "station_count": int(dataset["station_name"].nunique(dropna=True)),
        "season_count": int(dataset["year"].nunique(dropna=True)),
        "zone_count": int(dataset["huc6"].nunique(dropna=True)),
        "elevation_range_m": {
            "min": round(float(elevations.min()), 3),
            "max": round(float(elevations.max()), 3),
        },
    }

    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(result, indent=2) + "\n")
    temporary_path.replace(result_path)
    return result


if __name__ == "__main__":
    summarize_ds1()
