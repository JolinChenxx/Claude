"""Reconcile recorded selected-cell receipts on the frozen T117 diagnostic."""

import csv
import json
import math
from collections import defaultdict
from fractions import Fraction

from amendment_h_match import ROOT, load_packets, receipts, sha


def compare_rank(rank, writer, reader, manifest, floor_by_step):
    name = f"replay_{rank}.bin"
    path = writer / name
    if sha(path) != manifest[name]["sha256"]:
        raise ValueError(f"seal mismatch: {path}")
    intervals = load_packets(path)
    audit = reader / f"source_cell_audit_{rank}.csv"
    groups = defaultdict(dict)
    commits = set()
    with audit.open(newline="") as stream:
        for row in csv.DictReader(stream):
            step = int(row["step"])
            if row["status"] == "commit":
                if step in commits:
                    raise ValueError(f"duplicate commit: {rank}, {step}")
                commits.add(step)
            elif row["status"] == "pending":
                ring = int(row["ig"])
                if int(row["jg"]) != 3 or ring in groups[step] or step in commits:
                    raise ValueError(f"unexpected receipt: {rank}, {step}, {ring}")
                volume = float(row["volume_m3"])
                groups[step][ring] = tuple(
                    float(row[field]) * volume
                    for field in ("packet_kg_m3", "packet_J_m3", "packet_pz_SI")
                )

    cursor = 0
    left = 0.0
    maxima = [0.0] * 3
    count = active = 0
    for call in receipts(reader, rank):
        step = int(call["step"])
        commits.remove(step)
        right = left + float(call["dt_s"])
        if not left < right <= intervals[-1][1]:
            raise ValueError(f"invalid reader interval: {rank}, {step}")
        selected = groups.pop(step, {})
        terms = {ring: [] for ring in selected}
        while cursor < len(intervals) and intervals[cursor][1] <= left:
            cursor += 1
        for index in range(cursor, len(intervals)):
            u, v, packets = intervals[index]
            if u >= right:
                break
            lo, hi = max(left, u), min(right, v)
            if lo >= hi:
                continue
            weight = (Fraction(hi) - Fraction(lo)) / (Fraction(v) - Fraction(u))
            for ring, *triple in packets:
                if ring in selected:
                    if floor_by_step[step][1][ring - 3]:
                        raise ValueError(f"selected active ring is covered: {step}, {ring}")
                    terms[ring].append(tuple(float(weight * Fraction(x)) for x in triple))
        for ring, observed in selected.items():
            count += 1
            active += bool(terms[ring])
            for q, actual in enumerate(observed):
                parts = [part[q] for part in terms[ring]]
                gross = math.fsum(map(abs, parts))
                residual = abs(math.fsum(parts) - actual)
                if residual > 1e-12 * gross:
                    raise ValueError(
                        f"selected receipt mismatch: rank={rank} step={step} ring={ring} "
                        f"component={q} observed={actual:.17g} expected={math.fsum(parts):.17g} "
                        f"gross={gross:.17g} absolute_error={residual:.17g}"
                    )
                maxima[q] = max(maxima[q], residual / gross if gross else 0.0)
        left = right
    if groups or commits:
        raise ValueError(f"unmatched audit records on rank {rank}")
    return dict(receipts=count, active=active, max_relative=maxima)


if __name__ == "__main__":
    from amendment_h_audit import audit_epochs

    reader = ROOT / "matched_reader_46"
    writer = ROOT / "diagnostic_writer_46"
    manifest = json.loads((ROOT / "sealed_diagnostic.json").read_text())["files"]
    _, epochs = audit_epochs(reader, terminal=True)
    result = {}
    for path in sorted(reader.glob("source_cell_audit_*.csv")):
        rank = int(path.stem.rsplit("_", 1)[1])
        result[rank] = compare_rank(rank, writer, reader, manifest, epochs)
    print(json.dumps(result, indent=2))
