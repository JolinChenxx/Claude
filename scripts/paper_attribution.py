"""Paper Fig. 4: where the laser energy and the copper go, per run, and the outcome of each run beside the experiment.

    python scripts/paper_attribution.py [--runs it15 C1 S0=path/to/run ...] [--out results/PAPER_1228/fig3_attribution.pdf]

Only archived quantities (budget.csv written by the solver, camera metrics, shock track, VOF logs). A run without a full
budget shows the difference to the booked total hatched, as "not booked separately". Post-processing only.
"""
import argparse
import io
import json
import sys
import tarfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import paper_runs as pr
import paperstyle as ps

sys.path.insert(0, str(pr.REPO / "src"))
from lipsim.pipeline.metrics import decay_time  # noqa: E402

C = ps.COMP
TREF, TLATE = 300, 730                         # ns; registered reference frame and late frame
VOF = {k: pr.REPO / f"results/SPATTER_PLATEAU/data/{k}_L13_mC/{k}_L13_mC.tar.gz" for k in "XF"}
SP1_VOF = {
    "S4r": ("Coupling 0.00625 ns", "#1b7f5c"),
    "S5r": ("Coupling 0.003125 ns", "#b0632a"),
}


def crown(tar):
    with tarfile.open(tar) as f:
        txt = f.extractfile("crown.log").read().decode()
    L = np.genfromtxt(io.StringIO(txt), names=True, invalid_raise=False)
    return L[np.isfinite(L["t_ns"])]


def energy(run):
    """Cumulative energies in uJ on the experiment clock; None for what the archive does not hold."""
    full = "budget" in run
    b = pr.table(run["budget"]) if full else pr.table(run["energy"], run["key"])
    e = {"t": b.t_ns.to_numpy() - pr.OFF, **{k: b[c].to_numpy() * 1e6 for k, c in
         dict(inc="E_inc", gas="E_gas_abs", target="E_targ_abs", rad="E_rad", wall="E_wall").items()}}
    if full:
        e |= {"lost": b.E_esc.to_numpy() * 1e6, "kinetic": b.E_kinetic.to_numpy() * 1e6, "src": b.E_src.to_numpy() * 1e6,
              "internal": (b.E_internal - b.E_internal.iloc[0]).to_numpy() * 1e6}
        for name, a, parts in (("laser", e["inc"], ("target", "gas", "lost")),
                               ("gas", e["gas"] + e["src"], ("rad", "wall", "kinetic", "internal"))):
            gap = np.nanmax(np.abs(a - sum(e[p] for p in parts)))
            print(f"{run['key']}: {name} energy, largest unbooked difference {gap:.2e} uJ")
            if gap > 0.01 * np.nanmax(a):      # num: 1 % ledger limit of PREREG SYNC-1
                raise SystemExit(f"{run['key']}: the {name} ledger does not close to 1 %; show it, do not hide it")
    return e


def stack(ax, t, parts):
    y0 = np.zeros_like(t)
    for name, y in parts:
        hatch = dict(hatch="////", edgecolor="0.55", linewidth=0) if name == "unbooked" else dict(linewidth=0)
        ax.fill_between(t, y0, y0 + y, facecolor=C[name], rasterized=False, **hatch)
        y0 = y0 + y
        ax.plot(t, y0, color="w", lw=0.5)


