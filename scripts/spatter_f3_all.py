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
        traw, hraw = L["t_ns"] - OFF, L["H_um"]
        t, h = envelope(traw, hraw)
        col = styles.get(lab.strip()[0], "C2")
        fine = "0.125" in lab
        ax.plot(traw, hraw, "o" if fine else "s", color=col, ms=1.4 if fine else 1.1, alpha=0.55, lw=0,
                label=f"raw 1 ns H_any, {lab}")
        ax.plot(t, h, color=col, ls="-" if fine else "--", lw=0.9, alpha=0.8, label=f"±25 ns max (visual guide), {lab}")
    ax.set_xlabel("t (ns, experiment clock)"); ax.set_ylabel("spatter top above surface (µm)")
    ax.set_xlim(0, 780); ax.set_ylim(0, 300); ax.legend(fontsize=6, loc="upper left", ncol=2)
    ax.set_title("F3-all: highest liquid H_any (raw 1 ns samples; lines = ±25 ns moving max, visual guide only)\n"
                 "vs Fig. 4e1, both pressure scenarios and both grids; one-way conditional calculation, not fitted", fontsize=8)
    fig.text(0.995, 0.005, "[C] one-way, conditional on the it15 forcing; X = it15 input pressure, F = it15 feedback "
             "pressure | X pool. Quantitative tests use the raw samples (scripts/spatter_metrics.py)", ha="right", va="bottom", fontsize=6, color="0.35")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(a.out, dpi=170)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
