"""Sum signed and gross gas-side book entries over completed owner logs."""

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np


FIELDS = (
    "gas_condensation_mass",
    "gas_condensation_energy",
    "gas_wall_energy",
    "gas_radiation_energy",
)


def collect(case):
    owners = []
    max_opposite_residual = 0.0
    paths = sorted(case.glob("source_ledger_*.csv"))
    for path in paths:
        with path.open() as stream:
            header = next(csv.reader(stream))
            fields = FIELDS + tuple(k.replace("gas_", "opposite_", 1) for k in FIELDS)
            values = np.loadtxt(
                stream, delimiter=",", usecols=[header.index(k) for k in fields], ndmin=2
            )
        gas, opposite = np.split(values, 2, axis=1)
        max_opposite_residual = max(max_opposite_residual, float(np.max(abs(gas + opposite))))
        owners.append(gas)
    if not owners or len({len(owner) for owner in owners}) != 1:
        raise ValueError(f"missing or inconsistent owner logs in {case}")
    return {
        "case": case.as_posix(),
        "ranks": len(owners),
        "owner_calls": sum(map(len, owners)),
        "max_opposite_residual": max_opposite_residual,
        "signed": {key: math.fsum(math.fsum(a[:, k]) for a in owners)
                   for k, key in enumerate(FIELDS)},
        "gross": {key: math.fsum(math.fsum(abs(a[:, k])) for a in owners)
                  for k, key in enumerate(FIELDS)},
    }


if __name__ == "__main__":
    print(json.dumps([collect(Path(path)) for path in sys.argv[1:]], indent=2))
