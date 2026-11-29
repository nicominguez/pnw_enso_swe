import hashlib
import io
import json
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "initial_filter.json"
SNAPSHOTS_DIR = ROOT / "data" / "snapshots"
AWDB_URL = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
NOAA_URL = "https://psl.noaa.gov/data/timeseries/month/data/nino34.long.anom.csv"
STATIONS_PER_REQUEST = 25


def _get_response(url, params=None):
    response = requests.get(url, params=params, timeout=120)
    response.raise_for_status()
    return response.content


def fetch_snapshot(
    config_path=CONFIG_PATH,
    snapshots_dir=SNAPSHOTS_DIR,
    dataset_path=ROOT / "data" / "ds1.csv",
):
    config = json.loads(Path(config_path).read_text())
    huc2 = str(config["study_area"]["huc2"])
    elevation_min = float(config["elevation_m"]["min"])
    elevation_max = float(config["elevation_m"]["max"])
    elements = config["elements"]
    if elevation_min > elevation_max:
        raise ValueError("elevation_m.min must not exceed elevation_m.max")
    if not {"WTEQ", "TAVG", "PRCP"}.issubset(elements):
        raise ValueError("elements must include WTEQ, TAVG, and PRCP")

    retrieved_at = datetime.now(timezone.utc)
    snapshot_id = retrieved_at.strftime("%Y%m%dT%H%M%S.%fZ")
    snapshots_dir = Path(snapshots_dir)
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    snapshot_path = Path(
        tempfile.mkdtemp(prefix=f"{snapshot_id}-", dir=snapshots_dir)
    )
    raw_dir = snapshot_path / "raw"
    checksums = {}

    def store_raw(relative_path, content):
        path = snapshot_path / relative_path
        path.write_bytes(content)
        checksums[relative_path] = hashlib.sha256(content).hexdigest()

    complete = False
    try:
        raw_dir.mkdir()
        station_params = {
            "stationTriplets": "*:*:SNTL",
            "hucs": f"{huc2}*",
            "activeOnly": "false",
        }
        stations_content = _get_response(f"{AWDB_URL}/stations", station_params)
        store_raw("raw/stations.json", stations_content)
        stations = pd.DataFrame(json.loads(stations_content))
        station_ids = []
        if not stations.empty:
            stations["elevation_m"] = pd.to_numeric(
                stations["elevation"], errors="coerce"
            ) * 0.3048
            stations = stations[
                stations["elevation_m"].between(elevation_min, elevation_max)
            ]
            station_ids = stations["stationTriplet"].dropna().tolist()

        data_url = f"{AWDB_URL}/data"
        data_params = {
            "elements": ",".join(elements),
            "duration": "MONTHLY",
            "beginDate": config["date_range"]["start"],
            "endDate": config["date_range"]["end"],
            "periodRef": "START",
        }
        batches = []
        batch_contents = []
        for start in range(0, len(station_ids), STATIONS_PER_REQUEST):
            params = {
                **data_params,
                "stationTriplets": ",".join(
                    station_ids[start : start + STATIONS_PER_REQUEST]
                ),
            }
            relative_path = f"raw/awdb_{len(batches) + 1:04d}.json"
            content = _get_response(data_url, params)
            store_raw(relative_path, content)
            batches.append({"file": relative_path, "params": params})
                batch_contents.append(content)

        noaa_content = _get_response(NOAA_URL)
        store_raw("raw/nino34.csv", noaa_content)

        manifest = {
            "snapshot_id": snapshot_path.name,
            "retrieved_at": retrieved_at.isoformat().replace("+00:00", "Z"),
            "study_config": config,
            "requests": {
                "stations": {"url": f"{AWDB_URL}/stations", "params": station_params},
                "awdb": {
                    "url": data_url,
                    "common_params": data_params,
                    "batches": batches,
                },
                "nino34": {"url": NOAA_URL, "params": {}},
            },
            "station_filter": {
                "huc2": huc2,
                "elevation_m": {"min": elevation_min, "max": elevation_max},
                "source_elevation_units": "feet",
            },
            "checksums": checksums,
        }
        (snapshot_path / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n"
        )
        dataset = _build_station_month_dataset(
            stations_content,
            batch_contents,
            noaa_content,
        )
        dataset_path = Path(dataset_path)
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = dataset_path.with_suffix(".csv.tmp")
        dataset.to_csv(temporary_path, index=False)
        temporary_path.replace(dataset_path)
        complete = True
    finally:
        if not complete:
            shutil.rmtree(snapshot_path)

    return snapshot_path


def load_snapshot(snapshot_path):
    snapshot_path = Path(snapshot_path)
    manifest = json.loads((snapshot_path / "manifest.json").read_text())
    for relative_path, expected_checksum in manifest["checksums"].items():
        file_path = snapshot_path / relative_path
        try:
            file_path.resolve(strict=True).relative_to(snapshot_path.resolve())
        except ValueError as error:
            raise ValueError(
                f"Snapshot file is outside the snapshot: {relative_path}"
            ) from error
        checksum = hashlib.sha256(file_path.read_bytes()).hexdigest()
        if checksum != expected_checksum:
            raise ValueError(f"Snapshot checksum mismatch: {relative_path}")
    return manifest


if __name__ == "__main__":
    print(fetch_snapshot())