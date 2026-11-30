import json
from pathlib import Path


def update_result_file(result_path, updates, remove_keys=()):
    result_path = Path(result_path)
    if result_path.exists():
        result = json.loads(result_path.read_text())
        if not isinstance(result, dict):
            raise ValueError(f"result file must contain a JSON object: {result_path}")
    else:
        result = {}

    for key in remove_keys:
        result.pop(key, None)
    result.update(updates)
    result_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = result_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(result, indent=2) + "\n")
    temporary_path.replace(result_path)
    return result
