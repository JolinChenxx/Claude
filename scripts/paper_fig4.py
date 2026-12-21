"""Paper Fig. 4 (a, b): spatter-top H_any vs digitized Fig. 4e1, and the registered metrics (rendering only).

Data (docs/PAPER_FIGURE_PLAN.md Fig. 4): L11/L12 from results/T104/vof, L13 from T114 trigger-c (F) and trigger-d (X);
metrics from results/T114/trigger-b/metrics.md (L11, L12) and trigger-d/metrics_X_L13.md (X L13). Experiment clock.
Usage: python scripts/paper_fig4.py --out results/paper/fig4ab.pdf
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import paperstyle as ps

REPO = Path(__file__).resolve().parents[1]
RUNS = {  # label: (crown.log, scenario, level)
    "X_L11": ("results/T104/vof/X_L11_mC/crown.log", "X", "L11"),
    "X_L12": ("results/T104/vof/X_mC/crown.log", "X", "L12"),
    "X_L13": ("results/T114/trigger-d/vof/X_L13_mC/crown.log", "X", "L13"),
    "F_L11": ("results/T104/vof/F_L11_mC/crown.log", "F", "L11"),
    "F_L12": ("results/T104/vof/F_mC_crashed/crown.log", "F", "L12"),
    "F_L13": ("results/T114/trigger-c/vof/F_L13_mC/crown.log", "F", "L13"),
}
# registered metrics (rise 130-440 m/s, RMSE 90-640 um, plateau slope 480-640 m/s, plateau residual um); None = window not covered
MET = {
    "X_L11": (79.0, 50.8, -15.4, -113.5), "X_L12": (170.7, 34.0, 99.7, -70.0), "X_L13": (183.6, 30.7, 154.9, -59.7),
    "F_L11": (439.3, 35.3, 343.9, 48.7), "F_L12": (None,) * 4, "F_L13": (None,) * 4,
}
EXP_RISE = (293.3, 344.0)  # digitized OLS 130-440 ns; published


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    ps.apply()
    fig = plt.figure(figsize=(ps.DOUBLE, 84 * ps.MM))
    axA = fig.add_axes([0.065, 0.30, 0.42, 0.62])
    rows = [l for l in open(REPO / "data/exp/paper/spatter_top_fig4e1.csv") if l.strip() and not l.startswith("#")][1:]
    e = np.array([[float(v) for v in r.split(",")[:2]] for r in rows]); e = e[e[:, 0] <= 800]
    for lab, (path, sc, lv) in RUNS.items():
        L = np.loadtxt(REPO / path, skiprows=1)
        axA.plot(L[:, 0] - ps.OFF, L[:, 2], color=ps.COL[sc], ls=ps.LS[lv], lw=0.6 if lv == "L11" else 1.0, label=f"{sc} {lv}")
    axA.plot(e[:, 0], e[:, 1], label="Fig. 4e1 (digitized)", **ps.exp_marker())
    axA.set_xlim(0, 800); axA.set_ylim(0, 300)
    axA.set_xlabel("t (ns)"); axA.set_ylabel(r"spatter top $H_{\rm any}$ (µm)")
    axA.legend(ncol=2, loc="upper left", handlelength=2.4, columnspacing=1.0)
    for x0, x1 in ((130, 440), (480, 640)):
        axA.axvspan(x0, x1, color="0.92", zorder=0, lw=0)
    axA.text(285, 4, "rise window", ha="center", fontsize=6, color="0.4")
    axA.text(560, 4, "plateau", ha="center", fontsize=6, color="0.4")
    ps.panel_label(axA, "a", x=-0.13, y=1.05)

    names = ["rise speed\n130–440 ns (m/s)", "RMSE\n90–640 ns (µm)", "plateau slope\n480–640 ns (m/s)", "plateau residual\n(µm)"]
    x0 = 0.56; w = 0.095; gap = 0.018
    for j, nm in enumerate(names):
        ax = fig.add_axes([x0 + j * (w + gap), 0.30, w, 0.55])
        for i, (lab, vals) in enumerate(MET.items()):
            sc, lv = lab.split("_")
            v = vals[j]
            y = i
            if v is None:
                ax.text(0.5, y, "n/a", transform=ax.get_yaxis_transform(), ha="center", va="center",
                        fontsize=6, color="0.55")
                continue
            ax.plot([v], [y], marker="o", ms=3.6, color=ps.COL[sc], mfc=ps.COL[sc] if lv == "L13" else "white", mew=0.9)
        if j == 0:
            for vexp, lsx in zip(EXP_RISE, ("-", ":")):
                ax.axvline(vexp, color="k", lw=0.8, ls=lsx)
            ax.text(EXP_RISE[0] - 6, -0.25, "293", fontsize=6, ha="right", va="center")
            ax.text(EXP_RISE[1] + 6, -0.25, "344", fontsize=6, ha="left", va="center")
        if j == 3:
            ax.axvline(0, color="0.5", lw=0.6)
        ax.set_ylim(len(MET) - 0.5, -0.6)
        vv = [v[j] for v in MET.values() if v[j] is not None] + (list(EXP_RISE) if j == 0 else [])
        pad = 0.12 * (max(vv) - min(vv)); ax.set_xlim(min(vv) - pad, max(vv) + pad)
        ax.set_yticks(range(len(MET)))
        ax.set_yticklabels([l.replace("_", " ") for l in MET] if j == 0 else [])
        ax.set_title(nm, fontsize=6, pad=3)
        ax.tick_params(axis="x", labelsize=5.8)
        if j == 0:
            ps.panel_label(ax, "b", x=-0.75, y=1.17)
    fig.text(0.065, 0.015,
             "Open symbols: L11/L12; filled: L13. n/a: the registered window is not covered (F L12 became unstable at 234 ns; the archived F L13 log ends at 344 ns).\n"
             "Vertical references apply only to the rise speed (digitised OLS 293.3 m/s, solid; published 344 m/s, dotted). RMSE uses the Fig. 4e1 heights;\n"
             "plateau residual = mean H$_{any}$ over 480–640 ns minus 160 µm. Late X heights remain grid-sensitive (L12 vs L13). H$_{any}$ = unsmoothed maximum height of\n"
             "f > 0.5 liquid incl. detached pieces; in X L11 it switches intermittently between height branches (not proof of breakup). Experiment clock = solver − 28 ns.",
             fontsize=6, color="0.3", va="bottom")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
