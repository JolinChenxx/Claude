from collections import defaultdict
from pathlib import Path
import csv
import json

root = Path("D:/sim_runs/T117/obs_1221A")

def inventory(n):
    path = root / f"cut_{n}"
    gate = json.loads((path / "gate.json").read_text())
    if not gate["prefix_bits"] or not gate.get("reproduced_frozen_miss", True) or gate["last"] != 7870:
        raise ValueError(f"Failed gate on layout {n}: {gate}")
    data = defaultdict(lambda: defaultdict(set))
    def add(tag, key, values):
        data[tag][tuple(map(int, key))].add(tuple(values))
    for rank in range(n):
        with (path / f"obs_{rank}.log").open() as stream:
            for line in stream:
                t = line.split()
                if t[0] == "term":
                    add("ring_term", t[1:3], t[3:5])
                elif t[:2] == ["PE", "global"]:
                    add("normalization", t[2:3], t[3:])
                elif t[0] in ("PE", "Knight") and t[1] in ("input", "admitted"):
                    add("_".join(t[:2]), t[2:4], t[4:])
                elif t[0] == "face":
                    # Ghost conservative slots may be uninitialized across MPI faces.
                    resolved = t[8:9] + [v for i in range(9, len(t), 5) for v in t[i+2:i+5]]
                    add("face_resolved_at_printed_precision", t[1:6], resolved)
                elif t[0] == "cell":
                    k = 2 if t[1] == "pre" else 1
                    add("hydro_pre" if k == 2 else "hydro_post", t[k:k+5], t[k+5:])
        cell_path = path / f"source_cell_audit_{rank}.csv"
        if not cell_path.is_file():
            continue
        with cell_path.open(newline="") as stream:
            pending = {}
            for row in csv.DictReader(stream):
                step = int(row["step"])
                if not 7682 <= step <= 7807:
                    continue
                if row["status"] == "pending":
                    key = step, int(row["ig"]), int(row["jg"])
                    pending[key] = row
                if row["status"] == "commit":
                    for key, cell in pending.items():
                        if key[0] != step:
                            raise ValueError(f"Uncommitted cell row: {key}")
                        for group in ("packet_", "pre_U_", "final_U_"):
                            add(group, key, (float(v).hex() for k, v in cell.items() if k.startswith(group)))
                    pending.clear()
            if pending:
                raise ValueError(f"Incomplete source audit on rank {rank}")
    return data

a, b = map(inventory, (16, 15))
for tag in sorted(a.keys() | b.keys()):
    left, right = a[tag], b[tag]
    common = sorted(left.keys() & right.keys())
    diff = [k for k in common if left[k] != right[k]]
    result = dict(tag=tag, common=len(common), only16=len(left.keys()-right.keys()),
                  only15=len(right.keys()-left.keys()), different=len(diff))
    if diff:
        key = diff[0]
        result["first"] = dict(key=key, ranks16=sorted(left[key]), ranks15=sorted(right[key]))
    print(json.dumps(result))
