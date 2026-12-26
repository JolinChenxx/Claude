"""T120 low-fluence summary figure (L-1 diagnostic sequence it0 -> it1 (alpha 1/2) -> it2 (alpha 1/4)). Rendering only.
(a) axial shock track (shock_track.py default) vs digitized Fig. 3d low; (b) H_any at L12 for F (driven) and X (imposed face drive)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent)); import paperstyle as ps
R = Path(__file__).resolve().parents[1]; S = R / "results/T120/stage_B"
IT = {"it0": dict(shock=S / "terminal_0320/shock_track.csv", F=S / "mode_c_terminal/F_L12_mC/crown.log", X=S / "mode_c_progress/X_L12_mC/crown.log", c="0.65"),
      "it1": dict(shock=S / "it1/observables/shock_track.csv", F=S / "it1/mode_c/F_L12_mC/crown.log", X=S / "it1/mode_c/X_L12_mC/crown.log", c="#e8590c"),
      "it2": dict(shock=S / "it2/a025/observables/shock_track.csv", F=S / "it2/a025/mode_c/F_L12_mC/crown.log", X=S / "it2/a025/mode_c/X_L12_mC/crown.log", c="#5f3dc4")}
RMSE = {"it0": 0.5748, "it1": 0.6369, "it2": 0.6297}
ps.apply()
fig, (aA, aB) = plt.subplots(1, 2, figsize=(ps.DOUBLE, 68 * ps.MM)); fig.subplots_adjust(left=0.07, right=0.98, bottom=0.15, top=0.86, wspace=0.25)
for it, d in IT.items():
    st = np.genfromtxt(d["shock"], delimiter=",", names=True)
    aA.plot(st["t_ns"] - ps.OFF, st["R_axis_um"], color=d["c"], lw=1.0, label=f"{it} (log-RMSE {RMSE[it]:.3f})")
sh = [l.strip().split(",") for l in open(R / "data/exp/curves/fig3d_shock.csv") if l.startswith("low")]
aA.plot([float(r[1]) for r in sh], [float(r[2]) for r in sh], label="Fig. 3d low (digitized)", **ps.exp_marker())
aA.set_xlim(0, 800); aA.set_ylim(0, 750); aA.set_xlabel("t (ns, experiment clock = solver − 28)"); aA.set_ylabel("shock radius on axis (µm)")
aA.legend(loc="lower right", fontsize=6); ps.panel_label(aA, "a", x=-0.14)
aA.set_title("axial shock track (near-axis p > 1.2 p$_{out}$); 22 low points", fontsize=6.5, loc="left")
for it, d in IT.items():
    for sc, ls in (("F", "-"), ("X", "--")):
        L = np.loadtxt(d[sc], skiprows=1); t = L[:, 0] - ps.OFF; h = L[:, 2]
        w = (t >= 130) & (t <= 440); k = np.polyfit(t[w], h[w], 1)[0] * 1000 if (w.sum() == 311 and h.max() > 0) else None
        lab = f"{it} {sc}" + (f": {k:.0f} m/s" if k else " (zero face drive)")
        aB.plot(t, h, color=d["c"], ls=ls, lw=1.0, label=lab)
aB.axvspan(130, 440, color="0.93", lw=0, zorder=0)
E = np.loadtxt(R / "data/exp/paper/spatter_top_fig4d1.csv", delimiter=",", skiprows=2)
we = (E[:, 0] >= 130) & (E[:, 0] <= 440); ke = np.polyfit(E[we, 0], E[we, 1], 1)[0] * 1000
aB.plot(E[:, 0], E[:, 1], label=f"Fig. 4d1, post hoc OLS {ke:.0f} m/s", **ps.exp_marker())
aB.set_xlim(0, 800); aB.set_ylim(0, 155); aB.set_xlabel("t (ns, experiment clock)"); aB.set_ylabel(r"$H_{\rm any}$, L12 (µm)")
aB.legend(loc="upper left", fontsize=6, ncol=2, columnspacing=0.8); ps.panel_label(aB, "b", x=-0.14)
aB.set_title("mode C spatter top; model OLS rise, 130–440 ns (L-1)", fontsize=6.5, loc="left")
aB.text(0.99, 0.30, "Fig. 4d1 digitised after the model\nresults (T121; ±10 ns, ±5 µm):\ndescriptive overlay, no registered\nscore. Text value ≈190 m/s.", transform=aB.transAxes, ha="right", va="top", fontsize=6, color="0.3")
fig.suptitle("Low fluence (42 J/cm², 0.32 mJ): L-1 diagnostic Picard sequence it0 → it1 (α = 1/2) → it2 (α = 1/4)", fontsize=7, x=0.07, ha="left")
out = R / "results/T120/figs/low_summary.png"; fig.savefig(out, dpi=300); fig.savefig(out.with_suffix(".pdf")); print(out)
