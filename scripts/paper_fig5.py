"""Coupling diagnostics for the supplement (rendering only; archived W2 budgets and VOF piece tables).

(a) mean signed p - p_amb over the leading liquid surface and (b) its running time integral; (c) removal depth for four
heat-flux estimates against the smallest thickness estimate; (d) evaporation capacity against the copper in the gas;
(e) detached pieces of drive X on the finest grid. Usage: python scripts/paper_fig5.py [--out ...]
"""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import paperstyle as ps

REPO = Path(__file__).resolve().parents[1]
W2 = REPO / "results/T114/w2"
RUNS = {"X_L13_mC": dict(color=ps.COL["X"], ls="-", lab="Drive X, 0.0625 µm cells"), "F_L11_mC": dict(color=ps.COL["F"], ls=":", lab="Drive F, 0.25 µm cells")}

FLUX = {"K_up_gen": ("v", "Kinetic, upper estimate"), "S_lo_gen": ("o", "Sheath, lower estimate"), "S_up_gen": ("^", "Sheath, upper estimate"),
        "S_up_norad_gen": ("D", "Sheath, upper, no radiation")}


def load(run):
    d = json.load(open(W2 / run / "w2_budget.json"))
    t = np.array([r["t_snap_ns"] for r in d["rows"]]) - ps.OFF
    return d, t


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(REPO / "results/PAPER_1228/figS_coupling.pdf")); a = ap.parse_args(argv)
    ps.apply()
    fig, axs = plt.subplots(2, 3, figsize=(ps.DOUBLE, 108 * ps.MM))
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.09, top=0.955, wspace=0.36, hspace=0.42)
    (aA, aI, aB), (aC, aD, aL) = axs; aL.axis("off")
    runs = {r: load(r) for r in RUNS}; line = lambda **k: Line2D([], [], **k)

    # (a) pressure difference and (b) its running time integral
    for run, st in RUNS.items():
        d, t = runs[run]; dp = np.array([r["lead_dp_Pa"] for r in d["rows"]], float)
        aA.plot(t, dp / 1e6, marker="o", ms=2.4, color=st["color"], ls=st["ls"], lw=0.9)
        aI.plot(t, np.concatenate([[0], np.cumsum(0.5 * (dp[1:] + dp[:-1]) * np.diff(t) * 1e-9)]), marker="o", ms=2.4,
                color=st["color"], ls=st["ls"], lw=0.9)
    aA.axhline(0, color="0.6", lw=0.5); aI.set_ylim(0, None)
    aA.set_ylabel("Mean overpressure (MPa)"); aI.set_ylabel("Integrated overpressure (Pa s)")
    aA.legend(handles=[line(color=st["color"], ls=st["ls"], marker="o", ms=2.4, label=st["lab"]) for st in RUNS.values()], loc="upper right")

    # (c) removal depth against the thickness estimate
    for run, st in RUNS.items():
        d, t = runs[run]
        for key, (mk, _) in FLUX.items():
            y = np.array(d["histories"][key]["lead_depth_um"], float); m = y > 0
            aB.semilogy(t[m], y[m], marker=mk, ms=2.4, color=st["color"], ls=st["ls"], lw=0.7)
        aB.plot(t, np.array([r["lead_VA_min_um"] for r in d["rows"]], float), color=st["color"], lw=2.0, alpha=0.3)
    aB.set_ylabel("Depth or thickness (µm)"); aB.set_ylim(3e-4, 0.5)

    # (d) evaporation capacity against the copper in the gas
    for run, st in RUNS.items():
        d, t = runs[run]
        aC.plot(t, np.array(d["histories"]["S_lo_gen"]["capacity_ng"], float), marker="o", ms=2.4, color=st["color"], ls=st["ls"], lw=0.9)
    d, t = runs["F_L11_mC"]
    aC.plot(t, [r["cu_inventory_ng"] for r in d["rows"]], color=ps.COMP["gas"], lw=1.1)
    aC.set_ylabel("Copper mass (ng)"); aC.set_ylim(0, 2.5)
    aC.legend(handles=[line(color=ps.COMP["gas"], label="Copper in gas"), line(color="0.4", marker="o", ms=2.4, label="If all heat evaporates copper")], loc="upper left")
    for ax in (aA, aI, aB, aC):
        ax.set_xlim(60, 780); ax.set_xlabel("Time (ns)", labelpad=1.5)

    # (e) detached pieces of drive X, finest grid
    P = REPO / "results/T114/trigger-c/vof/X_L13_mC"; cm = plt.get_cmap("viridis"); frames = [180, 240, 360, 530, 660]
    for i, k in enumerate(frames):
        A = np.loadtxt(P / f"pieces_{k:04d}.dat", comments="#"); A = A[A[:, 7] == 0]
        aD.scatter(A[:, 6], np.hypot(A[:, 4], A[:, 5]), s=6, color=cm(i / (len(frames) - 1) * 0.92), label=f"{k - ps.OFF:.0f} ns", lw=0)
    aD.set_xscale("log"); aD.set_xlim(0.04, 6); aD.set_ylim(0, 420)
    aD.set_xlabel("Volume-equivalent radius (µm)", labelpad=1.5); aD.set_ylabel("Speed of detached piece (m/s)")
    aD.legend(loc="upper left", handletextpad=0.2, labelspacing=0.3)
    aL.legend(handles=[line(color="0.4", marker=mk, ms=3, lw=0.7, label=lab) for mk, lab in FLUX.values()] + [line(color="0.4", lw=2, alpha=0.4, label="Smallest liquid thickness")],
              loc="upper left", title="Removal depth in panel c, by heat flux", title_fontsize=6.5, bbox_to_anchor=(-0.05, 1.0), labelspacing=0.6)
    for ax, s_ in zip((aA, aI, aB, aC, aD), "abcde"):
        ps.panel_label(ax, s_, x=-0.24, y=1.0)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
