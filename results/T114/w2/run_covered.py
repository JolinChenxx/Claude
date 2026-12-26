"""Run the unchanged T105 amendment-1 calculation on covered snapshots."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np


REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import w2_budget as w2


def run_case(label, source, output):
    raw = (source / "crown.log").read_bytes()
    header, *lines = raw.splitlines(keepends=True)
    rows = [line for line in lines if line.endswith(b"\n")]
    width = len(header.split())
    if not rows or any(len(row.split()) != width for row in rows):
        raise ValueError(f"{label}: malformed crown log")
    end = float(rows[-1].split()[0])
    case = output / label
    staged = case / "input"
    staged.mkdir(parents=True)
    (staged / "crown.log").write_bytes(header + b"".join(rows))
    original = w2.SNAP_T
    selected = []
    mapping = []
    for stamp in original:
        with np.load(REPO / f"results/T100/it15_snap_{stamp}.npz") as plume:
            time = float(plume["t_ns"])
        frame = min(range(0, 801, 10), key=lambda frame: abs(frame - time))
        if max(time, frame) > end:
            continue
        for stem in ("facets", "pieces"):
            name = f"{stem}_{frame:04d}.dat"
            data = (source / name).read_bytes()
            (staged / name).write_bytes(data)
        selected.append(stamp)
        mapping.append({"solver_ns": time, "vof_ns": frame})
    if len(selected) < 2 or selected != list(original[:len(selected)]):
        raise ValueError(f"{label}: missing an interior sample or insufficient coverage")
    try:
        w2.SNAP_T = tuple(selected)
        w2.main(["--vof", str(staged), "--label", label, "--out", str(case)])
    finally:
        w2.SNAP_T = original
    record = json.loads((case / "w2_budget.json").read_text())
    if [row["vof_k"] for row in record["rows"]] != [row["vof_ns"] for row in mapping]:
        raise ValueError(f"{label}: unexpected VOF map")
    record["coverage"] = {
        "crown_end_ns": end,
        "mapping": mapping,
        "source": str(source),
        "script_sha256": hashlib.sha256(Path(w2.__file__).read_bytes()).hexdigest(),
        "inputs_sha256": {
            file.name: hashlib.sha256(file.read_bytes()).hexdigest()
            for file in sorted(staged.iterdir())
        },
    }
    return record


if __name__ == "__main__":
    output = Path(sys.argv[1])
    for item in sys.argv[2:]:
        label, source = item.split("=", 1)
        result = run_case(label, Path(source), output)
        (output / f"{label}.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
