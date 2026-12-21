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
    fig, axs = plt.subplots(2, 2, figsize=(ps.DOUBLE, 125 * ps.MM))
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.09, top=0.94, wspace=0.5, hspace=0.45)
    (aA, aB), (aC, aD) = axs

    TC = 499.493 - 0.0  # common comparison: gas 499.493 ns (solver 527.493), VOF 502 ns
    # (a) pressure difference (dots) and running integral (pale lines)
    aA2 = aA.twinx()
    for run, st in RUNS.items():
        d, t = load(run)
        dp = np.array([r["lead_dp_Pa"] for r in d["rows"]], float)
        aA.plot(t, dp / 1e6, marker="o", ms=2.4, color=st["color"], ls=st["ls"], lw=0.9)
        imp = np.concatenate([[0], np.cumsum(0.5 * (dp[1:] + dp[:-1]) * np.diff(t) * 1e-9)])
        aA2.plot(t, imp, color=st["color"], ls=st["ls"], lw=0.7, alpha=0.55)
        k = int(np.argmin(abs(t - TC)))
        aA2.annotate(f"{imp[k]:.4f} Pa·s", (t[k], imp[k]), fontsize=6, color=st["color"], xytext=(-6, -12 if run[0] == "F" else 5),
                     textcoords="offset points", ha="right")
    aA.axhline(0, color="0.6", lw=0.5)
    aA.set_xlabel("t (ns)"); aA.set_ylabel("leading-set ⟨p − p$_{amb}$⟩ (MPa)"); aA2.set_ylabel("running ∫⟨p − p$_{amb}$⟩dt (Pa·s)", color="0.4")
    from matplotlib.lines import Line2D
    aA.legend(handles=[Line2D([], [], color=ps.COL["X"], marker="o", ms=2.4, label="X L13"),
                       Line2D([], [], color=ps.COL["F"], marker="o", ms=2.4, ls=":", label="F L11"),
                       Line2D([], [], color="0.3", marker="o", ms=2.4, ls="none", label="⟨p − p$_{amb}$⟩ (left)"),
                       Line2D([], [], color="0.3", lw=0.7, alpha=0.55, label="running integral (right)")],
              loc="center right", fontsize=6)
    ps.panel_label(aA, "a", x=-0.22)
    aA.set_title("W2 signed mean over the changing leading set;\nnot the clipped mode C load", fontsize=6, loc="left")

    # (b) removal depth vs time-specific V/A proxies (generous 4.73 MJ/kg enthalpy for all branches)
    for run, st in RUNS.items():
        d, t = load(run)
        for key, mk in (("K_up_gen", "v"), ("S_lo_gen", "o"), ("S_up_gen", "^"), ("S_up_norad_gen", "D")):
            y = np.array(d["histories"][key]["lead_depth_um"], float); m = y > 0
            aB.semilogy(t[m], y[m], marker=mk, ms=2.2, color=st["color"], ls=st["ls"], lw=0.7,
                        label=f"{st['lab']} {key.replace('_gen', '')}")
        va = np.array([r["lead_VA_min_um"] for r in d["rows"]], float)
        aB.plot(t, va, color=st["color"], lw=1.6, alpha=0.3, label=f"{st['lab']} V/A proxy")
    aB.axvline(TC, color="0.5", lw=0.5, ls=":")
    aB.set_xlabel("t (ns)"); aB.set_ylabel("leading-set removal depth (µm)"); aB.set_ylim(3e-4, 30); aB.set_xlim(60, 800)
    aB.legend(ncol=2, fontsize=6, loc="upper center", handlelength=1.6, columnspacing=0.6)
    ps.panel_label(aB, "b", x=-0.2)
    aB.set_title("4.73 MJ/kg (generous); zero at the first sample omitted;\nearlier heating and single fragments unresolved", fontsize=6, loc="left")

    # (c) energy-limited Cu capacity vs each run's it15 gas inventory rows
    for run, st in RUNS.items():
        d, t = load(run)
        cap = np.array(d["histories"]["S_lo_gen"]["capacity_ng"], float)
        aC.plot(t, cap, marker="o", ms=2.4, color=st["color"], ls=st["ls"], label=f"{st['lab']} S_lo capacity")
        k = int(np.argmin(abs(t - TC))); inv = np.array([r["cu_inventory_ng"] for r in d["rows"]], float)
        aC.annotate(f"{cap[k]:.3f} ng = {100 * cap[k] / inv[k]:.0f}%", (t[k], cap[k]), fontsize=6, color=st["color"],
                    xytext=(-4, 8) if run[0] == "X" else (4, 6), textcoords="offset points", ha="right" if run[0] == "X" else "left")
    dF, tF = load("F_L11_mC")
    aC.plot(tF, [r["cu_inventory_ng"] for r in dF["rows"]], color="k", lw=1.0, label="it15 gas Cu inventory")
    aC.axvline(TC, color="0.5", lw=0.5, ls=":")
    aC.set_xlabel("t (ns)"); aC.set_ylabel("Cu mass (ng)"); aC.legend(loc="center right", fontsize=6)
    aC.set_title("energy-limited capacity = upper bound on evaporation,\nnot the transferred mass", fontsize=6, loc="left")
    ps.panel_label(aC, "c", x=-0.2)
    aA.axvline(TC, color="0.5", lw=0.5, ls=":")
    aA.text(TC, 0.25, " gas 499.5 /\n VOF 502 ns", fontsize=6, color="0.4", va="bottom")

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
    aD.set_xscale("log"); aD.set_xlabel("volume-equivalent radius a$_{eq}$ (µm)"); aD.set_ylabel("|piece-mean velocity| (m/s)")
    aD.legend(fontsize=6, loc="upper left", title="X L13, pool = 0", title_fontsize=6, borderaxespad=0.3); aD.set_xlim(0.04, 6); aD.set_ylim(-10, 420)
    aD.set_title("axisymmetric rings; one point per piece (unweighted);\nlabels not tracked between frames", fontsize=6, loc="left")
    ps.panel_label(aD, "d", x=-0.2)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
