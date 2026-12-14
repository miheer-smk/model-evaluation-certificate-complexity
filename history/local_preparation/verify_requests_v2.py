import sys
import json
import gzip
import tarfile
import hashlib
from pathlib import Path
from collections import defaultdict, Counter

work = Path(sys.argv[1])

manifest = json.loads(
    (work / "nested_checkpoint_manifest.json")
    .read_text(encoding="utf-8-sig")
)

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def key(row):
    return (
        row["doc_id"],
        json.dumps(row["native_id"], sort_keys=True)
    )

reports = []

print("\n========== REQUEST ALIGNMENT ==========")

for task in ("arc_challenge", "boolq"):

    request_path = (
        work / "requests" /
        f"{task}-requests.jsonl.gz"
    )

    groups = defaultdict(list)
    variants = Counter()

    with gzip.open(
        request_path, "rt", encoding="utf-8"
    ) as handle:

        for line in handle:
            row = json.loads(line)
            groups[key(row)].append(row)
            variants[row["task_name"]] += 1

    print(f"\nTask: {task}")
    print("Unique request documents:", len(groups))
    print("Request variants:", dict(variants))

    canonical = {}

    for k, rows in groups.items():

        choices = rows[0]["doc"]["choices"]
        label = rows[0]["label"]

        require(
            rows[0]["doc"]["gold"] == label,
            "Request gold mismatch"
        )

        require(
            all(
                r["doc"]["choices"] == choices
                and r["doc"]["query"] ==
                    rows[0]["doc"]["query"]
                and r["label"] == label
                and r["doc"]["gold"] == label
                for r in rows
            ),
            f"Inconsistent request document: {k}"
        )

        by_index = defaultdict(set)

        for row in rows:
            by_index[row["idx"]].add(
                row["request"]["continuation"]
            )

        require(
            set(by_index) == set(range(len(choices))),
            f"Request option indices mismatch: {k}"
        )

        require(
            all(len(v) == 1 for v in by_index.values()),
            f"Ambiguous continuations: {k}"
        )

        continuations = [
            next(iter(by_index[i]))
            for i in range(len(choices))
        ]

        canonical[k] = {
            "label": label,
            "choices": choices,
            "continuations": continuations
        }

    reference_ids = None

    expected_count = {
        "arc_challenge": 1172,
        "boolq": 3270
    }[task]

    for entry in manifest:

        archive_path = Path(entry["local_file"])

        with archive_path.open("rb") as handle:
            digest = hashlib.file_digest(
                handle, "sha256"
            ).hexdigest()

        require(
            digest.lower() == entry["sha256"].lower(),
            "Checkpoint archive hash mismatch"
        )

        expected = (
            f"step-{entry['step']}/"
            f"{task}-predictions.jsonl"
        )

        ids = set()
        length_modes = {"choice", "continuation"}

        with tarfile.open(archive_path, "r:gz") as archive:

            members = [
                m for m in archive
                if m.name.removeprefix("./") == expected
                and m.isfile()
            ]

            require(len(members) == 1, expected)

            with archive.extractfile(members[0]) as handle:

                for line in handle:

                    row = json.loads(line)
                    k = key(row)

                    require(k not in ids, "Duplicate ID")
                    require(k in canonical, "Request missing")

                    ids.add(k)
                    request = canonical[k]

                    require(
                        row["label"] == request["label"],
                        "Reference mismatch"
                    )

                    lengths = [
                        output["num_chars"]
                        for output in row["model_output"]
                    ]

                    require(
                        len(lengths) == len(request["choices"]),
                        "Option count mismatch"
                    )

                    if lengths != [
                        len(c) for c in request["choices"]
                    ]:
                        length_modes.discard("choice")

                    if lengths != [
                        len(c) for c in request["continuations"]
                    ]:
                        length_modes.discard("continuation")

        require(
            ids.issubset(set(canonical)),
            "Prediction IDs missing from request archive"
        )

        require(
            len(ids) == expected_count,
            f"Unexpected prediction count: {len(ids)}"
        )

        if reference_ids is None:
            reference_ids = set(ids)
        else:
            require(
                ids == reference_ids,
                "Selected prediction subsets differ across checkpoints"
            )

        require(
            bool(length_modes),
            "No consistent option length convention"
        )

        subset_digest = hashlib.sha256(
            json.dumps(
                sorted(ids),
                ensure_ascii=True,
                separators=(",", ":")
            ).encode("utf-8")
        ).hexdigest()

        result = {
            "size": entry["size"],
            "seed": entry["seed"],
            "step": entry["step"],
            "task": task,
            "matched_documents": len(ids),
            "request_documents": len(canonical),
            "unused_request_documents":
                len(canonical) - len(ids),
            "prediction_subset_sha256": subset_digest,
            "common_subset_verified": True,
            "reference_labels_match": True,
            "option_counts_match": True,
            "consistent_length_conventions":
                sorted(length_modes),
            "prediction_outcomes_analyzed": 0
        }

        reports.append(result)

        print(
            f"[PASS] {entry['size']} "
            f"seed={entry['seed']} "
            f"step={entry['step']} "
            f"{task}: {len(ids)} requests; "
            f"length modes={sorted(length_modes)}"
        )

summary = {
    "checkpoint_task_files": len(reports),
    "matched_checkpoint_rows": sum(
        r["matched_documents"] for r in reports
    ),
    "all_have_consistent_length_convention": all(
        r["consistent_length_conventions"]
        for r in reports
    ),
    "held_out_outcome_statistics_calculated": False,
    "common_prediction_subsets_verified": True,
    "exact_option_text_identity_verified": False,
    "protocol_status": "DRAFT",
    "reports": reports
}

(work / "request_alignment_v2.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n========== ALIGNMENT SUMMARY ==========")

for k, v in summary.items():
    if k != "reports":
        print(f"{k}: {v}")

print("[PASS] Request metadata comparison complete.")
