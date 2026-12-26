"""Paper Fig. 6: spatter height against the digitised Fig. 4e1 (rendering only; no smoothing).

    python scripts/paper_fig4.py [--set sp1] [--out results/PAPER_1228/fig5_spatter_height.pdf]

Set `it15`: drives X and F of the prescribed-source run. Set `sp1`: drives of the stepwise runs S4r and S5r (PREREG SP-1), every
archive present in results/SP1_1225; filled symbols mark the finest grid on which both members are complete.

(a) top of the liquid still connected to the pool (H_conn_um); (b) top of the detached liquid: H_um at the rows where it
exceeds H_conn_um (a detached piece below the connected top is not logged); (c) visible top of PREREG PLATEAU-1 (droplet
variant, 2.5 um pixel, all four registered coverages); (d) the PLATEAU-1 measures applied to H_um of every log.
Logs: L13 from results/SPATTER_PLATEAU (newest), L11/L12 from results/T104. Experiment clock = solver - 28 ns.
The table next to the figure also holds the S-v0 A1 measures (scripts/spatter_metrics.py).
"""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D

import paperstyle as ps
from paper_attribution import VOF, crown

REPO = Path(__file__).resolve().parents[1]
RUNS = {"X L11": "X_L11_mC", "X L12": "X_mC", "X L13": VOF["X"], "F L11": "F_L11_mC", "F L12": "F_mC_crashed", "F L13": VOF["F"]}
SP1 = REPO / "results/SP1_1225"
NAME = {"X": "Drive X", "F": "Drive F", "S4r": "Coupling 0.00625 ns", "S5r": "Coupling 0.003125 ns"}
SHORT = {"X": "X", "F": "F", "S4r": "0.00625 ns", "S5r": "0.003125 ns"}
COLOR = {"X": ps.COL["X"], "F": ps.COL["F"], "S4r": "#1b7f5c", "S5r": "#b0632a"}     # X/F blue and red stay reserved for the two it15 drives
CELL = {"L11": "0.25 µm", "L12": "0.125 µm", "L13": "0.0625 µm"}      # finest cell, PREREG S-v0 / T094


def log(src):
    if isinstance(src, Path):
        return crown(src)
    L = np.genfromtxt(REPO / f"results/T104/vof/{src}/crown.log", names=True, invalid_raise=False)
    return L[np.isfinite(L["t_ns"])]


