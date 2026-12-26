"""Overview figure v7 (rendering only; no new physics, no fitted parameter, no hand-drawn liquid).

python scripts/hero_v7.py --run X_L13_mC --out results/M2_1221/hero/hero_L13_v7.png
python scripts/hero_v7.py --set s4r --out results/PAPER_1228/fig6_composite_S4r.png      (paper Fig. 6: every panel from the stepwise run S4r:
  gas snapshots and shock track of results/SYNC_1223/S4r; target temperature, crater and 0.125 um liquid of results/SP1_1225)

Temperature (one scale for all phases)
  gas         : PLUTO it15; the extended-table continuation in results/T123/gas for (a, b); archived results/T100 for (d).
  z < 0       : solid and melt from the target model of the same it15 input (results/T091/fields_x_v2.npz, one 1-D column per
                ring), at the original depth. The VOF is isothermal, so ejected liquid (z > 0) carries no T: copper colour.
  gas frame   : z_gas = z + D_P (mode C). Cavity cells below the gas grid take the value of the first gas cell above;
                cells of the it15 ring wall take the nearest gas value.
Liquid: VOF f = 0.5 in (a, b). (c) is an illustrative 3-D reconstruction from that field (scripts/liquid3d.py: bridge, split).
Panel (d) shows gas only. All labels are actual snapshot times on the experiment clock.
"""
import argparse
import tarfile
import tempfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, LogNorm, Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import ConnectionPatch, Rectangle
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.ndimage import distance_transform_edt
import hero_figure as H
import liquid3d as L3

REPO = Path(__file__).resolve().parents[1]
OFF = 28.0
RM = 9.565   # um, melt radius of the VOF pool geometry (spatter/crown.c)
TM = 1357.77
NT = LogNorm(60, 4e4)
_c = ["#4b6fae", "#6a5aa8", "#93348f", "#c93a5e", "#ee6a35", "#fbae38", "#fdf3a8"]   # blue up to ambient (293 K), then warm
CM_T = LinearSegmentedColormap.from_list("coldhot", [(0, "#2c4a8c")] + list(zip(np.linspace(float(NT(293)), 1, 7), _c)))
CM_U = ListedColormap(plt.get_cmap("YlOrRd")(np.linspace(0.18, 1, 256)))
NU = Normalize(0, 300)
CU = "#c8763a"
CR = np.loadtxt(REPO / "results/T078/it15_setup/lip_tables/crater.txt")
TH = np.load(REPO / "results/T091/fields_x_v2.npz")
S4R = False


def use_s4r():
    global S4R, CR, TH, RM
    S4R = True; CR = np.loadtxt(REPO / "results/SP1_1225/S4r_crater.txt"); TH = np.load(REPO / "results/SP1_1225/S4r_target_fields.npz")
    RM = float(CR[:, 2].max())          # largest opening of the melt history that drives this liquid run


def gas_file(ts, arch=False):
    """(a, b): extended-table continuation if it has this time; (d) passes arch=True so that all its frames share one data set."""
    if S4R: return REPO / f"results/SYNC_1223/S4r/S4r_snap_{ts}.npz"
    n = f"it15_snap_{ts}.npz"
    for d in ([] if arch else ["results/T123/gas", "results/T123/gas/A2_provisional"]) + ["results/T100"]:
        if (REPO / d / n).exists(): return REPO / d / n
    raise FileNotFoundError(n)


def gas(ts, arch=False):
    d = np.load(gas_file(ts, arch))
    d = {k: d[k] for k in ("r_um", "z_um", "T", "rho", "prs", "tr1", "vx1", "vx2", "t_ns")}
    t = float(d["t_ns"])
    D = np.interp(t, CR[:, 0], CR[:, 1]); R = np.interp(t, CR[:, 0], CR[:, 2])
    w = (d["z_um"][:, None] < D) & (d["r_um"][None] >= R) & (d["r_um"][None] < R + max(D, 0.5))
    if w.any():
        ix = distance_transform_edt(w, return_distances=False, return_indices=True)
        for k in ("T", "rho", "prs", "tr1", "vx1", "vx2"):
            d[k] = d[k][tuple(ix)]
    return d


