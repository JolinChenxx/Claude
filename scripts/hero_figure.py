"""M2 hero figure: one-page physical-field summary of spatter / plume / shock coupling (rendering only).

Usage: python scripts/hero_figure.py --vof DIR [--vof-label X_L13_mC] [--t 210] --out fig.png
       [--curves "label=path/crown.log" ...] [--strip 150,210,330,500]

Data (no new physics, no fitted parameters):
  gas  : it15 native snapshots exported by T100 (results/T100/it15_snap_*.npz), one-way reference
         (the gas does not see the liquid). Experiment clock = solver - 28 ns.
  liquid: VOF mode C facets/pieces (z, r in um) at the nearest 10 ns frame.
  curves: crown.log H_um (H_any) against Fig. 4e1 (data/exp/paper/spatter_top_fig4e1.csv).
Panels: (a) mirrored field, left = log10 T with Cu mass-fraction contours, right = numerical schlieren |grad rho|
with velocity streamlines, shock proxy = outermost p/p_amb >= 1.3 per ray; (b) liquid detail with illustrative
reference gas pressure (shifted by D_P) and detached-drop velocities; (c) spatter top vs Fig. 4e1; (d) time strip; (e) coupling ledger.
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


def liquid(ax, vof, k, pfun=None, lw=1.2, color="#d9822b", drops=True, norm=None, cmap=None, arrows=False,
           zshift=0.0, vscale=0.02):
    segs = facets(vof / f"facets_{k:04d}.dat")
    lines = []
    for s in segs:
        for sgn in (1, -1):
            lines.append(np.c_[sgn * s[:, 1], s[:, 0]])
    if pfun is not None:
        # illustrative only: reference it15 absolute pressure at facet midpoints shifted by D_P into the gas
        # frame (z_P = z_V + D_P); segments with midpoint below the original face are left uncoloured
        sl, cv = [], []
        for L in lines:
            for a, b in zip(L[:-1], L[1:]):
                m = 0.5 * (a + b)
                if m[1] <= 0:
                    continue
                sl.append([a, b]); cv.append(pfun(m[1] + zshift, abs(m[0])))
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
                    ax.annotate("", xy=(sgn * (p[3] + p[5] * vscale), p[2] + p[4] * vscale), xytext=(sgn * p[3], p[2]),
                                arrowprops=dict(arrowstyle="-|>", color="w", lw=0.8, mutation_scale=7), zorder=6)
    return pc


def d_p(vof, k):
    """mode C gas-frame offset D_P (um) at the modeC.log sample nearest solver time k (ns)."""
    L = np.loadtxt(Path(vof) / "modeC.log", skiprows=1)
    return float(L[np.argmin(np.abs(L[:, 0] - k)), 1])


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
    axA.set_title(f"(a) Plume, shock wave and spatter at nominal t = {t:.0f} ns "
                  f"(gas {d['t_ns'] - OFF:.1f} ns, liquid {k - OFF:.0f} ns, experiment clock)", loc="left", fontsize=10)
    axA.text(-W * 0.5, -0.075 * Z, "gas temperature + Cu vapour", ha="center", va="top", fontsize=7.5, transform=axA.transData)
    axA.text(W * 0.5, -0.075 * Z, "schlieren (normalized |∇log ρ|) + gas flow", ha="center", va="top", fontsize=7.5, transform=axA.transData)
    axA.set_xlabel("x (µm)", labelpad=14); axA.set_ylabel("z (µm)")
    axA.text(-W + 12, Z - 22, "it15 gas (one-way reference)\nprescribed gas → liquid pressure;\nno VOF feedback to the gas shown",
             color="w", fontsize=7.0, va="top")
    axA.annotate("Cu-rich gas near old\ntable limit (≈200 K)", xy=(-12, 55), xytext=(-150, 120), color="w", fontsize=6.5,
                 arrowprops=dict(arrowstyle="-", color="w", lw=0.6))
    axA.text(W - 12, Z - 22, f"liquid: {a.vof_label}\nnative-coordinate overlay (D_P ≈ 5 µm offset not applied)",
             color="k", fontsize=7.0, ha="right", va="top",
             bbox=dict(fc="w", ec="none", alpha=0.7, pad=1.5))
    # zoom box
    ZZ = 70
    ZW = 0.5 * ZZ * (0.33 * 16) / (0.235 * 10.4)  # equal physical aspect in (b)
    axA.add_patch(Rectangle((-ZW, 0), 2 * ZW, ZZ, fill=False, ec="#ffd43b", lw=1.1, ls="-"))
    axA.text(ZW + 4, ZZ - 4, "(b)", color="#ffd43b", fontsize=8, va="top", weight="bold")
    # colourbars
    cax = axA.inset_axes([0.03, 0.40, 0.018, 0.28])
    cb = fig.colorbar(im1, cax=cax); cb.set_label("log10 T (K)", color="w", fontsize=7)
    cb.ax.tick_params(colors="w", labelsize=6)
    # legend for lines
    from matplotlib.lines import Line2D
    hand = [Line2D([], [], color="#3df5c3", ls="--", lw=1.4, label="shock proxy: outermost p ≥ 1.3 p_amb per ray"),
            Line2D([], [], color="#36b3ff", lw=1.0, label="Cu mass fraction 0.1 / 0.5 / 0.9"),
            Line2D([], [], color="#3fd0ff", lw=1.0, label="gas streamlines, cyan → magenta 0 → 4 km/s (saturates)"),
            Line2D([], [], color="#d9822b", lw=2, label="liquid Cu (VOF interface, drops)")]
    axA.legend(handles=hand, loc="upper right", bbox_to_anchor=(1.0, 0.885), fontsize=6.5, framealpha=0.8)

    # (b) zoom on the liquid with mode C pressure loading
    axB = fig.add_axes([0.60, 0.665, 0.33, 0.235])
    dd = snap(t + OFF)
    pf = RegularGridInterpolator((dd["z_um"], dd["r_um"]), dd["prs"], bounds_error=False, fill_value=None)
    DP = d_p(vof, k)
    pn = LogNorm(0.1, 1.0)
    axB.set_facecolor("#eef2f6")
    lcB = liquid(axB, vof, k, pfun=lambda zz, rr: float(pf([[zz, rr]])[0]), lw=2.4, norm=pn, cmap="plasma", arrows=True,
                 zshift=DP, vscale=0.04)
    axB.set_xlim(-ZW, ZW); axB.set_ylim(0, ZZ); axB.set_aspect("equal")
    # velocity key: 100 m/s
    axB.annotate("", xy=(ZW - 8, 8), xytext=(ZW - 8 - 100 * 0.04, 8),
                 arrowprops=dict(arrowstyle="-|>", color="k", lw=0.8, mutation_scale=7))
    axB.text(ZW - 9, 11, "100 m/s", fontsize=6.5, ha="right")
    axB.set_title(f"(b) Liquid detail with reference gas pressure (liquid {k - OFF:.0f} ns)", loc="left")
    axB.set_xlabel("x (µm)"); axB.set_ylabel("z (µm)")
    sm = matplotlib.cm.ScalarMappable(norm=pn, cmap="plasma")
    cb = fig.colorbar(sm, cax=fig.add_axes([0.94, 0.665, 0.008, 0.235])); cb.set_label("reference it15 p (MPa)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    axB.text(-ZW + 2, ZZ - 3, f"colour = absolute it15 p at facet midpoints shifted by D_P = {DP:.1f} µm into the gas frame;\n"
             "illustrative only, not the applied mode-C load\n"
             "discs = detached rings as equivalent spheres (radius ≥ 0.4 µm shown); arrows = mean velocity (no arrow clipped)",
             fontsize=6.3, color="k", va="top")

    # (c) height vs Fig. 4e1
    axC = fig.add_axes([0.60, 0.40, 0.345, 0.205])
    rows = [l for l in open(REPO / "data/exp/paper/spatter_top_fig4e1.csv") if l.strip() and not l.startswith("#")][1:]
    e = np.array([[float(v) for v in r.split(",")[:2]] for r in rows])
    axC.plot(e[:, 0], e[:, 1], "ks", ms=5, label="digitized Fig. 4e1 (±10 ns, ±5 µm)", zorder=5)
    cols = ["#1f77b4", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#ff7f0e"]
    for i, c in enumerate(a.curves):
        lab, path = c.split("=", 1)
        L = np.loadtxt(path, skiprows=1)
        axC.plot(L[:, 0] - OFF, L[:, 2], color=cols[i % len(cols)], lw=1.4, label=lab)
    axC.axvline(t, color="0.4", ls=":", lw=1)
    axC.set_xlim(0, 800); axC.set_ylim(0, 300); axC.grid(alpha=0.3)
    axC.set_xlabel("experiment time (ns)"); axC.set_ylabel("spatter top above surface (µm)")
    axC.set_title("(c) Spatter top H_any vs experiment (curves updated 21 Dec 07:00 UTC+8, no extrapolation)", loc="left")
    axC.legend(fontsize=6.3, loc="upper left", ncol=2)

    # (e) coupling ledger
    axE = fig.add_axes([0.60, 0.035, 0.39, 0.29])
    axE.axis("off")
    axE.set_title("(e) Mode C one-way pressure forcing and separate coupling diagnostics", loc="left")
    axE.text(0.0, 0.985, "W2 interval ≈ 108–528 ns solver time (≈ 80–500 ns experiment); W2 uses the archived L13 comparison",
             transform=axE.transAxes, fontsize=6.5, color="0.3", va="top")
    txt = a.ledger.replace("\\n", "\n") if a.ledger else ""
    boxes = [
        ("Plume → liquid: pressure", "Applied in all four VOF runs (mode C). X L13 leading-set\n"
         "excess-pressure impulse ≈ 0.054 Pa·s (W2 estimate).", "#2b8a3e", "-"),
        ("Plume → liquid: heat (diagnostic only)", "X L13 maximum mean removal depth 0.045 µm (S_up), below both V/A proxies\n"
         "(0.081 µm). Individual fragments and heating before 108 solver ns remain unresolved.", "#e8590c", "--"),
        ("Liquid → plume: Cu (capacity only)", "S_lo total capacity vs 1.53 ng plume Cu: X L13 0.51 ng (33 %), F L11 1.74 ng\n"
         "(114 %). Actual transfer unknown. W7 retained for future work.", "#1971c2", "--"),
        ("Liquid → plume: geometry (unscored)", "S-v1a X restart reached 90 ns. Changed-cut restart failed exact identity.\n"
         "H.2 registered, requalification pending. 800 ns pairs held. Not in these fields.", "#862e9c", "--"),
    ]
    for i, (hd, body, colr, ls) in enumerate(boxes):
        y = 0.90 - i * 0.23
        axE.add_patch(Rectangle((0.0, y - 0.19), 0.995, 0.2, transform=axE.transAxes, fc=colr, alpha=0.08,
                                ec=colr, lw=1.2, ls=ls))
        axE.text(0.012, y - 0.02, hd.replace(": ", ":\n").replace(" (", "\n("), transform=axE.transAxes, fontsize=8.3, weight="bold", color=colr, va="top")
        axE.text(0.225, y - 0.02, body, transform=axE.transAxes, fontsize=7.0, va="top")
    axE.text(0.995, -0.03, "solid frame: applied in the VOF runs shown · dashed frame: diagnostic / not coupled into the shown fields",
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
    fig.text(0.045, 0.315, "(d) Evolution at nominal experiment times (gas ≈ 0.5 ns earlier, VOF 2 ns later) · left: T and Cu vapour · "
             "right: schlieren · dashed: shock proxy", fontsize=8.5)

    fig.suptitle("ns-laser Cu ablation: spatter – plasma plume – shock wave (M2, mode C, 12-21)", fontsize=13, x=0.045, ha="left")
    fig.text(0.045, 0.945, "Gas: it15 one-way reference. Liquid: VOF mode C driven by the prescribed it15 pressure. "
             "Liquid minimum spacing: L11 0.25, L12 0.125, L13 0.0625 µm. Drop discs drawn with radius ≥ 0.4 µm.",
             fontsize=7.5, color="0.3")
    fig.savefig(a.out, dpi=200)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
