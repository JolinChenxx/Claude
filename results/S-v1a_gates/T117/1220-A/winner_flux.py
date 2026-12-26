"""Measure below-old-range flux fractions among archived RKL winner faces."""

import csv
import json
import math
import sys
from pathlib import Path


def fields(line):
    return dict(token.split("=", 1) for token in line.split() if "=" in token)


def old(rho, temperature):
    return float(rho) < 1e-5 or float(temperature) < 200.0


def summarize(directory):
    owners = set()
    faces = set()
    terms = [[], []]
    selected = [[], []]
    weighted = [[], []]
    weighted_selected = [[], []]
    with (directory / "source_ledger_0.csv").open(newline="") as stream:
        calls = {int(row["step"]): (float(row["t_ns"]), float(row["dt_s"]))
                 for row in csv.DictReader(stream)}
    times = []
    below_faces = 0
    for path in sorted(directory.glob("pluto.*.log")):
        winner = None
        with path.open(errors="replace") as stream:
            for line in stream:
                if "RKL rate audit step=" in line:
                    winner = fields(line)
                    step = int(winner["step"])
                    if step in owners:
                        raise ValueError(f"duplicate winner for step {step}")
                    time, dt = calls[step]
                    if time != float(winner["t"]) or not math.isfinite(dt) or dt <= 0:
                        raise ValueError(f"source clock mismatch for step {step}")
                    owners.add(step)
                    times.append(float(winner["t"]))
                elif "RKL rate audit face step=" in line:
                    face = fields(line)
                    if winner is None or face["step"] != winner["step"]:
                        raise ValueError(f"face without matching winner in {path}")
                    key = (face["step"], face["dir"], face["side"])
                    if key in faces:
                        raise ValueError(f"duplicate face {key}")
                    faces.add(key)
                    if face["wall"] == "1":
                        if float(face["Fenergy"]) or float(face["Fcu"]):
                            raise ValueError(f"nonzero audited wall flux {key}")
                        continue
                    below = old(winner["rho"], winner["T"]) or old(
                        face["neighbour_rho"], face["neighbour_T"]
                    )
                    below_faces += below
                    for flux, accum, subset, accum_dt, subset_dt in zip(
                        ("Fenergy", "Fcu"), terms, selected, weighted, weighted_selected
                    ):
                        value = float(face["area"]) * abs(float(face[flux]))
                        accum.append(value)
                        accum_dt.append(value * dt)
                        if below:
                            subset.append(value)
                            subset_dt.append(value * dt)
    if owners != calls.keys():
        raise ValueError("winner steps do not cover the source ledger")
    totals = list(map(math.fsum, terms))
    below_totals = list(map(math.fsum, selected))
    weighted_totals = list(map(math.fsum, weighted))
    weighted_below = list(map(math.fsum, weighted_selected))
    return dict(
        winner_steps=len(owners), interval_ns=[min(times), max(times)],
        faces=len(faces), below_faces=below_faces, flux_order=["energy", "Cu"],
        absolute_area_weighted_totals=totals, below_totals=below_totals,
        below_fractions=[part / total if total else None
                         for part, total in zip(below_totals, totals)],
        absolute_area_dt_weighted_totals=weighted_totals,
        below_area_dt_weighted_totals=weighted_below,
        below_area_dt_weighted_fractions=[part / total if total else None
                                         for part, total in zip(weighted_below, weighted_totals)],
    )


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
