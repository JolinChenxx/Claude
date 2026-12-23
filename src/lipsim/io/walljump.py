"""Heat record of the floor temperature jump (walljump.bin, written by pluto/lip/lip_wall_io.c).

    python -m lipsim.io.walljump <run dir> [--after-ns 400]

prints the heat gas -> floor by support (target rings, exterior) and channel (molecular, other), against budget.csv E_wall."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

COLS = ("mol", "other", "mol_held", "other_held", "Tw", "Tg", "jump_over_delta", "speed_ratio", "intact")


def read(path: Path) -> dict:
    b = np.fromfile(path, "<f8")
    nc = int(b[0])
    rec = b[4 + 2 * nc:].reshape(-1, 3 + len(COLS) * nc)
    v = rec[:, 3:].reshape(len(rec), len(COLS), nc)
    return {"r": b[4:4 + nc], "dr": b[4 + nc:4 + 2 * nc], "r_support": b[2], "alpha": b[3], "t0": rec[:, 1], "t1": rec[:, 2],
            **{c: v[:, k] for k, c in enumerate(COLS)}}


def histories(w: dict) -> dict:
    """J per bin: {support: {channel: array}}; column sums, not absolute values."""
    ext = w["r"] > w["r_support"]
    return {s: {c: w[c][:, m].sum(axis=1) for c in COLS[:4]} for s, m in (("target", ~ext), ("exterior", ext))}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--after-ns", type=float, default=400.0)  # num (late window of the registration)
    a = ap.parse_args(argv)
    w = read(a.run / "walljump.bin")
    late = w["t0"] >= a.after_ns
    out = {"alpha": w["alpha"], "t_end_ns": w["t1"][-1]}
    for s, h in histories(w).items():
        out[s] = {c: {"total_uJ": v.sum() * 1e6, "after_uJ": v[late].sum() * 1e6} for c, v in h.items()}
    total = (w["mol"] + w["other"]).sum()
    e = np.genfromtxt(a.run / "budget.csv", names=True, delimiter=",")["E_wall"][-1]
    out |= {"sum_uJ": total * 1e6, "budget_E_wall_uJ": e * 1e6, "difference_over_absolute": (total - e) / np.abs(w["mol"] + w["other"]).sum()}
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
