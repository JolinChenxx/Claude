"""Measure below-old-range flux fractions among archived RKL winner faces."""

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
                    for flux, accum, subset in zip(("Fenergy", "Fcu"), terms, selected):
                        value = float(face["area"]) * abs(float(face[flux]))
                        accum.append(value)
                        if below:
                            subset.append(value)
    totals = list(map(math.fsum, terms))
    below_totals = list(map(math.fsum, selected))
    return dict(
        winner_steps=len(owners), interval_ns=[min(times), max(times)],
        faces=len(faces), below_faces=below_faces, flux_order=["energy", "Cu"],
        absolute_area_weighted_totals=totals, below_totals=below_totals,
        below_fractions=[part / total if total else None
                         for part, total in zip(below_totals, totals)],
    )


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
