"""Reduce frozen G-4 owner inventories over sampled time windows."""

import csv
import sys
from pathlib import Path

import numpy as np


def reduce_case(case):
    paths = sorted(case.glob("g_residence_*.csv"))
    owners = [np.loadtxt(path, delimiter=",", ndmin=2) for path in paths]
    keys = owners[0][:, :3]
    if any(not np.array_equal(owner[:, :3], keys) for owner in owners):
        raise ValueError(f"{case}: inconsistent owner time and region keys")
    data = np.column_stack((keys, np.sum([owner[:, 3:] for owner in owners], axis=0)))
    for region, label in enumerate(("floor", "adjacent_wall", "bulk")):
        rows = data[data[:, 2] == region]
        time = rows[:, 1]
        if np.any(np.diff(time) <= 0):
            raise ValueError(f"{case}: non-increasing sample time")
        denominator = rows[:, 3:6]
        numerator = rows[:, 6:9]
        for t, total, below in zip(time, denominator, numerator):
            for quantity, n, d in zip(("mass", "energy", "thin_emission"), below, total):
                yield str(case), label, t, quantity, n, d, n / d if d else ""


if __name__ == "__main__":
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(("case", "region", "t_ns", "quantity", "below_old", "total", "fraction"))
    for argument in sys.argv[1:]:
        output.writerows(reduce_case(Path(argument)))
