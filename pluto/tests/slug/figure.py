"""Figure of docs/SLUG_LOOP.md from results/SLUG_LOOP/slug_E.csv and slug_C.csv. python figure.py"""
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES = Path(__file__).resolve().parents[3] / "results/SLUG_LOOP"
BLUE, ORANGE, AQUA, INK, GREY = "#257de0", "#f47230", "#00b894", "#191919", "#8a8a8a"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": "#999999", "axes.labelcolor": INK, "text.color": INK, "xtick.color": "#555555",
                     "ytick.color": "#555555", "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#ececec", "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 7, "pdf.fonttype": 42, "lines.linewidth": 1.8})
fig, ax = plt.subplots(2, 5, figsize=(15.5, 6.4), constrained_layout=True)
heads = ("Slug displacement (µm)", "Slug speed (m/s)", "Gas pressure at the slug (MPa)", "Impulse per area (Pa·s)", "Energy per area (J/m²)")
names = {"E": "Gas expands (backing 0.1 MPa)", "C": "Gas is compressed (backing 42 MPa)"}
for r, c in enumerate("EC"):
    d = np.genfromtxt(RES / f"slug_{c}.csv", delimiter=",", names=True); t = d["t_ns"]; a = ax[r]; pts = dict(ls="", marker="o", ms=4.5, mfc="white", mew=1.2)
    for k, q, f in ((0, "x_%s_um", 1), (1, "v_%s_kms", 1e3)):
        a[k].plot(t, f * d[q % "oneway"], color=GREY, ls="--", lw=1.4, label="Fixed-wall pressure, no feedback")
        a[k].plot(t, f * d[q % "loop"], color=BLUE, label="Two-way loop")
        a[k].plot(t[::8], f * d[q % "reference"][::8], color=INK, **pts, label="Lagrangian reference")
    a[2].plot(t, d["p_fixed_wall_MPa"], color=GREY, ls="--", lw=1.4, label="Fixed wall")
    a[2].plot(t[1:] - 0.25, d["p_loop_MPa"][1:], color=BLUE, lw=1.0, label="Two-way loop (0.5 ns means)")
    a[2].plot(t[1:] - 0.25, d["p_reference_MPa"][1:], color=INK, lw=1.0, label="Lagrangian reference")
    a[2].set_ylim(0, None)
    # code units: kg/m3 um km/s = 1e-3 Pa s; MPa um = J/m2
    a[3].plot(t, 1e-3 * d["impulse_on_slug"], color=BLUE, label="Received from the gas")
    a[3].plot(t, 1e-3 * d["slug_momentum"], color=ORANGE, label="Slug momentum")
    a[3].plot(t, 1e-3 * d["backing_impulse"], color=AQUA, label="Given to the backing")
    a[3].plot(t[::8], 1e-3 * (d["slug_momentum"] + d["backing_impulse"])[::8], color=INK, **pts, label="Slug + backing")
    a[4].plot(t, d["gas_energy_loss"], color=BLUE, label="Lost by the gas")
    a[4].plot(t, d["slug_kinetic_energy"], color=ORANGE, label="Slug kinetic energy")
    a[4].plot(t, d["backing_work"], color=AQUA, label="Work on the backing")
    a[4].plot(t[::8], (d["slug_kinetic_energy"] + d["backing_work"])[::8], color=INK, **pts, label="Slug + backing")
    for k, x in enumerate(a):
        x.set_title(f"({'abcdefghij'[5 * r + k]}) {heads[k]}", loc="left", fontsize=8.5); x.set_xlabel("Time (ns)"); x.set_xlim(0, t[-1]); x.margins(y=0.08)
    a[0].set_ylabel(names[c], fontsize=9, fontweight="bold", labelpad=8)
for k in range(5): ax[0, k].legend(loc="best")
ax[0, 2].legend(loc="lower left")
fig.suptitle("Reduced verification problem: planar liquid copper slug (0.5 µm) coupled both ways to an ideal-gas column", fontsize=10.5, x=0.01, ha="left")
for e in ("png", "pdf"): fig.savefig(RES / f"slug_loop.{e}", dpi=200)
