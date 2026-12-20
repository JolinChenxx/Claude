"""Independent audit of Step 4 partition-fixture receipts and cursor records."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from struct import Struct
import csv
import json
import sys

from replay_exact import Call, audit_real, overlaps, read_rpl2, reconcile_reader, frozen_tail_regression

UNIT_SECONDS = 1e-9
TRIPLE = Struct("<ddd")
A = (0., 1., 3., 4., 6., 8.)
B = (0., .5, 1., 2., 5., 7., 7.5, 8.)
TAIL = (0., float.fromhex("0x1.fffffffffffffp-1"), 1.)


def partition(kind):
    if kind == "D":
        calls = []
        left = 0.
        for step in range(10):
            dt = 0.1 if step < 9 else 1.0-left
            right = left+dt
            calls.append(Call(step, left, right, dt))
            left = right
        return calls
    boundaries = {"A": A, "B": B, "T": TAIL, "W": (0., 1.)}[kind]
    return [Call(step, a, b, b-a) for step, (a, b) in enumerate(zip(boundaries, boundaries[1:]))]


def verify_case(directory, writer_kind, reader_kind, empty):
    case = f"{writer_kind}{reader_kind}_{empty}"
    writer, reader = partition(writer_kind), partition(reader_kind)
    span = (0., reader[-1].right)
    expected_walk = [(w, r, lo, hi) for w, r, lo, hi, _ in overlaps(writer, reader, *span)]
    views = {rank: defaultdict(list) for rank in range(2)}
    with (directory / f"{case}.csv").open(newline="") as stream:
        for tag, rank, *fields in csv.reader(stream):
            views[int(rank)][tag].append(fields)
    max_error = [0.] * 3
    for rank, view in views.items():
        owned = (rank*2, rank*2+2)
        calls, packets = read_rpl2(directory / f"lane_{case}_{rank}.bin", rank, 2, owned,
                                   span, UNIT_SECONDS, 73)
        if calls != writer:
            raise ValueError(f"wrong writer partition: {case}, rank {rank}")
        for q, rings in packets.items():
            expected = {}
            if rank == 0 and (len(writer) == 1 or q != 1) and not (empty and q+1 == len(writer)):
                expected = {0: (1.5+q, 3.+q, -2. if q%2 else 2.),
                            1: (2.25+q, 8.+q, 0.)}
            if rings != expected:
                raise ValueError(f"wrong writer packets: {case}, rank {rank}, record {q}")
        walk = [(int(w), int(r), Fraction(audit_real(lo)), Fraction(audit_real(hi)))
                for w, r, lo, hi in view["overlap"]]
        if walk != expected_walk:
            raise ValueError(f"wrong ordered coverage, including empty calls: {case}, rank {rank}")
        shares = []
        for w, r, ring, lo, hi, *amounts in view["share"]:
            w, r, ring = map(int, (w, r, ring))
            lo, hi = map(audit_real, (lo, hi))
            triple = tuple(map(audit_real, amounts))
            shares.append(((w, r, ring, Fraction(lo), Fraction(hi)), 3, triple))
            if (lo, hi) == (writer[w].left, writer[w].right):
                if TRIPLE.pack(*triple) != TRIPLE.pack(*packets[w][ring]):
                    raise ValueError("full packet copy is not bitwise")
        observed_calls = []
        for r, cursor, point in view["call"]:
            if int(r) != len(observed_calls):
                raise ValueError("unordered reader calls")
            observed_calls.append((reader[int(r)], int(cursor), audit_real(point), 0, False))
        receipts = [dict() for _ in reader]
        for r, ring, *amounts in view["receipt"]:
            r, ring = map(int, (r, ring))
            if not owned[0] <= ring < owned[1] or ring in receipts[r]:
                raise ValueError("duplicate or misplaced receipt")
            receipts[r][ring] = (3, tuple(map(audit_real, amounts)))
        if any(len(terms) != 2 for terms in receipts):
            raise ValueError("missing owned-ring receipt")
        errors = reconcile_reader(writer, packets, (observed_calls, shares, receipts),
                                  span, lambda _step, _ring: 3)
        max_error = [max(v, float(e)) for v, e in zip(max_error, errors)]
        if case == "WT_0" and rank == 0:
            last = [t[2][0] for t in shares if t[0][:3] == (0, 1, 0)]
            if len(last) != 1 or last[0] <= 0.0:
                raise ValueError("active final share vanished at the predecessor of 1")
    return {"case": case, "writer_calls": len(writer), "reader_calls": len(reader),
            "overlaps_per_lane": len(expected_walk), "max_share_residual": max_error}


def archived_clock(path):
    with path.open() as stream:
        records = [line.split() for line in stream if line.strip() and not line.startswith("#")]
    phases = [(int(row[0]), float(row[1])) for row in records if row[-1] == "1"]
    terminal = records[-1]
    if terminal[-1] != "2" or float(terminal[1]) != 46.:
        raise ValueError(f"archived clock lacks exact terminal boundary: {path}")
    rights = [t for _, t in phases[1:]] + [46.]
    return [Call(step, a, b, b-a) for (step, a), b in zip(phases, rights, strict=True)]


def verify_archived_tiling(directory):
    writer, reader = (
        archived_clock(directory / run / "wall_epochs.log")
        for run in ("diagnostic_writer_46", "matched_reader_46")
    )
    counts = {}
    for label, a, b in (("write_read", writer, reader), ("read_write", reader, writer)):
        count = 0
        covered = Fraction(0)
        for _, _, lo, hi, _ in overlaps(a, b, 0., 46.):
            covered += hi-lo
            count += 1
        if covered != 46:
            raise ValueError(f"archived {label} failed exact tiling")
        counts[label] = count
    return {"writer_calls": len(writer), "reader_calls": len(reader), "intersections": counts}


def main():
    folder, group = Path(sys.argv[1]), sys.argv[2]
    if group == "aligned":
        cases = [(w, r, e) for w, r in (("A", "A"), ("A", "B"), ("B", "A")) for e in (0, 1)]
    elif group == "rounding":
        cases = [(w, r, 0) for w, r in (("W", "D"), ("D", "W"), ("W", "T"))]
    else:
        raise ValueError(group)
    results = [verify_case(folder, *case) for case in cases]
    frozen, direct = frozen_tail_regression()
    result = dict(cases=results, frozen_1479_residual=frozen, direct_1479_residual=direct)
    if group == "rounding":
        result["archived_endpoint_regression"] = verify_archived_tiling(Path(sys.argv[3]))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
