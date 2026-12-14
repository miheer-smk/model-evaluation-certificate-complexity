import sys
import re
import json
import shutil
import hashlib
import tarfile
from pathlib import Path

work = Path(sys.argv[1])
archive = work / "dclm-baseline.tar.gz"

inventory = (
    work / "archive_members.txt"
).read_text(
    encoding="utf-8-sig"
).splitlines()

pattern = re.compile(
    r"^dclm-baseline/(150M|750M)/"
    r"seed-(\d+)/step-(\d+)\.tar\.gz$"
)

registry = {
    "150M": {},
    "750M": {}
}

for name in inventory:
    name = name.strip().removeprefix("./")
    match = pattern.fullmatch(name)

    if match is None:
        continue

    size, seed, step = match.groups()
    seed, step = int(seed), int(step)

    steps = registry[size].setdefault(seed, {})

    if step in steps:
        raise RuntimeError(
            f"Duplicate checkpoint: {name}"
        )

    steps[step] = name

print("========== SEED COVERAGE ==========")

for size in registry:

    print(f"\nModel size: {size}")

    for seed, steps in sorted(
        registry[size].items()
    ):
        print(
            f"seed={seed} "
            f"checkpoints={len(steps)} "
            f"first={min(steps)} "
            f"last={max(steps)}"
        )

common_seeds = sorted(
    set(registry["150M"])
    & set(registry["750M"])
)

print("\nCommon seeds:", common_seeds)

if len(common_seeds) < 3:
    raise RuntimeError(
        "Fewer than three common seeds."
    )

seeds = common_seeds[:3]

print("[SELECTED] Seeds:", seeds)

selected = []

for size in ("150M", "750M"):

    common_steps = sorted(
        set.intersection(*[
            set(registry[size][seed])
            for seed in seeds
        ])
    )

    if len(common_steps) < 3:
        raise RuntimeError(
            f"Insufficient common steps: {size}"
        )

    first = common_steps[0]
    final = common_steps[-1]

    midpoint = min(
        common_steps[1:-1],
        key=lambda step: (
            abs(2*step-first-final),
            step
        )
    )

    print(
        f"[SELECTED] {size}: "
        f"midpoint={midpoint}, "
        f"final={final}"
    )

    for seed in seeds:

        for role, step in (
            ("midpoint", midpoint),
            ("final", final)
        ):

            selected.append({
                "size": size,
                "seed": seed,
                "role": role,
                "step": step,
                "member": registry[size][seed][step]
            })

assert len(selected) == 12

def save(name, data):
    (work / name).write_text(
        json.dumps(data, indent=2),
        encoding="utf-8"
    )

save("checkpoint_selection.json", selected)

lookup = {
    row["member"]: row
    for row in selected
}

destination = work / "selected_checkpoints"
destination.mkdir(exist_ok=True)

found = set()

print("\n========== SELECTIVE ACQUISITION ==========")

with tarfile.open(archive, "r|gz") as outer:

    for member in outer:

        name = member.name.removeprefix("./")

        if name not in lookup:
            continue

        if name in found or not member.isfile():
            raise RuntimeError(
                f"Invalid member: {name}"
            )

        row = lookup[name]

        filename = (
            f"{row['size']}_"
            f"seed-{row['seed']}_"
            f"step-{row['step']}.tar.gz"
        )

        target = destination / filename
        temporary = target.with_suffix(".part")

        source = outer.extractfile(member)

        if source is None:
            raise RuntimeError(name)

        with source, temporary.open("wb") as out:
            shutil.copyfileobj(
                source, out, 1024*1024
            )

        if temporary.stat().st_size != member.size:
            raise RuntimeError(
                "Nested archive size mismatch."
            )

        temporary.replace(target)

        with target.open("rb") as handle:
            digest = hashlib.file_digest(
                handle, "sha256"
            ).hexdigest()

        row["local_file"] = str(target)
        row["bytes"] = target.stat().st_size
        row["sha256"] = digest

        found.add(name)

        print(
            f"[ACQUIRED {len(found):02d}/12] "
            f"{filename}",
            flush=True
        )

        if len(found) == len(lookup):
            break

if found != set(lookup):
    raise RuntimeError(
        "Some selected archives were not found."
    )

print("\n========== INNER ARCHIVE INVENTORY ==========")

all_members = []

for row in selected:

    path = Path(row["local_file"])

    with tarfile.open(path, "r:gz") as inner:

        names = [
            member.name
            for member in inner
            if member.isfile()
        ]

    arc = [
        name for name in names
        if re.search(
            r"arc[-_ .]?challenge",
            name,
            re.I
        )
    ]

    boolq = [
        name for name in names
        if re.search(r"boolq", name, re.I)
    ]

    row["arc_candidates"] = arc
    row["boolq_candidates"] = boolq
    row["inner_file_count"] = len(names)

    all_members.append({
        "checkpoint": path.name,
        "members": names
    })

    print(
        f"\n{path.name}: "
        f"files={len(names)} "
        f"ARC={len(arc)} "
        f"BoolQ={len(boolq)}"
    )

    for name in arc[:5] + boolq[:5]:
        print(" ", name)

    if not arc or not boolq:
        print("[INFO] Sample member names:")

        for name in names[:15]:
            print(" ", name)

save("nested_checkpoint_manifest.json", selected)
save("inner_archive_members.json", all_members)

coverage_pass = all(
    row["arc_candidates"]
    and row["boolq_candidates"]
    for row in selected
)

summary = {
    "selected_seeds": seeds,
    "selected_checkpoint_archives": len(selected),
    "expected_comparison_panels": 12,
    "task_filename_coverage_pass": coverage_pass,
    "prediction_outcomes_analyzed": 0,
    "model_inference": 0,
    "weight_modifications": 0,
    "protocol_status": "DRAFT"
}

save("discovery_summary.json", summary)

print("\n========== DISCOVERY SUMMARY ==========")
print(json.dumps(summary, indent=2))

if coverage_pass:
    print("[PASS] Required task candidates located.")
else:
    print("[HOLD] Task filename mapping needs review.")

print("[PASS] No prediction outcomes analyzed.")
print("[PASS] No model inference.")
