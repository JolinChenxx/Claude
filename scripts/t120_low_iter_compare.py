"""T120 low fluence: H_any for it0 and it1 (L12; F driven, X face drive from each iterate's imposed pressure).
Registered 130-440 ns OLS slopes; experiment ~190 m/s edge-height rise (text value). Descriptive only (L-1). Rendering only."""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent)); import paperstyle as ps
S = Path(__file__).resolve().parents[1] / "results/T120/stage_B"
runs = [("it0 F L12", S / "mode_c_terminal/F_L12_mC/crown.log", dict(color=ps.COL["F"], ls=":")),
        ("it0 X L12 (zero face drive)", S / "mode_c_progress/X_L12_mC/crown.log", dict(color=ps.COL["X"], ls=":")),
        ("it1 F L12", S / "it1/mode_c/F_L12_mC/crown.log", dict(color=ps.COL["F"], ls="-")),
        ("it1 X L12", S / "it1/mode_c/X_L12_mC/crown.log", dict(color=ps.COL["X"], ls="-"))]
ps.apply(); fig, ax = plt.subplots(figsize=(ps.SINGLE * 1.3, 66 * ps.MM)); fig.subplots_adjust(left=0.12, bottom=0.16, right=0.98, top=0.9)
for lab, f, sty in runs:
    L = np.loadtxt(f, skiprows=1); t = L[:, 0] - ps.OFF; h = L[:, 2]
    w = (t >= 130) & (t <= 440)
    k = np.polyfit(t[w], h[w], 1)[0] * 1000 if w.sum() == 311 else np.nan
    ax.plot(t, h, lw=1.0, label=f"{lab}: {k:.0f} m/s" if np.isfinite(k) and h.max() > 0 else lab, **sty)
ax.axvspan(130, 440, color="0.93", lw=0, zorder=0)
ax.set_xlim(0, 800); ax.set_ylim(0, 150); ax.set_xlabel("t (ns)"); ax.set_ylabel(r"$H_{\rm any}$ (µm)")
ax.set_title("Low fluence, mode C L12: Picard it0 vs it1\n(registered 130–440 ns OLS rise in legend)", fontsize=6.5, loc="left")
ax.legend(loc="upper left", fontsize=6)
ax.text(0.99, 0.03, "experiment: ≈190 m/s edge-height rise (text value, no curve)", transform=ax.transAxes, ha="right", fontsize=6, color="0.3")
out = S.parent / "figs/low_it0_it1_Hany.png"; fig.savefig(out, dpi=300); print(out)