def sample(d, k, z, r, DP):
    """bilinear on the native grid; positions outside are clamped to the nearest cell centre."""
    zz = np.clip(z + DP, d["z_um"][0], d["z_um"][-1]); rr = np.clip(r, d["r_um"][0], d["r_um"][-1])
    v = np.log(d[k]) if k in ("T", "rho", "prs") else d[k]
    o = RGI((d["z_um"], d["r_um"]), v)(np.stack([zz, rr], -1))
    return np.exp(o) if k in ("T", "rho", "prs") else o


def T_target(z, r, ts):
    k = np.argmin(abs(TH["t_snap"] * 1e9 - ts))
    f = RGI((TH["r"] * 1e6, np.r_[0, TH["zc"] * 1e6]), np.c_[TH["T"][k][:, 0], TH["T"][k]], bounds_error=False, fill_value=293.15)
    return f(np.stack([r, np.clip(-z, 0, None)], -1))


def phase(F, z, r):
    """0 gas, 1 liquid, 2 solid on the VOF raster; outside it: condensed below the face, gas above."""
    h = F["z"][1] - F["z"][0]
    i = np.rint((z - F["z"][0]) / h).astype(int); j = np.rint((r - F["r"][0]) / h).astype(int)
    j = np.maximum(j, 0)
    ok = (i >= 0) & (i < F["f"].shape[0]) & (j < F["f"].shape[1])
    out = np.where(z < 0, 2, 0)
    ii, jj = np.where(ok, i, 0), np.where(ok, j, 0)
    v = np.where(F["solid"][ii, jj] > 0.5, 2, np.where(F["f"][ii, jj] > 0.5, 1, 0))
    return np.where(ok, v, out)


def full_T(d, F, xs, zs, DP):
    Z, X = np.meshgrid(zs, xs, indexing="ij"); R = np.abs(X)
    ph = np.where(Z < 0, 2, 0) if F is None else phase(F, Z, R)
    T = np.where(ph == 0, sample(d, "T", Z, R, DP), T_target(Z, R, float(d["t_ns"]) if F is None else F["k"]))
    T = np.where((ph == 1) & (Z > 0), np.nan, T)
    return X, Z, R, ph, T


def plume(ax, d, F, DP, W, z0, z1, h, stream):
    xs = np.arange(-W + h / 2, W, h); zs = np.arange(z0 + h / 2, z1, h); ext = [-W, W, z0, z1]
    X, Z, R, ph, T = full_T(d, F, xs, zs, DP)
    left = X < 0
    ax.imshow(np.where(left | (Z < 0), T, np.nan), origin="lower", extent=ext, cmap=CM_T, norm=NT, interpolation="bilinear")
    lq = np.zeros(ph.shape + (4,)); lq[..., :3] = matplotlib.colors.to_rgb(CU); lq[..., 3] = (ph == 1) & (Z > 0)
    ax.imshow(lq, origin="lower", extent=ext, interpolation="nearest", zorder=2.5)
    rho = sample(d, "rho", Z, R, DP)
    gz, gx = np.gradient(np.log10(rho), h, h); S = np.hypot(gz, gx)
    S = np.exp(-1.5 * S / np.percentile(S[Z > 0], 98))
    ax.imshow(np.where(~left & (Z >= 0), S, np.nan), origin="lower", extent=ext, cmap="Greys_r", vmin=-0.1, vmax=1, interpolation="bilinear")
    up = zs > 0
    cu = np.where(left, sample(d, "tr1", Z, R, DP), np.nan)
    ax.contour(xs, zs[up], cu[up], levels=[0.5], colors="w", linewidths=0.9)
    p = sample(d, "prs", Z, R, DP) / H.P_AMB
    th, Rs = H.shock_front(xs, zs[up], p[up])
    m = (Rs * np.sin(np.pi / 2 - abs(np.pi / 2 - th)) >= 0)
    ax.plot((Rs * np.cos(th))[m], (Rs * np.sin(th))[m], color="#12b886", lw=1.6, ls="--")
    if stream:
        u = sample(d, "vx1", Z, R, DP) * np.sign(X); v = sample(d, "vx2", Z, R, DP); sp = np.hypot(u, v)
        bad = left | (Z < 0) | (sp < 0.03) | (p < 1.02)
        ax.streamplot(xs, zs[up], np.ma.array(u, mask=bad)[up], np.ma.array(v, mask=bad)[up], density=1.0, color="#1c7ed6", linewidth=0.7, arrowsize=0.7)
    ax.axhline(0, color="k", lw=0.8); ax.axvline(0, color="w", lw=0.6)
    ax.set_xlim(-W, W); ax.set_ylim(z0, z1); ax.set_aspect("equal")


