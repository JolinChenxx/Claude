"""Figure of PREREG PLATEAU-1: highest liquid and visible top (droplet variant, 2.5 um pixel) beside Fig. 4e1.
    python scripts/plot_visible_top.py X_crown.log F_crown.log"""
import csv, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[1]; O = R / "results/SPATTER_PLATEAU"
te, he = np.loadtxt(R / "data/exp/paper/spatter_top_fig4e1_px.csv", delimiter=",", skiprows=3).T
rows = [r for r in csv.DictReader(open(O / "visible_top.csv")) if r["pixel_um"] == "2.5" and r["variant"] == "drops"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42})
fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.7), sharey=True, layout="constrained")
STY = [("0.05", "#86b6ef"), ("0.1", "#5598e7"), ("0.25", "#256abf"), ("0.5", "#104281")]   # one hue, light to dark
for ax, run, log, name in zip(axs, "XF", sys.argv[1:3], ("(a) Drive X", "(b) Drive F")):
    L = np.genfromtxt(log, names=True, invalid_raise=False)
    ax.plot(L["t_ns"] - 28, L["H_um"], color="#898781", lw=1.6, ls=(0, (5, 2)), label="Highest liquid of any size")
    for q, c in STY:
        t, h = np.array([(float(r["t_exp_ns"]), float(r["H_vis_um"])) for r in rows if r["run"] == run and r["q"] == q]).T
        ax.plot(t, h, color=c, lw=2, label=f"Visible top, pixel coverage ≥ {100 * float(q):.0f}%")
    ax.plot(te, he, "s", color="#0b0b0b", ms=5.5, mec="white", mew=0.8, label="Experiment (Chen et al., Fig. 4e1)", zorder=5)
    ax.set(xlim=(0, 700), ylim=(0, 285), xlabel="Time (ns)"); ax.set_title(name, loc="left", fontsize=10)
    ax.grid(color="#e1e0d9", lw=0.6); ax.set_axisbelow(True); ax.spines[["top", "right"]].set_visible(False); ax.tick_params(length=0)
axs[0].set_ylabel("Height above the surface (µm)"); axs[0].legend(frameon=False, fontsize=8, loc="upper left")
for e in ("png", "pdf"): fig.savefig(O / f"visible_top.{e}", dpi=220)
