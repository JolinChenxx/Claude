"""T120 quick-look: low-fluence it0 spatter-top H_any (F driven, X control) with the registered 130-440 ns OLS fits.
Descriptive only (L-1): the ~190 m/s low observation is an edge-height rate; no pass band. Rendering only."""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent)); import paperstyle as ps
R = Path(__file__).resolve().parents[1] / "results/T120/stage_B/mode_c_progress"
ps.apply(); fig, ax = plt.subplots(figsize=(ps.SINGLE * 1.25, 62 * ps.MM)); fig.subplots_adjust(left=0.13, bottom=0.17, right=0.98, top=0.9)
for run, sty in (("F_L11_mC", dict(color=ps.COL["F"], ls=":")), ("F_L12_mC", dict(color=ps.COL["F"], ls="--")),
                 ("X_L11_mC", dict(color=ps.COL["X"], ls=":")), ("X_L12_mC", dict(color=ps.COL["X"], ls="--"))):
    src = R.parent / "mode_c_terminal" / run / "crown.log"
    L = np.loadtxt(src if src.exists() else R / run / "crown.log", skiprows=1); t = L[:, 0] - ps.OFF; h = L[:, 2]
    ax.plot(t, h, lw=1.0, label=run.replace("_mC", "").replace("_", " ") + (" (control: zero face drive at it0)" if run[0] == "X" else ""), **sty)
    w = (t >= 130) & (t <= 440)
    if run[0] == "F" and w.sum() == 311:
        k, b = np.polyfit(t[w], h[w], 1)
        ax.plot([130, 440], [k * 130 + b, k * 440 + b], color="k", lw=0.6)
        ax.text(440, k * 440 + b, f" {1000 * k:.0f} m/s", fontsize=5.5, va="center")
ax.axvspan(130, 440, color="0.93", lw=0, zorder=0)
ax.set_xlim(0, 800); ax.set_ylim(0, 150); ax.set_xlabel("t (ns)"); ax.set_ylabel(r"$H_{\rm any}$ (µm)")
ax.set_title("Low fluence (42 J/cm²), Picard it0 (first, diagnostic), mode C", fontsize=6.5, loc="left")
ax.legend(loc="upper left", fontsize=5.3)
ax.text(0.99, 0.97, "experiment: ≈190 m/s edge-height rise\n(text value, no curve). H_any flickers when\nsmall fragments appear/vanish (registered, unsmoothed).", transform=ax.transAxes, ha="right", va="top", fontsize=5.3, color="0.3")
fig.savefig(R.parent.parent / "figs/low_it0_Hany.png", dpi=300); print("ok")
