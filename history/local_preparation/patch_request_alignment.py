import sys
from pathlib import Path

work = Path(sys.argv[1])

source = work / "verify_requests.py"
target = work / "verify_requests_v2.py"

code = source.read_text(encoding="utf-8-sig")

def replace_once(old, new):
    global code

    if code.count(old) != 1:
        raise RuntimeError(
            "Unexpected source structure. Patch stopped."
        )

    code = code.replace(old, new, 1)

replace_once(
    "    for entry in manifest:",
    """    reference_ids = None

    expected_count = {
        "arc_challenge": 1172,
        "boolq": 3270
    }[task]

    for entry in manifest:"""
)

replace_once(
    """        require(
            ids == set(canonical),
            "Prediction/request ID sets differ"
        )""",
    """        require(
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
        ).hexdigest()"""
)

replace_once(
    '            "matched_documents": len(ids),',
    """            "matched_documents": len(ids),
            "request_documents": len(canonical),
            "unused_request_documents":
                len(canonical) - len(ids),
            "prediction_subset_sha256": subset_digest,
            "common_subset_verified": True,"""
)

replace_once(
    '    "protocol_status": "DRAFT",',
    """    "common_prediction_subsets_verified": True,
    "exact_option_text_identity_verified": False,
    "protocol_status": "DRAFT","""
)

replace_once(
    'work / "request_alignment.json"',
    'work / "request_alignment_v2.json"'
)

compile(code, str(target), "exec")

target.write_text(code, encoding="utf-8")

print("[PASS] Corrected script created.")
print("[PASS] Original script preserved.")
print("[PASS] Syntax verified.")
