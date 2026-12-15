"""F3-all: spatter top H(t) of every S-v0 member (scenario x grid) against Fig. 4e1, from crown.log files only.

    python scripts/spatter_f3_all.py --log "X 0.25 um=path/crown.log" --log "X 0.125 um=path/crown.log" ... --out F3_all.png

H is shown as the maximum over +-25 ns windows (sub-resolution drops flicker across the f = 0.5 threshold).
Times are on the experiment clock (solver - 28 ns). Label C: one-way, conditional on the it15 forcing; not fitted.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OFF = 28.0
REPO = Path(__file__).resolve().parents[1]


def envelope(t, h, half=25.0, step=2.0):
    tg = np.arange(t.min(), t.max() + 1e-9, step)
    return tg, np.array([h[(t > x - half) & (t <= x + half)].max() if ((t > x - half) & (t <= x + half)).any() else np.nan for x in tg])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", action="append", required=True, help="label=path/to/crown.log")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    d = pd.read_csv(REPO / "data/exp/paper/spatter_top_fig4e1.csv", comment="#")
    d = d[d.t_ns <= 640]
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    ax.errorbar(d.t_ns, d.h_um, xerr=10, yerr=5, fmt="ks", ms=4, capsize=2, label="Fig. 4e1 spatter top (exp.)", zorder=5)
    styles = {"X": "C0", "F": "C3"}
    for item in a.log:
        lab, path = item.split("=", 1)
        L = np.genfromtxt(path, names=True)
        t, h = envelope(L["t_ns"] - OFF, L["H_um"])
        col = styles.get(lab.strip()[0], "C2")
        ls = "-" if "0.125" in lab else "--" if "0.25" in lab else ":"
        ax.plot(t, h, color=col, ls=ls, lw=1.6, label=f"VOF highest liquid, {lab}")
    ax.set_xlabel("t (ns, experiment clock)"); ax.set_ylabel("spatter top above surface (µm)")
    ax.set_xlim(0, 740); ax.set_ylim(0, 300); ax.legend(fontsize=7, loc="upper left")
    ax.set_title("F3-all: spatter top, both pressure scenarios and both grids, vs Fig. 4e1 (not fitted)", fontsize=9)
    fig.text(0.995, 0.005, "[C] one-way, conditional on the it15 forcing; X = it15 input pressure, F = it15 feedback "
             "pressure | X pool; max over ±25 ns (drops near the grid scale flicker)", ha="right", va="bottom", fontsize=6, color="0.35")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(a.out, dpi=170)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
