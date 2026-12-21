"""Paper Fig. 3: liquid r-z fields from the saved Basilisk full-field snapshots (rendering only, no symbols).

(a) X_L13_mC at experiment 202, 302, 502 ns, identical view; (b) crown-rim magnification at 202 and 302 ns;
(c) F_L13_mC at 302 ns (taller view for the axial jet). Liquid opacity = f, colour = |u|, outline f = 0.5,
arrows f > 0.9; grey = solid; blue = illustrative absolute it15 p shifted by D_P (one-way; masked wall stencils).
Usage: python scripts/paper_fig3.py --out results/paper/fig3.pdf
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, LogNorm, Normalize
from matplotlib.patches import Rectangle
from scipy import ndimage
from scipy.interpolate import RegularGridInterpolator

import paperstyle as ps
import hero_figure as H

REPO = Path(__file__).resolve().parents[1]
VOF = REPO / "results/T114/trigger-c/vof"
PN = LogNorm(0.1, 1.0); VN = Normalize(0, 300)
LCM = plt.get_cmap("YlOrRd"); LCM2 = ListedColormap(LCM(np.linspace(0.15, 1, 256)))
_bl = plt.get_cmap("Blues")(np.linspace(0, 1, 256)); _bl[:, :3] = 0.45 * _bl[:, :3] + 0.55
GCM = ListedColormap(_bl); GCM.set_bad((1, 1, 1, 0))
CR = np.loadtxt(REPO / "results/T078/it15_setup/lip_tables/crater.txt")
NOTES = []


def prep(run, fname, rmax=95.0, zmax=130.0):
    F = H.load_field(VOF / run / fname)
    # connected f > 0.5 liquid regions on the FULL exported window, as bounding boxes (for the outside-view note)
    lab, n = ndimage.label((F["f"] > 0.5) & (F["solid"] < 0.5))
    comps = []
    for sl_ in ndimage.find_objects(lab):
        comps.append((F["z"][sl_[0].start], F["z"][sl_[0].stop - 1], F["r"][sl_[1].start], F["r"][sl_[1].stop - 1]))
    del lab
    F["comps"] = comps; F["rwin"] = float(F["r"][-1])
    iz = F["z"] <= zmax; ir = F["r"] <= rmax  # crop before any derived arrays (local RAM is small)
    for k in ("f", "solid", "uz", "ur"):
        F[k] = F[k][np.ix_(iz, ir)].astype(np.float32)
    F["z"], F["r"] = F["z"][iz], F["r"][ir]
    F.pop("src", None)
    kk = int(F["k"]); dd = H.snap(kk - 2); DP = H.d_p(VOF / run, kk)
    Dw = float(np.interp(float(dd["t_ns"]), CR[:, 0], CR[:, 1])); Rw = float(np.interp(float(dd["t_ns"]), CR[:, 0], CR[:, 2]))
    wl = (dd["z_um"][:, None] < Dw) & (dd["r_um"][None, :] >= Rw) & (dd["r_um"][None, :] < Rw + max(Dw, 0.5))
    pf = RegularGridInterpolator((dd["z_um"], dd["r_um"]), dd["prs"], bounds_error=False, fill_value=np.nan)
    vf = RegularGridInterpolator((dd["z_um"], dd["r_um"]), (~wl).astype(float), bounds_error=False, fill_value=np.nan)
    Zg, Rg = np.meshgrid(F["z"], F["r"], indexing="ij")
    Q = np.stack([Zg + DP, Rg], -1); Pg = pf(Q); Pg[~(vf(Q) > 1 - 1e-9)] = np.nan
    fL = np.where(F["solid"] > 0.5, 0.0, F["f"])
    return dict(F=F, run=run, kk=kk, dd=dd, DP=DP, Zg=Zg, Rg=Rg, Pg=Pg, fL=fL, spd=np.hypot(F["uz"], F["ur"]))


def panel(ax, S, r0, r1, z0, z1, qstep, um_per_100, title, outside=True):
    F, fL, Zg, Rg = S["F"], S["fL"], S["Zg"], S["Rg"]
    dz = F["z"][1] - F["z"][0]
    ext = [F["r"][0] - dz / 2, F["r"][-1] + dz / 2, F["z"][0] - dz / 2, F["z"][-1] + dz / 2]
    gas = np.ma.array(S["Pg"], mask=(fL > 0.5) | (F["solid"] > 0.5) | ~np.isfinite(S["Pg"]))
    ax.imshow(gas, origin="lower", extent=ext, cmap=GCM, norm=PN, aspect="equal", interpolation="bilinear")
    ax.contourf(F["r"], F["z"], F["solid"], levels=[0.5, 1.01], colors=["#9a9a9a"], zorder=2)
    rgba = LCM(0.15 + 0.85 * VN(S["spd"])); rgba[..., 3] = np.clip(fL, 0, 1)
    ax.imshow(rgba, origin="lower", extent=ext, aspect="equal", interpolation="bilinear", zorder=3)
    ax.contour(F["r"], F["z"], fL, levels=[0.5], colors="#5a1a00", linewidths=0.25, zorder=4)
    qs = 100.0 / um_per_100
    sl = (slice(None, None, qstep),) * 2
    R0, Z0, U, V = Rg[sl], Zg[sl], F["ur"][sl], F["uz"][sl]
    tr, tz = R0 + U / qs, Z0 + V / qs
    m = (fL[sl] > 0.9) & (R0 >= r0) & (R0 <= r1) & (Z0 >= z0) & (Z0 <= z1) & (tr >= r0) & (tr <= r1) & (tz >= z0) & (tz <= z1)
    qk = dict(color="#0b5d4b", scale=qs, scale_units="xy", angles="xy", width=0.004, headwidth=3.5, headlength=4,
              headaxislength=3.5, zorder=5)
    ax.quiver(R0[m], Z0[m], U[m], V[m], **qk)
    kx, ky = r0 + 0.05 * (r1 - r0), z1 - 0.08 * (z1 - z0)
    ax.quiver([kx], [ky], [100.0], [0.0], **qk)
    ax.text(kx, ky + 0.025 * (z1 - z0), "100 m/s", fontsize=5.5, color="0.2")
    ax.set_xlim(r0, r1); ax.set_ylim(z0, z1); ax.set_aspect("equal")
    ax.set_title(title, fontsize=6.8, loc="left", pad=2)
    if outside:
        out = [c for c in F["comps"] if c[0] > z1 or c[1] < z0 or c[2] > r1 or c[3] < r0]
        if out:
            j = max(range(len(out)), key=lambda q: out[q][1])
            ax.text(0.97, 0.03, f"+{len(out)} outside view", transform=ax.transAxes, ha="right", va="bottom",
                    fontsize=5, color="w", zorder=7)
            NOTES.append(f"- {S['run']} {S['kk'] - ps.OFF:.0f} ns, view r {r0}–{r1}, z {z0}–{z1} µm: {len(out)} f > 0.5 regions "
                         f"outside the view within the export window (r ≤ {F['rwin']:.0f} µm); highest top z ≈ {out[j][1]:.1f} µm "
                         f"at r ≈ {0.5 * (out[j][2] + out[j][3]):.1f} µm")
    return ax


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    ps.apply()
    W, Hh = ps.DOUBLE, 112 * ps.MM
    fig = plt.figure(figsize=(W, Hh))
    X = [prep("X_L13_mC", f) for f in ("field_0240.npz", "field_0330.npz", "field_0530_wide.npz")]
    Fp = prep("F_L13_mC", "field_0330.npz")

    def ax_mm(x, y, w, r0, r1, z0, z1):  # mm from bottom-left; equal aspect height from the data span
        h = w * (z1 - z0) / (r1 - r0)
        return fig.add_axes([x * ps.MM / W, y * ps.MM / Hh, w * ps.MM / W, h * ps.MM / Hh])

    # (a) X time series, identical view (r <= 80 um: the 202 ns export window)
    r0, r1, z0, z1 = 0, 80, -8, 60
    for i, S in enumerate(X):
        ax = ax_mm(13 + i * 43, 71, 38, r0, r1, z0, z1)
        panel(ax, S, r0, r1, z0, z1, 24, 4.0, f"X, t = {S['kk'] - ps.OFF:.0f} ns")
        ax.set_xlabel("r (µm)", labelpad=1)
        if i == 0:
            ax.set_ylabel("z (µm)"); ps.panel_label(ax, "a", x=-0.32, y=1.03)
        if i < 2:
            ax.add_patch(Rectangle((6, -4), 24, 20, fill=False, ec="#2bb58f", lw=0.7, ls="--", zorder=6))
    # (b) crown-rim magnification
    for i, S in enumerate(X[:2]):
        ax = ax_mm(13 + i * 43, 26, 38, 6, 30, -4, 16)
        panel(ax, S, 6, 30, -4, 16, 6, 1.5, f"crown rim, {S['kk'] - ps.OFF:.0f} ns", outside=False)
        ax.set_xlabel("r (µm)", labelpad=1)
        if i == 0:
            ax.set_ylabel("z (µm)"); ps.panel_label(ax, "b", x=-0.32, y=1.05)
    # (c) F at 302 ns, tall view for the axial jet
    ax = ax_mm(146, 12, 26, 0, 40, -8, 126)
    panel(ax, Fp, 0, 40, -8, 126, 24, 6.0, f"F, t = {Fp['kk'] - ps.OFF:.0f} ns")
    ax.set_xlabel("r (µm)", labelpad=1); ps.panel_label(ax, "c", x=-0.2, y=1.06)
    # colour keys
    c1 = fig.add_axes([101 * ps.MM / W, 50 * ps.MM / Hh, 34 * ps.MM / W, 2.2 * ps.MM / Hh])
    c2 = fig.add_axes([101 * ps.MM / W, 36 * ps.MM / Hh, 34 * ps.MM / W, 2.2 * ps.MM / Hh])
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=VN, cmap=LCM2), cax=c1, orientation="horizontal", extend="max")
    cb.set_ticks([0, 100, 200, 300]); cb.set_ticklabels(["0", "100", "200", "≥300"]); cb.set_label("liquid |u| (m/s)", labelpad=1)
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=PN, cmap=GCM), cax=c2, orientation="horizontal", extend="both")
    cb.set_ticks([0.1, 0.3, 1.0]); cb.set_ticklabels(["≤0.1", "0.3", "≥1"]); cb.minorticks_off(); cb.set_label("it15 gas p (MPa)", labelpad=1)
    fig.text(101 * ps.MM / W, 27 * ps.MM / Hh, "VOF field snapshots (0.125 µm),\nX/F L13 mode C. Gas: one-way\nit15 reference (illustrative).",
             fontsize=5.4, va="top", color="0.2")
    cap = ["Fig. 3 data notes (for the caption):"] + [
        f"- {S['run']} {S['kk'] - ps.OFF:.0f} ns (solver {S['kk']}): it15 gas {S['dd']['t_ns'] - ps.OFF:.1f} ns, D_P = {S['DP']:.3f} µm"
        for S in X + [Fp]] + NOTES
    Path(a.out).with_suffix(".notes.md").write_text("\n".join(cap) + "\n", encoding="utf-8")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