def zoom(ax, d, F, DP, W, z0, z1, h=0.1):
    xs = np.arange(-W + h / 2, W, h); zs = np.arange(z0 + h / 2, z1, h); ext = [-W, W, z0, z1]
    X, Z, R, ph, T = full_T(d, F, xs, zs, DP); left = X < 0
    ax.imshow(np.where(left, T, np.nan), origin="lower", extent=ext, cmap=CM_T, norm=NT)
    # right half: gas pressure, liquid speed, grey solid
    p = sample(d, "prs", Z, R, DP)
    pc = ListedColormap(plt.get_cmap("BuPu")(np.linspace(0, 0.75, 256)))
    ax.imshow(np.where(~left & (ph == 0), p, np.nan), origin="lower", extent=ext, cmap=pc, norm=LogNorm(0.03, 3))
    ax.contourf(xs, zs, np.where(left, 0, ph == 2), levels=[0.5, 1.5], colors=["#b4b7bd"])
    hh = F["z"][1] - F["z"][0]
    f = np.where(F["solid"] > 0.5, 0, F["f"])
    spd = np.hypot(F["uz"], F["ur"])
    e2 = lambda s: [0, s * (F["r"][-1] + hh / 2), F["z"][0] - hh / 2, F["z"][-1] + hh / 2]
    rg = CM_U(NU(spd)); rg[..., 3] = np.clip(f, 0, 1)
    ax.imshow(rg, origin="lower", extent=e2(1), zorder=3)
    c = np.zeros(f.shape + (4,)); c[..., :3] = matplotlib.colors.to_rgb(CU); c[..., 3] = np.clip(f, 0, 1) * (F["z"][:, None] > 0)
    ax.imshow(c[:, ::-1], origin="lower", extent=[-(F["r"][-1] + hh / 2), 0, *e2(1)[2:]], zorder=3)
    for s in (1, -1):
        ax.contour(s * F["r"], F["z"], f, levels=[0.5], colors="#401500", linewidths=0.6, zorder=4)
    # melting isotherm of the target model
    ax.contour(xs, zs[zs < 0], np.where(left & (ph > 0), T, np.nan)[zs < 0], levels=[TM], colors="w", linewidths=1.0, linestyles="--", zorder=5)
    q = 14; sl = (slice(None, None, q),) * 2
    Rg, Zg = np.meshgrid(F["r"], F["z"]); m = (f[sl] > 0.6) & (Zg[sl] < z1) & (Rg[sl] < W)
    xt, zt_ = Rg[sl] + F["ur"][sl] / 45, Zg[sl] + F["uz"][sl] / 45
    m &= (xt > 0) & (xt < W) & (zt_ < z1) & (zt_ > z0)
    ax.quiver(Rg[sl][m], Zg[sl][m], F["ur"][sl][m], F["uz"][sl][m], color="#0b5d4b", scale=45, scale_units="xy", angles="xy", width=0.0028, zorder=6)
    ax.axvline(0, color="k", lw=0.5); ax.set_xlim(-W, W); ax.set_ylim(z0, z1); ax.set_aspect("equal")
    return pc


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--run", default="X_L13_mC"); ap.add_argument("--out", required=True)
    ap.add_argument("--times", default="180,230,330"); ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--set", choices=("it15", "s4r"), default="it15"); a = ap.parse_args()
    dirs = [REPO / "results/T123/vof" / a.run, REPO / "results/T114/trigger-d/vof" / a.run, REPO / "results/T114/trigger-c/vof" / a.run]
    if a.set == "s4r":
        use_s4r(); a.run = "S4r_L12_mC"; tmp = tempfile.TemporaryDirectory()
        with tarfile.open(REPO / f"results/SP1_1225/{a.run}.tar.gz") as t:
            for n in t.getnames():
                if Path(n).name in ("crown.log", "modeC.log"): (Path(tmp.name) / Path(n).name).write_bytes(t.extractfile(n).read())
        dirs = [REPO / f"results/SP1_1225/{a.run}_fields", Path(tmp.name)]
    def load(f):
        """restore the solid below the face outside the melt radius: raster interpolation leaves a few false liquid samples there."""
        F = H.load_field(f); bad = (F["z"][:, None] < 0) & (F["r"][None] >= RM) & (F["solid"] <= 0.5)
        if bad.any(): print("solid restored:", f.parent.name, f.stem, int(bad.sum()), "samples, of which f > 0.5:", int((bad & (F["f"] > 0.5)).sum()))
        F["solid"] = np.where(bad, 1.0, F["solid"]); return F
    allf = [load(f) for d in dirs for f in sorted(d.glob("field_*.npz")) if "wide" not in f.stem]
    def fld(k):
        """field whose ACTUAL time (t_solver_ns, not the file name) is k; 0.0625 um data laid over the deeper 0.125 um raster."""
        c = [F for F in allf if abs(F["k"] - k) < 0.6]
        if not c: raise FileNotFoundError(k)
        fine = [F for F in c if F["z"][1] - F["z"][0] < 0.1]; deep = [F for F in c if F["z"][0] < -15]
        if not deep: return fine[0]
        g = deep[0]; q = {n: np.repeat(np.repeat(g[n], 2, 0), 2, 1) for n in ("f", "solid", "uz", "ur")}
        h = 0.0625; q["z"] = g["z"][0] - h / 2 + h * np.arange(q["f"].shape[0]); q["r"] = g["r"][0] - h / 2 + h * np.arange(q["f"].shape[1])
        q["k"] = g["k"]; q["native"] = g["native"]
        if fine:
            e = fine[0]; i = (e["z"][0] - q["z"][0]) / h; j = (e["r"][0] - q["r"][0]) / h
            assert abs(i - round(i)) < 1e-6 and abs(j - round(j)) < 1e-6, (i, j)
            i, j = round(i), round(j); a_, b_ = e["f"].shape
            for n in ("f", "solid", "uz", "ur"): q[n][i:i + a_, j:j + b_] = e[n][:q[n].shape[0] - i, :q[n].shape[1] - j]
        return q
    log = next(d for d in dirs if (d / "crown.log").exists())
    DPf = lambda k: H.d_p(next(d for d in dirs if (d / "modeC.log").exists()), k)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.linewidth": 0.8, "xtick.direction": "in", "ytick.direction": "in"})
    fig = plt.figure(figsize=(16, 13.4), facecolor="w")
    lab = lambda ax, s, t="": ax.set_title(f"$\\bf{{{s}}}$  {t}", loc="left", fontsize=10.5)
    F = fld(230); d = gas(228); DP = DPf(230); print('D_P', DP, 'crater.txt', np.interp(230, CR[:, 0], CR[:, 1]))
    # (a)
    A = fig.add_axes([0.045, 0.60, 0.50, 0.375]); W, z0, z1 = 430, -25, 480
    plume(A, d, F, DP, W, z0, z1, 1.0, True)
    lab(A, "a", f"Plume and shock wave, {float(d['t_ns']) - OFF:.1f} ns"); A.set_xlabel("x (µm)"); A.set_ylabel("z (µm)")
    A.text(-W + 14, z1 - 14, "temperature", va="top", color="w", fontsize=10); A.text(W - 14, z1 - 14, "schlieren, gas streamlines", ha="right", va="top", fontsize=10)
    A.legend(handles=[Line2D([], [], color="#12b886", ls="--", lw=1.6, label="shock front"), Line2D([], [], color="0.65", lw=1.2, label="Cu vapour boundary (white)")],
             loc="upper right", bbox_to_anchor=(1, 0.945), fontsize=8, frameon=False)
    # (b)
    B = fig.add_axes([0.60, 0.625, 0.385, 0.35]); zb = max(-13.0, float(F["z"][0]) + 0.1); Wb, zt = 32, 30
    pc = zoom(B, d, F, DP, Wb, zb, zt)
    lab(B, "b", f"Melt pool and liquid crown, {F['k'] - OFF:.0f} ns"); B.set_xlabel("x (µm)"); B.set_ylabel("z (µm)")
    B.text(0.02, 0.97, "temperature", transform=B.transAxes, va="top", color="w", fontsize=10); B.text(0.98, 0.97, "gas pressure, liquid speed", transform=B.transAxes, ha="right", va="top", fontsize=10)
    A.add_patch(Rectangle((-Wb, zb), 2 * Wb, zt - zb, fill=False, ec="#ffd43b", lw=1.6, zorder=9))
    for ya, yb in ((zt, zt), (zb, zb)):
        fig.add_artist(ConnectionPatch((Wb, ya), (-Wb, yb), "data", "data", axesA=A, axesB=B, color="#e0a800", lw=0.9, ls=":"))
    sm = matplotlib.cm.ScalarMappable
    def bar(rect, cm, nm, tk, tl, s, ext="neither"):
        c = fig.colorbar(sm(nm, cm), cax=fig.add_axes(rect), orientation="horizontal", extend=ext); c.set_ticks(tk); c.set_ticklabels(tl); c.minorticks_off(); c.set_label(s, fontsize=8.5, labelpad=2); c.ax.tick_params(labelsize=8)
    bar([0.115, 0.553, 0.36, 0.010], CM_T, NT, [100, 300, 1e3, 3e3, 1e4, 4e4], ["100", "300", "1000", "3000", "10 000", "≥40 000"], "temperature (K): gas, melt pool and solid, panels a, b, d", "max")
    bar([0.615, 0.553, 0.16, 0.010], CM_U, NU, [0, 100, 200, 300], ["0", "100", "200", "≥300"], "liquid speed (m/s), panels b, c", "max")
    bar([0.815, 0.553, 0.16, 0.010], pc, LogNorm(0.03, 3), [0.03, 0.1, 0.3, 1, 3], ["0.03", "0.1", "0.3", "1", "3"], "gas pressure (MPa)", "both")
    # (c)
    for i, k in enumerate(int(v) for v in a.times.split(",")):
        ax = fig.add_axes([0.045 + i * 0.317, 0.275, 0.306, 0.225])
        G3, bi = L3.bridge(fld(k)); G3, dr, info = L3.split(G3); print(k, bi, info)
        im, e = L3.view(G3, (-48, 48), (-20, 39), 20, 0.10, 2, CM_U, NU, solid_rgb=(0.80, 0.81, 0.84), smax=260.0, drops=dr, rim=G3['rim'])
        ax.imshow(im, origin="lower", extent=e, aspect="equal"); ax.set_xticks([]); ax.set_yticks([])
        lab(ax, "c" if i == 0 else "\\ ", ("Ejected liquid, illustrative 3-D reconstruction, " if i == 0 else "") + f"{k - OFF:.0f} ns")
        ax.plot([25, 45], [-17, -17], color="k", lw=2.5); ax.text(35, -16, "20 µm", ha="center", va="bottom", fontsize=8.5)
    # (d)
    for i, tt in enumerate((150, 210, 330, 500)):
        ax = fig.add_axes([0.045 + i * 0.118, 0.04, 0.114, 0.19])
        dk = gas({150: 178, 210: 238, 330: 358, 500: 528}[tt], arch=True); plume(ax, dk, None, float(np.interp(float(dk["t_ns"]), CR[:, 0], CR[:, 1])), 430, 0, 660, 2.0, False)
        ax.text(0.04, 0.96, f"{float(dk['t_ns']) - OFF:.1f} ns", transform=ax.transAxes, va="top", color="w", fontsize=10); ax.set_xticks([-300, 0, 300]); ax.tick_params(labelsize=8)
        if i: ax.set_yticklabels([])
        else: ax.set_ylabel("z (µm)"); lab(ax, "d", "Evolution of plume and shock wave")
        ax.set_xlabel("x (µm)")
    # (e) (f)
    E = fig.add_axes([0.565, 0.05, 0.185, 0.18]); st = np.genfromtxt(REPO / ("results/SYNC_1223/S4r/shock_track.csv" if S4R else "results/T078/pe2_thin_G0wr_v1x9_r3/it15/shock_track.csv"), delimiter=",", names=True)
    sh = [l.split(",") for l in (REPO / "data/exp/curves/fig3d_shock.csv").read_text().splitlines() if l.startswith("high")]
    E.plot(st["t_ns"] - OFF, st["R_axis_um"], color="#12b886", lw=1.8, label="simulation"); E.plot([float(s[1]) for s in sh], [float(s[2]) for s in sh], "ks", ms=4, label="experiment")
    E.set_xlim(0, 800); E.set_ylim(0, 800); E.set_xlabel("time (ns)"); E.set_ylabel("shock radius on axis (µm)"); E.legend(frameon=False, fontsize=8.5); lab(E, "e", "Shock wave")
    G = fig.add_axes([0.795, 0.05, 0.185, 0.18]); L = np.loadtxt(log / "crown.log", skiprows=1)
    rows = [l for l in open(REPO / "data/exp/paper/spatter_top_fig4e1.csv") if l.strip() and not l.startswith("#")][1:]
    e = np.array([[float(v) for v in r.split(",")[:2]] for r in rows])
    if S4R: e = np.loadtxt(REPO / "data/exp/paper/spatter_top_fig4e1_px.csv", delimiter=",", skiprows=3)     # as in Fig. 5
    G.plot(L[:, 0] - OFF, L[:, 2], color=CU, label="simulation", **(dict(ls="none", marker="o", ms=1.8, mew=0) if S4R else dict(lw=1.8))); G.plot(e[:, 0], e[:, 1], "ks", ms=4, label="experiment")
    G.set_xlim(0, 800); G.set_ylim(0, 200); G.set_xlabel("time (ns)"); G.set_ylabel("spatter top (µm)"); G.legend(frameon=False, fontsize=8.5, loc="upper left"); lab(G, "f", "Spatter")
    if Path(a.out).suffix.lower() == ".pdf":
        for ax in fig.axes:
            for layer in ax.images:
                layer.set_rasterized(True)
    fig.savefig(a.out, dpi=a.dpi)
    print("wrote", a.out, "gas:", gas_file(228).relative_to(REPO), "min T", float(d["T"].min()), "raster bottom", F["z"][0])


if __name__ == "__main__":
    main()
