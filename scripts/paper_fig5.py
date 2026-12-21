"""Paper Fig. 5: coupling diagnostics (rendering only; values read from the archived W2 budgets and VOF piece tables).

(a) leading-set area-mean signed (p - p_amb) and its running time integral (W2; differs from the clipped mode C load);
(b) heat: leading-set mean removal depth for K_up, S_lo, S_up (generous enthalpy) vs the V/A thickness proxy;
(c) Cu: cumulative S_lo capacity vs the it15 gas Cu inventory (capacity only, not transfer);
(d) detached pieces (pool = 0) of X_L13: volume-equivalent radius vs mean speed per frame (rings, labels not tracked).
Usage: python scripts/paper_fig5.py --out results/paper/fig5.pdf
"""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import paperstyle as ps

REPO = Path(__file__).resolve().parents[1]
W2 = REPO / "results/T114/w2"
RUNS = {"X_L13_mC": dict(color=ps.COL["X"], ls="-", lab="X L13"), "F_L11_mC": dict(color=ps.COL["F"], ls=":", lab="F L11")}


def load(run):
    d = json.load(open(W2 / run / "w2_budget.json"))
    t = np.array([r["t_snap_ns"] for r in d["rows"]]) - ps.OFF
    return d, t


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    ps.apply()
    fig, axs = plt.subplots(2, 2, figsize=(ps.DOUBLE, 112 * ps.MM))
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.09, top=0.94, wspace=0.5, hspace=0.45)
    (aA, aB), (aC, aD) = axs

    # (a) pressure difference and running impulse
    aA2 = aA.twinx()
    for run, st in RUNS.items():
        d, t = load(run)
        dp = np.array([r["lead_dp_Pa"] for r in d["rows"]], float)
        aA.plot(t, dp / 1e6, marker="o", ms=2.4, color=st["color"], ls=st["ls"], label=st["lab"])
        imp = np.concatenate([[0], np.cumsum(0.5 * (dp[1:] + dp[:-1]) * np.diff(t) * 1e-9)])
        aA2.plot(t, imp, color=st["color"], ls=st["ls"], lw=0.7, alpha=0.6)
        k = int(np.argmin(abs(t - 499.5)))
        aA2.annotate(f"{imp[k]:.3f} Pa·s", (t[k], imp[k]), fontsize=5.3, color=st["color"], xytext=(3, 3), textcoords="offset points")
    aA.axhline(0, color="0.6", lw=0.5)
    aA.set_xlabel("t (ns)"); aA.set_ylabel("leading-set ⟨p − p$_{amb}$⟩ (MPa)"); aA2.set_ylabel("running ∫⟨p − p$_{amb}$⟩dt (Pa·s)", color="0.4")
    aA.legend(loc="upper right"); ps.panel_label(aA, "a", x=-0.22)
    aA.set_title("signed mean over the changing leading set (W2);\nnot the clipped mode C load", fontsize=5.4, loc="left")

    # (b) removal depth vs V/A proxy
    for run, st in RUNS.items():
        d, t = load(run)
        for key, mk in (("K_up_gen", "v"), ("S_lo_gen", "o"), ("S_up_gen", "^")):
            y = np.array(d["histories"][key]["lead_depth_um"], float)
            aB.semilogy(t, np.maximum(y, 1e-5), marker=mk, ms=2.4, color=st["color"], ls=st["ls"], lw=0.8,
                        label=f"{st['lab']} {key.split('_')[0]}_{key.split('_')[1]}")
        va = d["decisions"]["E_screen"]["VA_min_um"]
        aB.axhline(va, color=st["color"], ls="--", lw=0.6)
        aB.text(790, va * (1.25 if run[0] == "F" else 0.62), f"{st['lab']} V/A {va:.3f} µm", fontsize=5, color=st["color"], ha="right")
    aB.set_xlabel("t (ns)"); aB.set_ylabel("leading-set removal depth (µm)"); aB.set_ylim(1e-4, 1); aB.set_xlim(60, 800)
    aB.legend(ncol=2, fontsize=4.8, loc="lower right"); ps.panel_label(aB, "b", x=-0.2)
    aB.set_title("cumulative from 80 ns; earlier heating and\nsingle fragments unresolved", fontsize=5.4, loc="left")

    # (c) Cu capacity vs gas inventory
    for run, st in RUNS.items():
        d, t = load(run)
        cap = np.array(d["histories"]["S_lo_gen"]["capacity_ng"], float)
        aC.plot(t, cap, marker="o", ms=2.4, color=st["color"], ls=st["ls"], label=f"{st['lab']} S_lo capacity")
    d, t = load("X_L13_mC")
    aC.plot(t, [r["cu_inventory_ng"] for r in d["rows"]], color="k", lw=1.0, label="it15 gas Cu inventory")
    aC.set_xlabel("t (ns)"); aC.set_ylabel("Cu mass (ng)"); aC.legend(loc="lower right")
    aC.set_title("S_lo capacity = upper bound on evaporation,\nnot the transferred mass", fontsize=5.4, loc="left")
    ps.panel_label(aC, "c", x=-0.2)

    # (d) detached-piece statistics
    P = REPO / "results/T114/trigger-c/vof/X_L13_mC"
    cm = plt.get_cmap("viridis")
    frames = [180, 240, 360, 530, 660]
    for i, k in enumerate(frames):
        f = P / f"pieces_{k:04d}.dat"
        if not f.exists():
            continue
        A = np.loadtxt(f, comments="#"); A = A[A[:, 7] == 0]
        if not len(A):
            continue
        sp = np.hypot(A[:, 4], A[:, 5])
        aD.scatter(A[:, 6], sp, s=5, color=cm(i / (len(frames) - 1)), label=f"{k - ps.OFF:.0f} ns (n = {len(A)})", lw=0)
    aD.set_xscale("log"); aD.set_xlabel("volume-equivalent radius a$_{eq}$ (µm)"); aD.set_ylabel("piece mean speed (m/s)")
    aD.legend(fontsize=5, loc="upper left", title="X L13, pool = 0", title_fontsize=5.2, borderaxespad=0.3); aD.set_xlim(0.04, 6); aD.set_ylim(-10, 420)
    aD.set_title("axisymmetric rings; unweighted;\nlabels not tracked between frames", fontsize=5.4, loc="left")
    ps.panel_label(aD, "d", x=-0.2)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
