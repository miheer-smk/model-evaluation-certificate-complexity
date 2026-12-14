import sys
import gzip
import json
from pathlib import Path

root = Path(sys.argv[1])

def schema(value, depth=0):
    if depth >= 4:
        return type(value).__name__

    if isinstance(value, dict):
        return {
            k: schema(v, depth+1)
            for k, v in value.items()
        }

    if isinstance(value, list):
        return {
            "length": len(value),
            "element_schema": (
                schema(value[0], depth+1)
                if value else None
            )
        }

    return type(value).__name__

reports = []

for task in ("arc_challenge", "boolq"):
    path = root / f"{task}-requests.jsonl.gz"

    count = 0
    first = None

    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue

            row = json.loads(line)

            if first is None:
                first = schema(row)

            count += 1

    report = {
        "task": task,
        "request_records": count,
        "schema": first
    }

    reports.append(report)

    print(json.dumps(report, indent=2))

(root / "request_schema.json").write_text(
    json.dumps(reports, indent=2),
    encoding="utf-8"
)

print("[PASS] Request structure inspected.")
print("[PASS] No checkpoint outcomes analyzed.")
