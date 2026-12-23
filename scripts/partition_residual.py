"""Mass and energy that a run's budget.csv cannot account for, against the position of the ring wall relative to the MPI partition
(docs/E1_partition_note.md).

    python scripts/partition_residual.py <budget.csv> <grid.out> <crater.txt> [--ranks 16]
"""
import argparse

import numpy as np


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("budget")
    ap.add_argument("grid")
    ap.add_argument("crater")
    ap.add_argument("--ranks", type=int, default=16)
    a = ap.parse_args(argv)
    b = np.genfromtxt(a.budget, names=True, delimiter=",")
    t, d = b["t_ns"], lambda k: b[k] - b[k][0]
    cu = d("M_Cu") + b["M_Cu_wall_unplaced"] - b["M_src"]                      # M_src is net of condensation and contains the parcels
    air = d("M_total") - b["M_wall_refill"] + b["M_wall_unplaced"] - b["M_src"] - cu
    en = d("E_internal") + d("E_kinetic") - (b["E_gas_abs"] + b["E_src"] - b["E_rad"] - b["E_wall"] - b["E_bd_transfer"] + b["E_wall_refill"] - b["E_wall_unplaced"])
    rows = [x.split() for x in open(a.grid) if not x.startswith("#")]
    n = int(rows[0][0])
    edge = np.array([[float(x) for x in r[1:3]] for r in rows[1:n + 1]])
    r, dr = edge.mean(axis=1), np.diff(edge).ravel()
    first = np.cumsum([n // a.ranks + (k < n % a.ranks) for k in range(a.ranks)])[:-1]   # al_decompose.c: first cells of ranks 1, 2, ...
    cr = np.loadtxt(a.crater)

    def wall(s):   # init.c solid_w: ring R <= r < R + max(D, dr)
        D, R = np.interp(s, cr[:, 0], cr[:, 1]), np.interp(s, cr[:, 0], cr[:, 2])
        k = np.flatnonzero((r >= R) & (r < R + np.maximum(D, dr))) if D > 0 and R > 0 else []
        return (int(k[0]), int(k[-1])) if len(k) else None

    knots = np.arange(0, t[-1], 0.02)
    walls = [wall(s) for s in knots]
    cut = [0] + [i for i in range(1, len(knots)) if walls[i] != walls[i - 1]] + [len(knots)]
    print("first cell of each rank:", 0, *first)
    print("t from, to (ns) | wall cells | fluid cells between wall and partition: inner, outer | unaccounted Cu kg, air kg, energy J")
    for i, j in zip(cut, cut[1:]):
        w = walls[i]
        gaps = [[int(w[0] - f) for f in first if 0 <= w[0] - f < 4], [int(f - 1 - w[1]) for f in first if 0 <= f - 1 - w[1] < 4]] if w else ""
        t1 = knots[j] if j < len(knots) else t[-1]
        k0, k1 = np.searchsorted(t, knots[i]), min(np.searchsorted(t, t1), len(t) - 1)   # records just after the change of the wall
        print(f"{knots[i]:7.2f} {t1:7.2f} | {w} | {gaps} | {cu[k1] - cu[k0]:9.2e} {air[k1] - air[k0]:9.2e} {en[k1] - en[k0]:9.2e}")
    print(f"end: Cu {cu[-1]:.3e} kg = {cu[-1] / b['M_src'][-1]:.2e} of the net supply, air {air[-1]:.1e} kg, energy {en[-1]:.3e} J = {en[-1] / b['E_gas_abs'][-1]:.2e} of the light absorbed by the gas")


if __name__ == "__main__":
    main()
