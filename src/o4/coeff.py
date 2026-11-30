import csv
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RESULT_PATH = ROOT / "results" / "res4.json"
DEFAULT_OUTPUT_PATH = ROOT / "data" / "coeff.csv"
FIELDNAMES = [
    "zone",
    "elevation_tercile",
    "estimation",
    "CI lower bound",
    "CI upper bound",
]


def _coefficient_rows(results_path):
    results = json.loads(Path(results_path).read_text())
    if not isinstance(results, dict):
        raise ValueError(f"result file must contain a JSON object: {results_path}")
    try:
        by_cell = results["hac_parameters"]["by_cell"]
    except (KeyError, TypeError) as error:
        raise ValueError(
            "result file must contain hac_parameters.by_cell"
        ) from error
    if not isinstance(by_cell, dict) or not by_cell:
        raise ValueError("hac_parameters.by_cell must contain at least one cell")

    rows = []
    for cell_id, cell in sorted(by_cell.items()):
        try:
            zone, elevation_tercile = cell_id.rsplit("_", 1)
            effect = cell["back_transformed_enso_effect"]
            estimate = float(effect["estimate_percent"])
            lower, upper = (
                float(value)
                for value in effect["normal_confidence_interval_percent"]
            )
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise ValueError(f"invalid HAC effect data for cell: {cell_id}") from error

        if (
            len(zone) != 6
            or not zone.isdigit()
            or elevation_tercile not in {"1", "2", "3"}
            or not all(math.isfinite(value) for value in (estimate, lower, upper))
            or lower > estimate
            or estimate > upper
        ):
            raise ValueError(f"invalid HAC effect data for cell: {cell_id}")

        rows.append(
            {
                "zone": zone,
                "elevation_tercile": int(elevation_tercile),
                "estimation": estimate,
                "CI lower bound": lower,
                "CI upper bound": upper,
            }
        )
    return rows


def write_coefficients(
    result_path=DEFAULT_RESULT_PATH,
    output_path=DEFAULT_OUTPUT_PATH,
):
    rows = _coefficient_rows(result_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    write_coefficients()


if __name__ == "__main__":
    main()
