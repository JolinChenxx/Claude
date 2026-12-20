"""M2 hero figure: one-page physical-field summary of spatter / plume / shock coupling (rendering only).

Usage: python scripts/hero_figure.py --vof DIR [--vof-label X_L13_mC] [--t 210] --out fig.png
       [--curves "label=path/crown.log" ...] [--strip 150,210,330,500]

Data (no new physics, no fitted parameters):
  gas  : it15 native snapshots exported by T100 (results/T100/it15_snap_*.npz), one-way reference
         (the gas does not see the liquid). Experiment clock = solver - 28 ns.
  liquid: VOF mode C facets/pieces (z, r in um) at the nearest 10 ns frame.
  curves: crown.log H_um (H_any) against Fig. 4e1 (data/exp/paper/spatter_top_fig4e1.csv).
Panels: (a) mirrored field, left = log10 T with Cu mass-fraction contours, right = numerical schlieren |grad rho|
with velocity streamlines, shock front = p/p_amb = 1.3 contour; (b) liquid zoom with gas pressure loading the
free surface (mode C) and detached-drop velocities; (c) spatter top vs Fig. 4e1; (d) time strip; (e) coupling ledger.
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, ConnectionPatch
from matplotlib.colors import Normalize, LogNorm
from scipy.interpolate import RegularGridInterpolator

REPO = Path(__file__).resolve().parents[1]
OFF = 28.0
P_AMB = 0.101325  # MPa


def snap(t_solver):
    c = sorted((REPO / "results/T100").glob("it15_snap_*.npz"), key=lambda f: abs(int(f.stem.split("_")[-1]) - t_solver))
    return np.load(c[0])


def regrid(d, W, Z, h):
    r, z = d["r_um"], d["z_um"]
    xs = -W + (np.arange(int(2 * W / h)) + 0.5) * h
    zs = (np.arange(int(Z / h)) + 0.5) * h
    Zg, Xg = np.meshgrid(zs, xs, indexing="ij")
    pts = np.stack([Zg, np.abs(Xg)], -1)
    out = {}
    for k in ("rho", "prs", "T", "tr1", "vx1", "vx2"):
        f = RegularGridInterpolator((z, r), d[k], bounds_error=False, fill_value=None)
        out[k] = f(pts)
    out["vx1"] = out["vx1"] * np.sign(Xg)  # radial velocity -> signed x velocity on the mirrored plane
    return xs, zs, out


def facets(path):
    segs, cur = [], []
    for ln in Path(path).read_text().splitlines():
        if ln.strip():
            cur.append([float(v) for v in ln.split()])
        elif cur:
            segs.append(np.array(cur)); cur = []
    if cur:
        segs.append(np.array(cur))
    return segs  # each (n, 2) as (z, r)


def pieces(path):
    if not Path(path).exists():
        return np.zeros((0, 8))
    rows = [l.split() for l in Path(path).read_text().splitlines() if l.strip() and not l.startswith("#")]
    return np.array(rows, float) if rows else np.zeros((0, 8))  # label V z r uz ur a_eq pool


def liquid(ax, vof, k, pfun=None, lw=1.2, color="#d9822b", drops=True, norm=None, cmap=None, arrows=False):
    segs = facets(vof / f"facets_{k:04d}.dat")
    lines = []
    for s in segs:
        for sgn in (1, -1):
            lines.append(np.c_[sgn * s[:, 1], s[:, 0]])
    if pfun is not None:
        # colour each segment by the gas pressure applied to it (mode C loads the whole free surface)
        sl, cv = [], []
        for L in lines:
            for a, b in zip(L[:-1], L[1:]):
                sl.append([a, b]); m = 0.5 * (a + b); cv.append(pfun(m[1], abs(m[0])))
        ax.add_collection(LineCollection(sl, colors="k", linewidths=lw + 1.4, zorder=3))
        lc = LineCollection(sl, cmap=cmap, norm=norm, linewidths=lw, zorder=4)
        lc.set_array(np.array(cv)); ax.add_collection(lc)
    else:
        ax.add_collection(LineCollection(lines, colors="k", linewidths=lw + 0.8))
        ax.add_collection(LineCollection(lines, colors=color, linewidths=lw))
    pc = pieces(vof / f"pieces_{k:04d}.dat")
    if drops:
        for p in pc[pc[:, 7] == 0] if len(pc) else []:
            for sgn in (1, -1):
                ax.add_patch(Circle((sgn * p[3], p[2]), max(p[6], 0.4), fc=color, ec="k", lw=0.3, zorder=5))
                if arrows:
                    ax.annotate("", xy=(sgn * (p[3] + p[5] * 0.04), p[2] + p[4] * 0.04), xytext=(sgn * p[3], p[2]),
                                arrowprops=dict(arrowstyle="-|>", color="w", lw=0.8, mutation_scale=7), zorder=6)
    return pc


def shock_front(xs, zs, pr, thr=1.3):
    th = np.linspace(0.002, np.pi - 0.002, 721)
    h = min(np.diff(xs).mean(), np.diff(zs).mean())
    rr = np.arange(0, max(abs(xs).max(), zs.max()) * 1.5, h)
    f = RegularGridInterpolator((zs, xs), pr, bounds_error=False, fill_value=np.nan)
    R = np.full(th.size, np.nan)
    for i, t in enumerate(th):
        v = f(np.c_[rr * np.sin(t), rr * np.cos(t)])
        hit = np.nonzero(v >= thr)[0]
        if hit.size and np.isfinite(v[min(hit.max() + 1, v.size - 1)]):
            R[i] = rr[hit.max()]
    return th, R


def field_panel(ax, t_exp, W, Z, h, vof=None, k=None, stream=True, labels=True):
    d = snap(t_exp + OFF)
    xs, zs, f = regrid(d, W, Z, h)
    ext = [-W, W, 0, Z]
    left = xs < 0
    # left: temperature
    lT = np.log10(np.clip(f["T"], 200, None))
    TL = np.where(left[None, :], lT, np.nan)
    im1 = ax.imshow(TL, origin="lower", extent=ext, cmap="inferno", vmin=2.4, vmax=4.6, aspect="equal", interpolation="bilinear")
    # right: numerical schlieren
    gz, gx = np.gradient(np.log10(f["rho"]), h, h)
    S = np.hypot(gz, gx)
    S = np.exp(-S / (np.percentile(S, 98) + 1e-30) * 1.5)
    SR = np.where(~left[None, :], S, np.nan)
    ax.imshow(SR, origin="lower", extent=ext, cmap="Greys_r", vmin=0, vmax=1, aspect="equal", interpolation="bilinear")
    # Cu vapour boundary (left half)
    Xg, Zg = np.meshgrid(xs, zs)
    cu = np.where(left[None, :], f["tr1"], np.nan)
    cs = ax.contour(Xg, Zg, cu, levels=[0.1, 0.5, 0.9], colors=["#7fd8ff", "#36b3ff", "#0b72d9"], linewidths=[0.7, 1.0, 1.3])
    # shock front: outermost p/p_amb >= 1.3 along each ray from the irradiated spot (both halves)
    th, R = shock_front(xs, zs, f["prs"] / P_AMB)
    ax.plot(R * np.cos(th), R * np.sin(th), color="#3df5c3", lw=1.5, ls="--")
    if stream:
        sp = np.hypot(f["vx1"], f["vx2"])
        m = (~left[None, :]) & (sp > 0.03) & (f["prs"] / P_AMB > 1.02)
        U = np.ma.array(f["vx1"], mask=~m); V = np.ma.array(f["vx2"], mask=~m)
        ax.streamplot(xs, zs, U, V, density=1.3, color=np.ma.array(sp, mask=~m), cmap="cool", norm=Normalize(0, 4),
                      linewidth=0.6, arrowsize=0.6)
    if vof is not None:
        liquid(ax, vof, k, lw=1.0, drops=True)
    ax.set_xlim(-W, W); ax.set_ylim(0, Z)
    ax.axvline(0, color="w", lw=0.5, alpha=0.6)
    return d, im1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vof", required=True); ap.add_argument("--vof-label", default="X mode C")
    ap.add_argument("--t", type=float, default=210.0); ap.add_argument("--out", required=True)
    ap.add_argument("--curves", nargs="*", default=[]); ap.add_argument("--strip", default="150,210,330,500")
    ap.add_argument("--strip-vof", default=None, help="VOF dir for the strip (default --vof)")
    ap.add_argument("--ledger", default="")
    a = ap.parse_args(argv)
    vof = Path(a.vof); svof = Path(a.strip_vof) if a.strip_vof else vof
    t = a.t; k = int(round((t + OFF) / 10.0)) * 10

    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 9, "font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(16, 10.4), dpi=200, facecolor="white")
    axA = fig.add_axes([0.045, 0.40, 0.50, 0.50])
    W, Z = 460, 560
    d, im1 = field_panel(axA, t, W, Z, 2.0, vof, k)
    axA.set_title(f"(a) Plume, shock wave and spatter at t = {t:.0f} ns", loc="left", fontsize=10)
    axA.text(-W * 0.5, -0.075 * Z, "gas temperature + Cu vapour", ha="center", va="top", fontsize=7.5, transform=axA.transData)
    axA.text(W * 0.5, -0.075 * Z, "schlieren |∇ln ρ| + gas flow", ha="center", va="top", fontsize=7.5, transform=axA.transData)
    axA.set_xlabel("x (µm)", labelpad=14); axA.set_ylabel("z (µm)")
    axA.text(-W + 12, Z - 22, "it15 gas (one-way reference)", color="w", fontsize=7.5)
    axA.annotate("dense cold Cu core\n(T at old table floor, 200 K)", xy=(-12, 55), xytext=(-150, 120), color="w", fontsize=6.5,
                 arrowprops=dict(arrowstyle="-", color="w", lw=0.6))
    axA.text(W - 12, Z - 22, f"liquid: {a.vof_label}", color="k", fontsize=7.5, ha="right",
             bbox=dict(fc="w", ec="none", alpha=0.7, pad=1.5))
    # zoom box
    ZW, ZZ = 70, 95
    axA.add_patch(Rectangle((-ZW, 0), 2 * ZW, ZZ, fill=False, ec="#ffd43b", lw=1.1, ls="-"))
    axA.text(ZW + 4, ZZ - 4, "(b)", color="#ffd43b", fontsize=8, va="top", weight="bold")
    # colourbars
    cax = axA.inset_axes([0.03, 0.40, 0.018, 0.28])
    cb = fig.colorbar(im1, cax=cax); cb.set_label("log10 T (K)", color="w", fontsize=7)
    cb.ax.tick_params(colors="w", labelsize=6)
    # legend for lines
    from matplotlib.lines import Line2D
    hand = [Line2D([], [], color="#3df5c3", ls="--", lw=1.4, label="shock front (p = 1.3 p_amb)"),
            Line2D([], [], color="#36b3ff", lw=1.0, label="Cu mass fraction 0.1 / 0.5 / 0.9"),
            Line2D([], [], color="#3fd0ff", lw=1.0, label="gas streamlines (cyan → magenta: 0 → 4 km/s)"),
            Line2D([], [], color="#d9822b", lw=2, label="liquid Cu (VOF interface, drops)")]
    axA.legend(handles=hand, loc="upper right", bbox_to_anchor=(1.0, 0.93), fontsize=6.5, framealpha=0.8)

    # (b) zoom on the liquid with mode C pressure loading
    axB = fig.add_axes([0.60, 0.665, 0.33, 0.235])
    dd = snap(t + OFF)
    pf = RegularGridInterpolator((dd["z_um"], dd["r_um"]), dd["prs"], bounds_error=False, fill_value=None)
    xs = np.linspace(-ZW, ZW, 281); zs = np.linspace(0, ZZ, 191)
    Zg, Xg = np.meshgrid(zs, xs, indexing="ij")
    P = pf(np.stack([Zg, np.abs(Xg)], -1))
    pn = LogNorm(0.01, 20)
    axB.set_facecolor("#eef2f6")
    lcB = liquid(axB, vof, k, pfun=lambda zz, rr: float(pf([[zz, rr]])[0]), lw=2.4, norm=pn, cmap="plasma", arrows=True)
    axB.set_xlim(-ZW, ZW); axB.set_ylim(0, ZZ)
    axB.set_title("(b) Liquid zoom: plasma pressure loads the whole free surface (mode C)", loc="left")
    axB.set_xlabel("x (µm)"); axB.set_ylabel("z (µm)")
    sm = matplotlib.cm.ScalarMappable(norm=pn, cmap="plasma")
    cb = fig.colorbar(sm, cax=fig.add_axes([0.94, 0.665, 0.008, 0.235])); cb.set_label("gas pressure on liquid (MPa)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    axB.text(-ZW + 2, ZZ - 3, "interface colour = it15 gas pressure applied to the liquid surface\n"
             "copper discs = detached drops (equivalent radius), arrows ∝ drop velocity", fontsize=6.5, color="k", va="top")

    # (c) height vs Fig. 4e1
    axC = fig.add_axes([0.60, 0.40, 0.345, 0.205])
    rows = [l for l in open(REPO / "data/exp/paper/spatter_top_fig4e1.csv") if l.strip() and not l.startswith("#")][1:]
    e = np.array([[float(v) for v in r.split(",")[:2]] for r in rows])
    axC.plot(e[:, 0], e[:, 1], "ks", ms=5, label="experiment (Fig. 4e1)", zorder=5)
    cols = ["#1f77b4", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#ff7f0e"]
    for i, c in enumerate(a.curves):
        lab, path = c.split("=", 1)
        L = np.loadtxt(path, skiprows=1)
        axC.plot(L[:, 0] - OFF, L[:, 2], color=cols[i % len(cols)], lw=1.4, label=lab)
    axC.axvline(t, color="0.4", ls=":", lw=1)
    axC.set_xlim(0, 800); axC.set_ylim(0, 200); axC.grid(alpha=0.3)
    axC.set_xlabel("experiment time (ns)"); axC.set_ylabel("spatter top above surface (µm)")
    axC.set_title("(c) Spatter top: simulation vs experiment (Fig. 4e1)", loc="left"); axC.legend(fontsize=6.5, loc="upper left", ncol=2)

    # (e) coupling ledger
    axE = fig.add_axes([0.60, 0.035, 0.39, 0.29])
    axE.axis("off")
    axE.set_title("(e) Two-way coupling channels and their status in this result", loc="left")
    txt = a.ledger.replace("\\n", "\n") if a.ledger else ""
    boxes = [
        ("Plume → liquid: pressure", "it15 plasma pressure acts on the whole liquid surface (mode C).\n"
         "Included in all VOF runs shown. Leading-liquid impulse ≈ 0.054 Pa·s (X, 528 ns).", "#2b8a3e", "-"),
        ("Plume → liquid: heat", "W2 energy ledger, 108–528 ns: plasma heating cannot evaporate the leading\n"
         "liquid under any bound (K / S_lo / S_up) at L13. Before 108 ns unresolved.", "#e8590c", "-"),
        ("Liquid → plume: Cu vapour", "Evaporation capacity 0.51 ng (S_lo, X) ≈ 33 % of plume Cu (1.53 ng);\n"
         "F: 114 %. Channel retained (W7), not yet coupled into the gas solver.", "#1971c2", "--"),
        ("Liquid → plume: moving wall", "VOF surface as a moving PLUTO wall (S-v1a, engineering): X ran to 90 ns; a changed-cut\n"
         "restart failed the exact check (fix H.2 registered); 800 ns held. Not in these fields.", "#862e9c", "--"),
    ]
    for i, (hd, body, colr, ls) in enumerate(boxes):
        y = 0.92 - i * 0.235
        axE.add_patch(Rectangle((0.0, y - 0.19), 0.995, 0.2, transform=axE.transAxes, fc=colr, alpha=0.08,
                                ec=colr, lw=1.2, ls=ls))
        axE.text(0.012, y - 0.02, hd.replace(": ", ":\n"), transform=axE.transAxes, fontsize=8.3, weight="bold", color=colr, va="top")
        axE.text(0.225, y - 0.02, body, transform=axE.transAxes, fontsize=7.1, va="top")
    axE.text(0.995, -0.03, "solid frame: included in the shown result · dashed frame: quantified / in progress",
             transform=axE.transAxes, fontsize=6.5, ha="right", color="0.35")

    # (d) time strip
    ts = [float(v) for v in a.strip.split(",")]
    for i, tt in enumerate(ts):
        ax = fig.add_axes([0.045 + i * 0.128, 0.055, 0.122, 0.25])
        kk = int(round((tt + OFF) / 10.0)) * 10
        v = svof if (svof / f"facets_{kk:04d}.dat").exists() else None
        field_panel(ax, tt, 460, 700, 4.0, v, kk, stream=False)
        ax.set_title(f"{tt:.0f} ns" + ("" if v is not None else " (no liquid frame)"), fontsize=8)
        ax.set_xticks([-400, 0, 400]); ax.tick_params(labelsize=6)
        if i: ax.set_yticklabels([])
        else: ax.set_ylabel("z (µm)")
    fig.text(0.045, 0.315, "(d) Evolution, experiment clock (left: T and Cu vapour · right: schlieren · dashed: shock front)", fontsize=9)

    fig.suptitle("ns-laser Cu ablation: spatter – plasma plume – shock wave (M2, mode C, 12-21)", fontsize=13, x=0.045, ha="left")
    fig.savefig(a.out, dpi=200)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
