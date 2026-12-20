"""Ordered H.2-a item 9 restart comparison against a frozen run plan.

The plan is fixed before comparison. It contains the parent epoch and dump
index SHA-256s, seed and later analysis schedule, terminal step, and the
registered switch step and frames. Times in the plan use binary64 hex.
"""

import argparse
import json
import math
import struct
from hashlib import file_digest
from pathlib import Path

EXACT = (0, 1, 2, 3, 7, 9, 10, 11, 12, 13, 15, 17, 18, 19, 24)
ZERO = (7, 11, 12, 13, 17, 18)
LEDGER = (4, 5, 6, 8, 16, 20, 21, 22, 23)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def bits(value):
    return struct.pack("<d", value)


def key(row):
    return int(row[0]), int(row[24])


def read_epochs(path):
    rows = []
    seen = set()
    previous = -1
    for line_number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        row = tuple(map(float, line.split()))
        require(len(row) == 25 and all(map(math.isfinite, row)),
                f"{path}:{line_number}: malformed epoch row")
        step, phase = key(row)
        require(row[0] == step and step >= previous and row[24] == phase
                and phase in (0, 1, 2), f"{path}:{line_number}: malformed or reordered key")
        require((step, phase) not in seen, f"{path}:{line_number}: duplicate {(step, phase)}")
        rows.append(row)
        seen.add((step, phase))
        previous = step
    return rows


def seed(rows, step, parent, epoch):
    boundary = [row for row in rows if row[0] == step]
    phases = [key(row)[1] for row in boundary]
    require(phases == ([2, 0, 1] if parent else [0, 1]),
            f"{'parent' if parent else 'restart'} seed {step}: phases {phases}")
    pre = boundary[-2]
    require(bits(pre[1]) == bits(epoch), f"seed {step}: frozen epoch time differs")
    if parent:
        require(all(bits(a) == bits(b) for a, b in zip(boundary[0][:24], pre[:24])),
                f"seed {step}: parent analysis differs from pre-advance row")
    return pre


def compare_rows(parent, restart, plan):
    s = plan["seed_step"]
    end = plan["terminal_step"]
    schedule = plan["later_analysis_steps"]
    require(s < end and schedule and schedule[-1] == end
            and all(a < b for a, b in zip([s, *schedule], schedule)),
            "invalid frozen analysis schedule")
    epoch = float.fromhex(plan["seed_epoch_hex"])
    left_seed, right_seed = seed(parent, s, True, epoch), seed(restart, s, False, epoch)

    expected = []
    cursor = iter(schedule)
    analysis = next(cursor)
    for step in range(s, end):
        if step == analysis:
            expected.append((step, 2))
            analysis = next(cursor)
        expected.append((step, 1))
    expected.append((end, 2))

    def select(rows):
        return [row for row in rows if (row[24] == 1 and row[0] >= s)
                or (row[24] == 2 and row[0] > s)]

    left, right = select(parent), select(restart)
    for side, rows in (("parent", left), ("restart", right)):
        require(len(rows) == len(expected),
                f"{side}: {len(rows)} analysis rows, expected {len(expected)}")
        for row, wanted in zip(rows, expected):
            require(key(row) == wanted, f"{side}: expected {wanted}, found {key(row)}")
        require(bits(rows[-1][1]) == bits(46.0), f"{side}: terminal time differs from 46 ns")

    def check(a, b, base_a=None, base_b=None):
        for column in EXACT:
            require(bits(a[column]) == bits(b[column]),
                    f"{key(a)} column {column}: {a[column].hex()} != {b[column].hex()}")
        for row in (a, b):
            require(all(row[c] == 0 for c in ZERO) and 0 <= row[14] <= 1e-12,
                    f"{key(row)}: forbidden counter or remap residual")
        cumulative = relative = 0.0
        for c in LEDGER:
            x, y = a[c], b[c]
            residual = abs(x-y) / max(1., abs(x), abs(y))
            require(residual <= 1e-10, f"{key(a)} column {c}: cumulative residual {residual}")
            cumulative = max(cumulative, residual)
            if base_a is not None:
                x, y = x-base_a[c], y-base_b[c]
                residual = abs(x-y) / max(1., abs(x), abs(y))
                require(residual <= 1e-10, f"{key(a)} column {c}: incremental residual {residual}")
                relative = max(relative, residual)
        return cumulative, relative

    check(left_seed, right_seed)
    worst_cum = worst_inc = 0.0
    for a, b in zip(left, right):
        cumulative, incremental = check(a, b, left[0], right[0])
        worst_cum = max(worst_cum, cumulative)
        worst_inc = max(worst_inc, incremental)
    return dict(seed=dict(parent_analysis=next(row for row in parent if key(row)==(s,2)),
                          parent_pre=left_seed, restart_pre=right_seed),
                rows=len(left), terminal=right[-1], cumulative=worst_cum, incremental=worst_inc,
                max_remap=max(row[14] for row in (*left, *right, left_seed, right_seed)))