def outcomes(run, em, ts, rs):
    out = dict.fromkeys(("shock", "sx", "sz", "ratio", "tau"), np.nan)
    if "shock" in run:
        s = pr.table(run["shock"]).dropna(subset=["R_axis_um"])
        if len(s) and s.t_ns.max() - pr.OFF >= ts:
            out["shock"] = float(np.interp(ts + pr.OFF, s.t_ns, s.R_axis_um))
    if "metrics" in run:
        m = pr.table(run["metrics"]).set_index("t_ns")
        if TREF in m.index:
            out["sx"], out["sz"] = np.sqrt(m.sigma_x2_um2[TREF]), np.sqrt(m.sigma_z2_um2[TREF])
            if TLATE in m.index:
                out["ratio"] = m.L[TLATE] / m.L[TREF]
                out["tau"] = decay_time(m.index, m.L)[0]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runs", nargs="+", default=pr.DEFAULT)
    ap.add_argument("--out", type=Path, default=pr.REPO / "results/PAPER_1228/fig3_attribution.pdf")
    ap.add_argument("--sp1", action="store_true", help="Use the SP-1 L12 archives and S4r droplet budget in panel d")
    a = ap.parse_args(argv)
    sp1 = a.sp1 or a.out.stem == "fig3_attribution_S4r"
    ps.apply()
    matplotlib.rcParams["hatch.linewidth"] = 0.4
    runs = pr.existing(a.runs, ("budget", "metrics", "shock"))
    if sp1:
        labels = {"S1": "Stepwise,\n0.05 ns", "S4r": "Stepwise,\n0.00625 ns", "S4W-lo": "0.00625 ns\njump, low α",
                  "S4W-hi": "0.00625 ns\njump, high α"}
        for run in runs:
            run["short"] = labels.get(run["key"], run["short"])
    ledger = [r for r in runs if "budget" in r or "energy" in r]
    W, H = 175.0, 174.0
    fig = plt.figure(figsize=(W * ps.MM, H * ps.MM))
    mm = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
    x0, xleg, gap = 14.0, 139.0, 3.0
    n = len(ledger); w = (xleg - 3 - x0 - (n - 1) * gap) / n; h = 33.0
    ys = [H - 9 - h, H - 9 - 2 * h - 5, H - 9 - 3 * h - 10]
    rows = {}
    tend = 800 - pr.OFF
    ymax = [0, 0]
    for i, r in enumerate(ledger):
        axs = rows[i] = [mm(x0 + i * (w + gap), y, w, h) for y in ys]
        e = energy(r); t = e["t"]; full = "lost" in e
        rest = ("lost", e["lost"]) if full else ("unbooked", e["inc"] - e["gas"] - e["target"])
        stack(axs[0], t, [("target", e["target"]), ("gas", e["gas"]), rest])
        axs[0].plot(t, e["inc"], color="k", lw=0.8)
        if full:
            stack(axs[1], t, [(k, e[k]) for k in ("rad", "wall", "kinetic", "internal")])
            axs[1].plot(t, e["gas"] + e["src"], color="k", lw=0.8)
        else:
            stack(axs[1], t, [("rad", e["rad"]), ("wall", e["wall"]), ("unbooked", e["gas"] - e["rad"] - e["wall"])])
            axs[1].plot(t, e["gas"], color="k", lw=0.8)
        ymax = [max(ymax[0], e["inc"].max()), max(ymax[1], e["gas"].max())]
        ax = axs[2]
        if full:
            b = pr.table(r["budget"]); q = lambda c: b[c].to_numpy() * 1e12
            for y, c, ls in ((q("M_Cu"), C["gas"], "-"), (q("M_pe"), C["pe"], "-"),
                             (q("M_src") - q("M_pe") + q("M_recondensed"), C["evap"], "-"), (q("M_recondensed"), C["recond"], "-")):
                ax.plot(t, y, color=c, lw=1.2, ls=ls)
        elif "gas_cu" in r:
            d = json.load(open(r["gas_cu"]))["rows"]
            ax.plot([v["t_snap_ns"] - pr.OFF for v in d], [v["cu_inventory_ng"] for v in d], ls="none", marker="o", ms=3, color=C["gas"])
        axs[0].set_title(r["label"] if n < 5 else r["short"], fontsize=6.5 if n < 5 else 6, pad=3)
        for j, ax in enumerate(axs):
            ax.set_xlim(0, tend); ax.set_xticks(np.arange(0, 800, 200 if n < 5 else 400))
            if j < 2:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel("Time (ns)", labelpad=1.5)
            if i:
                ax.set_yticklabels([])
    for i, axs in rows.items():
        axs[0].set_ylim(0, 1.06 * ymax[0]); axs[1].set_ylim(0, 1.1 * ymax[1]); axs[2].set_ylim(0, 1.8)
    for ax, s, lab in zip(rows[0], "abc", ("Laser energy (µJ)", "Gas energy (µJ)", "Copper mass (ng)")):
        ax.set_ylabel(lab); ps.panel_label(ax, s, x=-11 / w, y=1.0)
    allfull = all("budget" in r for r in ledger)
    P = lambda k, s: Patch(fc=C[k], ec="none", label=s)
    U = [] if allfull else [Patch(fc=C["unbooked"], ec="0.55", hatch="//////", lw=0, label="Not booked separately\n(remainder)")]
    K = lambda s: Line2D([], [], color="k", lw=0.8, label=s)
    ln = lambda k, s, **kw: Line2D([], [], color=C[k], lw=1.2, label=s, **kw)
    leg = [
        [K("Incident"), *U, P("lost", "Not absorbed"), P("gas", "Absorbed in gas"), P("target", "Absorbed in target")],
        [K("Supplied to gas"), *U, P("internal", "Internal energy gain"), P("kinetic", "Kinetic energy"),
         P("wall", "Heat to wall"), P("rad", "Radiated")],
        [ln("gas", "Copper in gas"), *([] if allfull else [Line2D([], [], color=C["gas"], marker="o", ms=3, ls="none", label="Copper in gas,\nsaved fields")]),
         ln("pe", "From phase explosion"), ln("evap", "From evaporation"), ln("recond", "Recondensed on target")]]
    for y, hd in zip(ys, leg):
        fig.legend(handles=hd, loc="center left", bbox_to_anchor=(xleg / W, (y + h / 2) / H), fontsize=6.2, handlelength=1.4,
                   labelspacing=0.55, borderaxespad=0)

    # (d) condensed copper of the separate models; the three descriptions overlap and are not added
    yb, hb = 10.0, 37.0
    axd = mm(x0, yb, 45, hb)
    if sp1:
        vof = [(k, pr.REPO / f"results/SP1_1225/{k}_L12_mC.tar.gz", label, color)
               for k, (label, color) in SP1_VOF.items()]
        dr = next((r for r in ledger if r["key"] == "S4r" and "budget" in r), None)
        if dr is None:
            ap.error("the SP-1 panel requires the S4r budget")
    else:
        vof = [(k, tar, f"Spatter, drive {k}", ps.COL[k]) for k, tar in VOF.items()]
        dr = next((r for r in ledger if "budget" in r), None)
    for k, tar, label, col in vof:
        L = crown(tar); t = L["t_ns"] - pr.OFF
        axd.plot(t, L["M_ej_ng"], color=col, lw=1.1); axd.plot(t, L["M_det_ng"], color=col, lw=1.0, ls=(0, (3, 1.5)))
        print(f"VOF {k}: last row {t[-1]:.0f} ns (experiment clock), "
              f"M_ej_ng={L['M_ej_ng'][-1]:g}, M_det_ng={L['M_det_ng'][-1]:g}")
    if dr:
        b = pr.table(dr["budget"])
        axd.plot(b.t_ns - pr.OFF, b.M_drop_airborne * 1e12, color="0.45", lw=1.1, ls=":")
        print(f"Droplets assumed in gas run: {dr['key']}")
    axd.set_xlim(0, tend)
    peak = max(np.nanmax(line.get_ydata()) for line in axd.lines)
    upper = 1.05 * peak if sp1 and peak > 18 else 18
    if sp1:
        upper = max(upper, 20.5)
    axd.set_ylim(0, upper); axd.set_yticks(np.arange(0, upper, 5)); axd.set_xlabel("Time (ns)", labelpad=1.5); axd.set_ylabel("Liquid copper (ng)")
    solid = [Line2D([], [], color="0.3", lw=1.1, label="Liquid above the original surface")] if sp1 else []
    axd.legend(handles=[*[Line2D([], [], color=color, lw=1.1, label=label) for _, _, label, color in vof],
                        *solid,
                        Line2D([], [], color="0.3", lw=1.0, ls=(0, (3, 1.5)), label="Detached part"),
                        Line2D([], [], color="0.45", lw=1.1, ls=":", label="Droplets assumed in gas run")],
               loc="upper left", fontsize=6, handlelength=1.8, labelspacing=0.3, borderaxespad=0.3)
    ps.panel_label(axd, "d", x=-11 / 45, y=1.0)

    # (e) outcomes beside the experiment
    em = pr.exp_metrics(); te, re_ = pr.exp_shock(); k = int(np.argmin(abs(te - TREF)))
    exp = {"shock": re_[k], "sx": np.sqrt(em.sigma_x2_um2[TREF]), "sz": np.sqrt(em.sigma_z2_um2[TREF]),
           "ratio": em.L[TLATE] / em.L[TREF], "tau": decay_time(em.index, em.L)[0]}
    res = [outcomes(r, em, te[k], re_[k]) for r in runs]
    tab = pd.DataFrame([exp] + res, index=["experiment"] + [r["key"] for r in runs]).rename(columns=dict(
        shock=f"shock_um_{te[k]:.0f}ns", sx="sigma_x_um_300ns", sz="sigma_z_um_300ns", ratio="L730_over_L300", tau="decay_ns_300_630"))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    tab.to_csv(a.out.with_name(a.out.stem + "_outcomes.csv"), float_format="%.4g"); print(tab.round(4).to_string())
    cols = [("shock", f"Shock radius\n{te[k]:.0f} ns (µm)", (400, 600), [450, 550]), ("sx", "Width σ$_x$\n300 ns (µm)", (100, 200), [120, 180]),
            ("sz", "Height σ$_z$\n300 ns (µm)", (100, 200), [120, 180]), ("ratio", "Brightness\n730/300 ns", (0.003, 0.5), [0.01, 0.1]),
            ("tau", "Decay time\n300–630 ns (ns)", (50, 350), [100, 300])]
    xe = 91.0; ge = 2.6; we = (W - 2 - xe - 4 * ge) / 5
    for j, (key, ttl, lim, tk) in enumerate(cols):
        ax = mm(xe + j * (we + ge), yb, we, hb - 6)
        ax.axvline(exp[key], color="k", lw=1.0)
        vals = [q[key] for q in res]
        if key == "ratio":
            ax.set_xscale("log")
        lo, hi = lim; fin = [v for v in vals if np.isfinite(v)]
        if fin and (min(fin) < lo or max(fin) > hi):
            lo, hi = min(lo, 0.8 * min(fin)), max(hi, 1.2 * max(fin))
        ax.set_xlim(lo, hi); ax.set_xticks(tk); ax.set_xticklabels([f"{v:g}" for v in tk]); ax.minorticks_off()
        for i, v in enumerate(vals):
            ax.axhline(i, color="0.9", lw=0.5, zorder=0)
            if np.isfinite(v):
                ax.plot([v], [i], "o", ms=4.2, mfc=C["gas"], mec="w", mew=0.6, zorder=4)
        ax.set_ylim(len(runs) - 0.4, -0.6); ax.set_yticks(range(len(runs)))
        ax.set_yticklabels([r["label"] if len(runs) < 5 else r["short"].replace("\n", " ") for r in runs] if j == 0 else [], fontsize=6)
        ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=6)
        ax.set_title(ttl, fontsize=6, pad=3)
        if j == 0:
            ps.panel_label(ax, "e", x=-25.5 / we, y=1.0 + 6 / (hb - 6) - 0.02)
    fig.legend(handles=[Line2D([], [], color="k", lw=1.0, label="Experiment"), Line2D([], [], color=C["gas"], marker="o", ms=4, ls="none", label="Model")],
               loc="upper right", bbox_to_anchor=((W - 2) / W, (yb + hb + 7.5) / H), ncol=2, fontsize=6.2, borderaxespad=0, handlelength=1.2)
    fig.savefig(a.out); fig.savefig(a.out.with_suffix(".png"), dpi=300); print("wrote", a.out)


if __name__ == "__main__":
    main()