def plateau1(t, h, te, he):
    """rise 130-446, RMSE 90-645, slope and mean 474-642 ns; NaN where the log does not cover the window."""
    r, w = (t >= 130) & (t <= 446), (t >= 474) & (t <= 642); s = (te >= 90) & (te <= 645)
    fit = lambda m: np.polyfit(t[m], h[m], 1)[0] * 1e3
    return (fit(r) if t.max() >= 446 else np.nan, np.sqrt(np.mean((np.interp(te[s], t, h) - he[s]) ** 2)) if t.max() >= 642 else np.nan,
            fit(w) if t.max() >= 642 else np.nan, h[w].mean() if t.max() >= 642 else np.nan)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=REPO / "results/PAPER_1228/fig5_spatter_height.pdf"); ap.add_argument("--set", choices=("it15", "sp1"), default="it15"); a = ap.parse_args(argv)
    sp1 = a.set == "sp1"
    runs = {f"{m} {lv}": SP1 / f"{m}_{lv}_mC.tar.gz" for m in ("S4r", "S5r") for lv in CELL if (SP1 / f"{m}_{lv}_mC.tar.gz").exists()} if sp1 else RUNS
    LSTY = dict(ps.LS)
    members = list(dict.fromkeys(k.split()[0] for k in runs)); levels = [lv for lv in CELL if any(k.endswith(lv) for k in runs)]
    if sp1:                                    # finest grid drawn solid, coarser ones broken
        LSTY.update(dict(zip(levels[::-1], ("-", "--", ":"))))
    ps.apply()
    te, he = np.loadtxt(REPO / "data/exp/paper/spatter_top_fig4e1_px.csv", delimiter=",", skiprows=3).T
    W, H = 175.0, 102.0
    fig = plt.figure(figsize=(W * ps.MM, H * ps.MM))
    mm = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
    w, h = 50.0, 47.0
    axA, axB, axC = (mm(13 + i * (w + 4.5), H - 5 - h, w, h) for i in range(3))
    met, end = {}, {}
    for lab, src in runs.items():
        sc, lv = lab.split(); L = log(src); t = L["t_ns"] - ps.OFF
        st = dict(color=COLOR[sc], ls=LSTY[lv], lw=1.1 if lv == levels[-1] else 0.8)
        axA.plot(t, L["H_conn_um"], **st)
        det = np.where(L["H_um"] > L["H_conn_um"], L["H_um"], np.nan)
        if sp1:                                # the record alternates between pieces: every 1 ns sample as a point
            top = lv == levels[-1]
            axB.plot(t, det, ls="none", marker="o", ms=0.9, mew=0, color=COLOR[sc] if top else tuple(1 - 0.45 * (1 - np.array(to_rgb(COLOR[sc])))), zorder=2 if top else 1)
        else:
            axB.plot(t, det, **st)
        met[lab] = plateau1(t, L["H_um"], te, he); end[lab] = t[-1]
        print(f"{lab}: log ends at {t[-1]:.0f} ns; " + ", ".join(f"{v:.1f}" for v in met[lab]))
    shade = lambda c, f: tuple(1 - f * (1 - np.array(to_rgb(c))))
    Q = {"0.05": 0.3, "0.1": 0.5, "0.25": 0.75, "0.5": 1.0}
    rows = [r for r in csv.DictReader(open((SP1 if sp1 else REPO / "results/SPATTER_PLATEAU") / "visible_top.csv")) if r["pixel_um"] == "2.5" and r["variant"] == "drops"]
    for sc in members:
        for q, f in Q.items():
            t, v = np.array([(float(r["t_exp_ns"]), float(r["H_vis_um"])) for r in rows if r["run"] == sc and r["q"] == q]).T
            axC.plot(t, v, color=shade(COLOR[sc], f), lw=0.9)
    for ax, ttl in zip((axA, axB, axC), ("Liquid connected to the pool", "Highest detached liquid", "Visible top")):
        ax.plot(te, he, **ps.exp_marker())
        ax.set(xlim=(0, 800), ylim=(0, 300)); ax.set_xlabel("Time (ns)", labelpad=1.5); ax.set_title(ttl, fontsize=6.8, pad=3)
        if ax is not axA:
            ax.set_yticklabels([])
    axA.set_ylabel("Height above the surface (µm)")
    line = lambda **k: Line2D([], [], **k)
    axA.legend(handles=[line(color="k", marker="s", ms=3.2, ls="none", label="Experiment"), *[line(color=COLOR[m], label=NAME[m]) for m in members]]
              + [line(color="0.35", ls=LSTY[k], label=f"{CELL[k]} cells") for k in levels],
               loc="upper left", ncol=1, handlelength=2.2, labelspacing=0.3)
    if sp1:
        axB.legend(handles=[line(color=str(c), marker="o", ms=2.4, mew=0, ls="none", label=f"{CELL[k]} cells") for k, c in zip(levels[-2:], ("0.7", "0.2"))],
                   loc="upper left", handletextpad=0.2)
    axC.legend(handles=[line(color=shade("k", 0.85 * f), label=f"{100 * float(q):.0f}%") for q, f in Q.items()], loc="upper left",
               title="Pixel coverage", title_fontsize=6.2, handlelength=1.6, labelspacing=0.3)
    for ax, s in zip((axA, axB, axC), "abc"):
        ps.panel_label(ax, s, x=(-11.5 if s == "a" else -2.5) / w, y=1.0)

    ex = (np.polyfit(te[(te >= 130) & (te <= 446)], he[(te >= 130) & (te <= 446)], 1)[0] * 1e3, None,
          np.polyfit(te[(te >= 474) & (te <= 642)], he[(te >= 474) & (te <= 642)], 1)[0] * 1e3, he[(te >= 474) & (te <= 642)].mean())
    print("experiment:", ex)
    names = ("Rise speed\n130–446 ns (m/s)", "RMS difference\n90–645 ns (µm)", "Late slope\n474–642 ns (m/s)", "Late mean height\n474–642 ns (µm)")
    done = [lv for lv in levels if all(end.get(f"{m} {lv}", 0) >= 800 - ps.OFF - 0.5 for m in members)]     # both complete to 800 ns solver time
    fine = done[-1] if done else None
    x0, g, hb = (31.0 if sp1 else 24.0), 4.0, 27.0; wb = (W - 3 - x0 - 3 * g) / 4
    if sp1:
        fig.text(17 / W, 35.5 / H, "Geometric top\n(liquid fraction > 0.5)", ha="center", fontsize=6.3)
    for j, nm in enumerate(names):
        ax = mm(x0 + j * (wb + g), 7.5, wb, hb)
        if ex[j] is not None:
            ax.axvline(ex[j], color="k", lw=0.9)
        vals = [m[j] for m in met.values()]
        lo, hi = min([v for v in vals if np.isfinite(v)] + [0]), max([v for v in vals if np.isfinite(v)] + [ex[j] or 0]); pad = 0.1 * (hi - lo)
        ax.set_xlim(lo - pad, hi + pad)
        for i, (lab, v) in enumerate(zip(met, vals)):
            sc, lv = lab.split(); ax.axhline(i, color="0.92", lw=0.5, zorder=0)
            if np.isfinite(v):
                ax.plot([v], [i], "o", ms=3.8, mec=COLOR[sc], mfc=COLOR[sc] if lv == fine else "w", mew=0.9, zorder=4)
        ax.set_ylim(len(met) - 0.4, -0.6); ax.set_yticks(range(len(met))); ax.tick_params(axis="y", length=0)
        ax.set_yticklabels([f"{SHORT[k.split()[0]]}, {CELL[k.split()[1]]}" for k in met] if j == 0 else [], fontsize=6)
        ax.set_title(nm, fontsize=6.3, pad=3)
        if j == 0:
            ps.panel_label(ax, "d", x=(1.5 - x0) / wb, y=1.06)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    from spatter_metrics import metrics
    import tempfile, tarfile
    with open(a.out.with_name(a.out.stem + "_metrics.csv"), "w") as f, tempfile.TemporaryDirectory() as tmp:
        f.write("run,rise_130_446_ms,rmse_90_645_um,slope_474_642_ms,mean_474_642_um,A1_rise_130_440_ms,A1_rmse_90_640_um,A1_slope_480_640_ms,A1_plateau_minus_160_um,log_end_exp_ns\n")
        f.write("experiment," + ",".join("" if v is None else f"{v:.1f}" for v in ex) + ",,,,,\n")
        for lab, src in runs.items():
            if isinstance(src, Path):
                with tarfile.open(src) as tf:
                    p = Path(tmp) / "crown.log"; p.write_bytes(tf.extractfile("crown.log").read())
            else:
                p = REPO / f"results/T104/vof/{src}/crown.log"
            m = metrics(p); full = m[4] >= 640
            A1 = [m[0] if m[4] >= 440 else np.nan] + [v if full else np.nan for v in m[1:4]]
            f.write(f"{lab}," + ",".join("" if np.isnan(v) else f"{v:.1f}" for v in [*met[lab], *A1]) + f",{m[4]:.0f}\n")
    fig.savefig(a.out); fig.savefig(a.out.with_suffix(".png"), dpi=300); print("wrote", a.out)


if __name__ == "__main__":
    main()
