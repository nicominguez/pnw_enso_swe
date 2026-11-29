import hashlib
import json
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


def _json_records(content):
    payload = json.loads(content)
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("stations", "stationData", "data"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def _first_value(record, *keys, default=None):
    for key in keys:
        if key in record and record[key] is not None:
            return record[key]
    return default


def _element_values(record):
    values_by_element = {}

    live_elements = record.get("data")
    if isinstance(live_elements, list):
        for element in live_elements:
            station_element = element.get("stationElement", {})
            element_code = _first_value(
                station_element,
                "elementCode",
                "element",
                "code",
            )
            values = element.get("values")
            if element_code and isinstance(values, list):
                values_by_element[element_code] = values
        if values_by_element:
            return values_by_element

    elements = record.get("elements")
    if not isinstance(elements, list):
        return {}
    for element in elements:
        element_code = _first_value(element, "elementCode", "element", "code")
        values = element.get("values")
        if element_code and isinstance(values, list):
            values_by_element[element_code] = values
    return values_by_element


def _parse_noaa_enso(content):
    rows = []
    text = content.decode("utf-8", errors="replace")
    for line in text.splitlines():
        fields = [field.strip() for field in line.split(",")]
        if len(fields) < 2:
            continue
        date = pd.to_datetime(fields[0], format="%Y-%m-%d", errors="coerce")
        if pd.isna(date):
            continue
        value = pd.to_numeric(fields[1], errors="coerce")
        if pd.isna(value) or float(value) == -99.99:
            continue
        rows.append(
            {
                "month": date.month,
                "year": date.year,
                "ENSO_c": float(value),
            }
        )
    if not rows:
        return pd.DataFrame(columns=["month", "year", "ENSO_c"])
    return pd.DataFrame(rows)


def _build_station_month_dataset(
    stations_content,
    awdb_contents,
    noaa_content,
):
    stations = pd.DataFrame(_json_records(stations_content))
    if stations.empty:
        return pd.DataFrame(
            columns=[
                "station_name",
                "month",
                "year",
                "SWE_mm",
                "TAVG_c",
                "PRCP_mm",
                "latitude",
                "longitude",
                "elevation_m",
                "huc6",
                "ENSO_c",
            ]
        )

    stations["stationTriplet"] = stations.apply(
        lambda row: _first_value(
            row.to_dict(),
            "stationTriplet",
            "station_triplet",
            "triplet",
        ),
        axis=1,
    )
    stations["station_name"] = stations.apply(
        lambda row: _first_value(
            row.to_dict(),
            "stationName",
            "name",
            "station_name",
            default="",
        ),
        axis=1,
    )
    stations["elevation_m"] = (
        pd.to_numeric(stations["elevation"], errors="coerce")
        if "elevation" in stations
        else pd.Series([None] * len(stations))
    ) * 0.3048
    stations["latitude"] = (
        pd.to_numeric(stations["latitude"], errors="coerce")
        if "latitude" in stations
        else pd.Series([None] * len(stations))
    )
    stations["longitude"] = (
        pd.to_numeric(stations["longitude"], errors="coerce")
        if "longitude" in stations
        else pd.Series([None] * len(stations))
    )

    def huc6_value(record):
        huc = str(
            _first_value(record, "huc6", "huc", "hucCode", default="")
        ).strip()
        return huc[:6] if huc else None

    stations["huc6"] = stations.apply(
        lambda row: huc6_value(row.to_dict()),
        axis=1,
    )
    station_metadata = stations.set_index("stationTriplet")

    enso = _parse_noaa_enso(noaa_content)
    rows = []
    for content in awdb_contents:
        for record in _json_records(content):
            station_triplet = _first_value(
                record,
                "stationTriplet",
                "station_triplet",
                "triplet",
            )
            if station_triplet not in station_metadata.index:
                continue
            metadata = station_metadata.loc[station_triplet]
            element_values = _element_values(record)
            monthly_dates = set()
            for values in element_values.values():
                for value in values:
                    month = _first_value(value, "month")
                    year = _first_value(value, "year")
                    if month is None or year is None:
                        date = pd.to_datetime(
                            _first_value(value, "date", "beginDate"),
                            errors="coerce",
                        )
                        if pd.notna(date):
                            month = date.month
                            year = date.year
                    if month is not None and year is not None:
                        monthly_dates.add((int(year), int(month)))

            for year, month in sorted(monthly_dates):
                row = {
                    "station_name": metadata["station_name"],
                    "month": month,
                    "year": year,
                    "latitude": metadata["latitude"],
                    "longitude": metadata["longitude"],
                    "elevation_m": metadata["elevation_m"],
                    "huc6": metadata["huc6"],
                }
                for element_code, output_name, conversion in (
                    ("WTEQ", "SWE_mm", 25.4),
                    ("PRCP", "PRCP_mm", 25.4),
                    ("TAVG", "TAVG_c", None),
                ):
                    value = None
                    for candidate in element_values.get(element_code, []):
                        candidate_month = _first_value(candidate, "month")
                        candidate_year = _first_value(candidate, "year")
                        if candidate_month is None or candidate_year is None:
                            candidate_date = pd.to_datetime(
                                _first_value(candidate, "date", "beginDate"),
                                errors="coerce",
                            )
                            if pd.notna(candidate_date):
                                candidate_month = candidate_date.month
                                candidate_year = candidate_date.year
                        if (
                            candidate_month is not None
                            and candidate_year is not None
                            and int(candidate_month) == month
                            and int(candidate_year) == year
                        ):
                            value = pd.to_numeric(
                                _first_value(candidate, "value", "val"),
                                errors="coerce",
                            )
                            break
                    if pd.isna(value):
                        row[output_name] = None
                    elif element_code == "TAVG":
                        row[output_name] = (float(value) - 32.0) * 5.0 / 9.0
                    else:
                        row[output_name] = float(value) * conversion
                rows.append(row)

    dataset = pd.DataFrame(rows)
    if dataset.empty:
        dataset = pd.DataFrame(
            columns=[
                "station_name",
                "month",
                "year",
                "SWE_mm",
                "TAVG_c",
                "PRCP_mm",
                "latitude",
                "longitude",
                "elevation_m",
                "huc6",
                "ENSO_c",
            ]
        )
    else:
        dataset = dataset.merge(
            enso,
            on=["month", "year"],
            how="left",
        )
        dataset = dataset[
            [
                "station_name",
                "month",
                "year",
                "SWE_mm",
                "TAVG_c",
                "PRCP_mm",
                "latitude",
                "longitude",
                "elevation_m",
                "huc6",
                "ENSO_c",
            ]
        ]
    return dataset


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

    station_params = {
        "stationTriplets": "*:*:SNTL",
        "hucs": f"{huc2}*",
        "activeOnly": "false",
    }
    stations_content = _get_response(f"{AWDB_URL}/stations", station_params)
    stations = pd.DataFrame(_json_records(stations_content))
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
    batch_contents = []
    for start in range(0, len(station_ids), STATIONS_PER_REQUEST):
        params = {
            **data_params,
            "stationTriplets": ",".join(
                station_ids[start : start + STATIONS_PER_REQUEST]
            ),
        }
        batch_contents.append(_get_response(data_url, params))

    noaa_content = _get_response(NOAA_URL)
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
    return dataset_path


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