def check_run(parent, restart, plan):
    for name, expected in (("wall_epochs.log", plan["parent_epochs_sha256"]),
                           ("dbl.out", plan["parent_dbl_index_sha256"])):
        require(sha(parent/name) == expected, f"parent {name} changed from frozen plan")
    outcome = json.loads((restart/"outcome.json").read_text())
    require(outcome["exit_code"] == 0, "restart did not exit successfully")
    seed_dump = plan["seed_dump"]
    seed_file = f"data.{seed_dump:04d}.dbl"
    require(sha(parent/seed_file) == sha(restart/seed_file) == plan["seed_sha256"],
            "seed DBL differs from frozen bytes")
    p, r = (read_epochs(path/"wall_epochs.log") for path in (parent, restart))
    step = plan["switch_step"]
    before, after = plan["switch_frames"]
    switch_pre = [row for row in p if key(row) == (step, 0)]
    switch_post = [row for row in p if key(row) == (step, 1)]
    require(len(switch_pre) == len(switch_post) == 1 and before <= after
            and switch_pre[0][2] == before and switch_post[0][2] == after
            and switch_post[0][3] > 0, "frozen switch bracket differs")
    require(plan["seed_step"] != step, "seed lies on the switch step")
    side = "before" if plan["seed_step"] < step else "after"
    require(side == plan["switch_side"], "seed on wrong side of frozen switch")
    result = compare_rows(p, r, plan)

    def dump_rows(directory):
        rows = [row.split() for row in (directory/"dbl.out").read_text().splitlines() if row.strip()]
        require(all(len(row) >= 7 for row in rows) and
                all(int(a[0]) < int(b[0]) for a,b in zip(rows,rows[1:])),
                f"{directory}: malformed or reordered dump index")
        return rows

    p_dumps, r_dumps = (dump_rows(directory) for directory in (parent,restart))
    for rows in (p_dumps,r_dumps):
        boundary = [row for row in rows if int(row[0]) == seed_dump]
        require(len(boundary) == 1 and int(boundary[0][3]) == plan["seed_step"],
                "seed dump does not identify the frozen restored step")
        require(float(rows[-1][1]) == 46.0 and int(rows[-1][3]) == plan["terminal_step"],
                "terminal DBL time or step differs")
    intermediate = []
    parent_evolved, restart_evolved = (
        [row for row in rows if int(row[0]) > seed_dump] for rows in (p_dumps,r_dumps)
    )
    require(restart_evolved and len(parent_evolved) == len(restart_evolved),
            "evolved DBL inventory differs")
    for a,b in zip(parent_evolved,restart_evolved):
        require(a == b, f"evolved DBL metadata differs: {a[:4]} vs {b[:4]}")
        name = f"data.{int(a[0]):04d}.dbl"
        intermediate.append(dict(dump=name, parent=sha(parent/name), restart=sha(restart/name)))
    require(intermediate[-1]["parent"] == intermediate[-1]["restart"], "terminal DBL bytes differ")
    return dict(**result, outcome=outcome, dump_hashes=intermediate)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent",type=Path)
    parser.add_argument("restart",type=Path)
    parser.add_argument("plan",type=Path)
    args=parser.parse_args()
    plan=json.loads(args.plan.read_text())
    print(json.dumps(check_run(args.parent,args.restart,plan),indent=2))


if __name__ == "__main__":
    main()
