import sys
import json
import tarfile
import hashlib
from pathlib import Path

work = Path(sys.argv[1])

manifest = json.loads(
    (work / "nested_checkpoint_manifest.json")
    .read_text(encoding="utf-8-sig")
)

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def read_metadata(entry, task):

    path = Path(entry["local_file"])

    with path.open("rb") as handle:
        digest = hashlib.file_digest(
            handle, "sha256"
        ).hexdigest()

    require(
        digest.lower() == entry["sha256"].lower(),
        f"Archive hash mismatch: {path}"
    )

    expected = (
        f"step-{entry['step']}/"
        f"{task}-predictions.jsonl"
    )

    records = {}

    with tarfile.open(path, "r:gz") as archive:

        matches = [
            member for member in archive
            if member.name.removeprefix("./") == expected
            and member.isfile()
        ]

        require(
            len(matches) == 1,
            f"Ambiguous member: {expected}"
        )

        with archive.extractfile(matches[0]) as source:

            for line in source:

                row = json.loads(line)

                native_id = row["native_id"]

                require(
                    native_id is not None,
                    "Missing native ID"
                )

                key = json.dumps(
                    native_id,
                    sort_keys=True
                )

                require(
                    key not in records,
                    f"Duplicate native ID: {key}"
                )

                metrics = row["metrics"]
                outputs = row["model_output"]

                require(
                    "acc_raw" in metrics
                    and "predicted_index_raw" in metrics,
                    "Missing raw-score fields"
                )

                require(
                    len(outputs) >= 2,
                    "Insufficient answer options"
                )

                require(
                    all(
                        "sum_logits" in output
                        for output in outputs
                    ),
                    "Missing raw log-score fields"
                )

                label = row["label"]

                require(
                    label == metrics["correct_choice"],
                    "Reference label mismatch"
                )

                require(
                    isinstance(label, int)
                    and 0 <= label < len(outputs),
                    "Invalid reference index"
                )

                records[key] = {
                    "doc_id": row["doc_id"],
                    "label": label,
                    "task_hash": row["task_hash"],
                    "option_count": len(outputs),
                    "option_char_lengths": [
                        output.get("num_chars")
                        for output in outputs
                    ]
                }

    require(records, "Empty prediction file")

    return records

registry = {
    (row["size"], row["seed"], row["role"]): row
    for row in manifest
}

results = []

print("========== P1-S9B.4 PAIRING ==========")

for size in ("150M", "750M"):

    for seed in (2, 14, 15):

        old = registry[size, seed, "midpoint"]
        new = registry[size, seed, "final"]

        for task in ("arc_challenge", "boolq"):

            a = read_metadata(old, task)
            b = read_metadata(new, task)

            require(
                set(a) == set(b),
                f"Instance mismatch: {size}/{seed}/{task}"
            )

            mismatches = sum(
                a[key] != b[key]
                for key in a
            )

            require(
                mismatches == 0,
                f"Metadata mismatch: {size}/{seed}/{task}"
            )

            result = {
                "size": size,
                "seed": seed,
                "task": task,
                "old_step": old["step"],
                "new_step": new["step"],
                "matched_instances": len(a),
                "metadata_mismatches": mismatches,
                "required_fields_present": True
            }

            results.append(result)

            print(
                f"[PASS] {size} seed={seed} "
                f"{task}: {len(a)} matched instances",
                flush=True
            )

require(len(results) == 12, "Expected 12 panels")

summary = {
    "panels_verified": len(results),
    "total_matched_rows": sum(
        row["matched_instances"]
        for row in results
    ),
    "metadata_mismatches": 0,
    "required_score_fields_present": True,
    "prediction_outcomes_analyzed": 0,
    "model_inference": 0,
    "option_text_identity_verified": False,
    "protocol_status": "DRAFT",
    "panels": results
}

(work / "pairing_verification.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n========== PAIRING SUMMARY ==========")
print(json.dumps(summary, indent=2))

print("[PASS] Metadata pairing verified.")
print("[PASS] No outcome statistics calculated.")
