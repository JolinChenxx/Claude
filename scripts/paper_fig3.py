"""Paper Fig. 4: liquid r-z fields from the saved Basilisk full-field snapshots (rendering only, no symbols).

(a) X_L13_mC at experiment 202, 302, 502 ns, identical view; (b) crown-rim magnification at 202 and 302 ns;
(c) F_L13_mC at 302 ns (taller view for the axial jet). Liquid opacity = f, colour = |u|, outline f = 0.5,
arrows f > 0.9; grey = solid; blue = illustrative absolute it15 p shifted by D_P (one-way; masked wall stencils).
With --set sp1 --level L12 the figure shows the stepwise run S4r (PREREG SP-1): (a), (b) as above, (c) positions of all
detached pieces at the three times (area of the symbol ~ squared volume-equivalent radius), gas background from the S4r snapshots, crater from the S4r melt history.
Usage: python scripts/paper_fig3.py [--set sp1 --level L12] [--out results/PAPER_1228/fig4_liquid_fields.pdf]
"""
import argparse
import io
import tarfile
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
SP1 = REPO / "results/SP1_1225"


def source(run):
    """Field directory, D_P(k), gas snapshot(k), crater table and gas label of one liquid run."""
    if not run.startswith("S4r"):
        return VOF / run, lambda k: H.d_p(VOF / run, k), H.snap, CR, "it15"
    with tarfile.open(SP1 / f"{run}.tar.gz") as t:
        L = np.loadtxt(io.StringIO(t.extractfile("modeC.log").read().decode()), skiprows=1)
    snaps = sorted((REPO / "results/SYNC_1223/S4r").glob("S4r_snap_*.npz"))
    gas = lambda k: np.load(min(snaps, key=lambda f: abs(int(f.stem.split("_")[-1]) - k)))
    return (SP1 / f"{run}_fields", lambda k: float(L[np.argmin(np.abs(L[:, 0] - k)), 1]), gas,
            np.loadtxt(SP1 / "S4r_crater.txt", comments="#"), "S4r")


def prep(run, fname, rmax=95.0, zmax=130.0):
    # one array at a time, cropped before conversion: the full rasters do not fit in the memory of a small machine
    where, dp, gas_at, CR, gas_name = source(run)
    d = np.load(where / fname); z, r_ = d["z_um"], d["r_um"]; v = float(d["velocity_m_s_per_code_unit"])
    f, solid = d["f"].astype(np.float32), d["solid"].astype(np.float32)
    # connected f > 0.5 liquid regions on the FULL exported window, as bounding boxes (for the caption)
    lab, n = ndimage.label((f > 0.5) & (solid < 0.5))
    comps = [(z[a.start], z[a.stop - 1], r_[b.start], r_[b.stop - 1]) for a, b in ndimage.find_objects(lab)]
    del lab
    win = np.ix_(z <= zmax, r_ <= rmax)
    F = dict(comps=comps, rwin=float(r_[-1]), k=float(d["t_solver_ns"]), z=z[z <= zmax], r=r_[r_ <= rmax],
             f=f[win].copy(), solid=solid[win].copy())
    del f, solid
    F["uz"], F["ur"] = ((d[k][win] * v).astype(np.float32) for k in ("u.x", "u.y"))
    kk = int(F["k"]); dd = gas_at(kk - 2); DP = dp(kk)
    Dw = float(np.interp(float(dd["t_ns"]), CR[:, 0], CR[:, 1])); Rw = float(np.interp(float(dd["t_ns"]), CR[:, 0], CR[:, 2]))
    wl = (dd["z_um"][:, None] < Dw) & (dd["r_um"][None, :] >= Rw) & (dd["r_um"][None, :] < Rw + max(Dw, 0.5))
    pf = RegularGridInterpolator((dd["z_um"], dd["r_um"]), dd["prs"], bounds_error=False, fill_value=np.nan)
    vf = RegularGridInterpolator((dd["z_um"], dd["r_um"]), (~wl).astype(float), bounds_error=False, fill_value=np.nan)
    Zg, Rg = np.meshgrid(F["z"], F["r"], indexing="ij")
    Pg = np.empty(Zg.shape, np.float32)
    for a in range(0, len(Pg), 200):       # in strips, same result
        Q = np.stack([Zg[a:a + 200] + DP, Rg[a:a + 200]], -1); q = pf(Q); q[~(vf(Q) > 1 - 1e-9)] = np.nan; Pg[a:a + 200] = q
    fL = np.where(F["solid"] > 0.5, 0.0, F["f"])
    return dict(F=F, run=run, gas=gas_name, kk=kk, dd=dd, DP=DP, Zg=Zg, Rg=Rg, Pg=Pg, fL=fL, spd=np.hypot(F["uz"], F["ur"]))


def panel(ax, S, r0, r1, z0, z1, qstep, um_per_100, title, outside=True):
    F, fL, Zg, Rg = S["F"], S["fL"], S["Zg"], S["Rg"]
    dz = F["z"][1] - F["z"][0]
    ext = [F["r"][0] - dz / 2, F["r"][-1] + dz / 2, F["z"][0] - dz / 2, F["z"][-1] + dz / 2]
    gas = np.ma.array(S["Pg"], mask=(fL > 0.5) | (F["solid"] > 0.5) | ~np.isfinite(S["Pg"]))
    ax.imshow(gas, origin="lower", extent=ext, cmap=GCM, norm=PN, aspect="equal", interpolation="bilinear")
    ax.contourf(F["r"], F["z"], F["solid"], levels=[0.5, 1.01], colors=["#9a9a9a"], zorder=2)
    rgba = LCM(0.15 + 0.85 * VN(S["spd"]), bytes=True); rgba[..., 3] = np.rint(255 * np.clip(fL, 0, 1))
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
    ax.text(kx, ky - 0.02 * (z1 - z0), "100 m/s", fontsize=6, color="0.2", va="top")
    ax.set_xlim(r0, r1); ax.set_ylim(z0, z1); ax.set_aspect("equal")
    ax.set_title(title, fontsize=6.8, loc="left", pad=2)
    if outside:
        out = [c for c in F["comps"] if c[0] > z1 or c[1] < z0 or c[2] > r1 or c[3] < r0]
        if out:
            j = max(range(len(out)), key=lambda q: out[q][1])
            NOTES.append(f"- {S['run']} {S['kk'] - ps.OFF:.0f} ns, view r {r0}–{r1}, z {z0}–{z1} µm: {len(out)} f > 0.5 regions "
                         f"outside the view within the export window (r ≤ {F['rwin']:.0f} µm); highest top z ≈ {out[j][1]:.1f} µm "
                         f"at r ≈ {0.5 * (out[j][2] + out[j][3]):.1f} µm")
    return ax


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(REPO / "results/PAPER_1228/fig4_liquid_fields.pdf")); ap.add_argument("--set", choices=("it15", "sp1"), default="it15"); ap.add_argument("--level", default="L12"); a = ap.parse_args(argv)
    sp1 = a.set == "sp1"
    MAIN = f"S4r_{a.level}_mC" if sp1 else "X_L13_mC"; name = "" if sp1 else "Drive X, "
    TIMES = ("field_0230.npz", "field_0330.npz", "field_0530.npz") if sp1 else ("field_0240.npz", "field_0330.npz", "field_0530_wide.npz")
    ps.apply()
    W, Hh = ps.DOUBLE, (92 if sp1 else 102) * ps.MM; dy = -10 if sp1 else 0
    fig = plt.figure(figsize=(W, Hh))
    PAIR = []                                 # gas/liquid pairing of each panel, for the caption
    pair = lambda S: PAIR.append(f"- {S['run']} {S['kk'] - ps.OFF:.0f} ns (solver {S['kk']}): {S['gas']} gas "
                                 f"{S['dd']['t_ns'] - ps.OFF:.1f} ns, D_P = {S['DP']:.3f} µm")

    def ax_mm(x, y, w, r0, r1, z0, z1):  # mm from bottom-left; equal aspect height from the data span
        h = w * (z1 - z0) / (r1 - r0)
        return fig.add_axes([x * ps.MM / W, (y + dy) * ps.MM / Hh, w * ps.MM / W, h * ps.MM / Hh])

    # (a) X time series, identical view (r <= 80 um: the 202 ns export window)
    r0, r1, z0, z1 = 0, 80, -8, 60
    for i, f in enumerate(TIMES):   # one snapshot in memory at a time
        S = prep(MAIN, f, 81.0, 61.0); q = max(1, round(0.0625 / (S["F"]["z"][1] - S["F"]["z"][0]) * 24)); q2 = max(1, q // (2 if sp1 else 4)); pair(S)
        ax = ax_mm(13 + i * 43, 64, 38, r0, r1, z0, z1)
        panel(ax, S, r0, r1, z0, z1, q, 4.0, f"{name}{S['kk'] - ps.OFF:.0f} ns")
        ax.set_xlabel("r (µm)", labelpad=1)
        if i == 0:
            ax.set_ylabel("z (µm)"); ps.panel_label(ax, "a", x=-0.32, y=1.03)
        if i < 2:
            ax.add_patch(Rectangle((6, -4), 24, 20, fill=False, ec="#2bb58f", lw=0.7, ls="--", zorder=6))
            # (b) crown-rim magnification
            ax = ax_mm(13 + i * 43, 19, 38, 6, 30, -4, 16)
            panel(ax, S, 6, 30, -4, 16, q2, 1.5, f"{name or ''}{'rim' if name else 'Rim'}, {S['kk'] - ps.OFF:.0f} ns", outside=False)
            ax.set_xlabel("r (µm)", labelpad=1)
            if i == 0:
                ax.set_ylabel("z (µm)"); ps.panel_label(ax, "b", x=-0.32, y=1.05)
        del S
    if sp1:
        ax = ax_mm(105, 19, 32, 0, 200, 0, 197.9)
        with tarfile.open(SP1 / f"{MAIN}.tar.gz") as t:
            names = {Path(n).name: n for n in t.getnames()}
            for f, c in zip(TIMES, ("#9ecae1", "#4292c6", "#08306b")):
                k = f[6:10]; A = np.loadtxt(io.StringIO(t.extractfile(names[f"pieces_{k}.dat"]).read().decode()), comments="#", ndmin=2)
                A = A[A[:, 7] == 0]
                ax.scatter(A[:, 3], A[:, 2], s=1.2 * A[:, 6] ** 2, fc=c, ec="k", lw=0.25, label=f"{int(k) - ps.OFF:.0f} ns", zorder=3)
                NOTES.append(f"- {MAIN} {int(k) - ps.OFF:.0f} ns, panel c: {len(A)} detached pieces, highest centre {A[:, 2].max():.1f} µm at "
                             f"r = {A[A[:, 2].argmax(), 3]:.1f} µm, farthest r = {A[:, 3].max():.1f} µm")
        ax.set_xlim(0, 200); ax.set_ylim(0, 197.9); ax.set_title("Detached liquid", fontsize=6.8, loc="left", pad=2)
        ax.legend(loc="upper left", handletextpad=0.2, borderpad=0.1); ax.set_xlabel("r (µm)", labelpad=1); ax.set_ylabel("z (µm)", labelpad=1); ps.panel_label(ax, "c", x=-0.3, y=1.05)
    else:
        # (c) F at 302 ns, tall view for the axial jet
        Fp = prep("F_L13_mC", "field_0330.npz", 41.0, 127.0); pair(Fp)
        ax = ax_mm(146, 9, 26, 0, 40, -8, 126)
        panel(ax, Fp, 0, 40, -8, 126, 24, 6.0, f"Drive F, {Fp['kk'] - ps.OFF:.0f} ns")
        ax.set_xlabel("r (µm)", labelpad=1); ps.panel_label(ax, "c", x=-0.28, y=1.015)
    # colour keys
    kx, y1, y2 = (144, 74, 60) if sp1 else (102, 46, 31); kw = 26 if sp1 else 34
    c1 = fig.add_axes([kx * ps.MM / W, y1 * ps.MM / Hh, kw * ps.MM / W, 2.2 * ps.MM / Hh])
    c2 = fig.add_axes([kx * ps.MM / W, y2 * ps.MM / Hh, kw * ps.MM / W, 2.2 * ps.MM / Hh])
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=VN, cmap=LCM2), cax=c1, orientation="horizontal", extend="max")
    cb.set_ticks([0, 100, 200, 300]); cb.set_ticklabels(["0", "100", "200", "≥300"]); cb.set_label("Liquid speed (m/s)", labelpad=1)
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=PN, cmap=GCM), cax=c2, orientation="horizontal", extend="both")
    cb.set_ticks([0.1, 0.3, 1.0]); cb.set_ticklabels(["≤0.1", "0.3", "≥1"]); cb.minorticks_off(); cb.set_label("Gas pressure (MPa)", labelpad=1)
    cap = ["Fig. 4 data notes (for the caption):",
           "- Liquid: Basilisk full-field snapshots (near samples 0.125 µm; far samples 0.5 µm above z = 112 µm or beyond r = 128 µm), "
           "shown on a 0.0625 µm nearest-cell raster. X and F share the X melt pool; F applies the F wall pressure (PREREG scenario).",
           "- '+N outside view' counts connected f > 0.5 regions lying wholly outside the panel view within each export window; "
           "they are not native piece counts.",
           "- X 502 ns: the highest liquid inside the view is at 39.6 µm; the full sampled top is 91.2 µm near r = 122.8 µm (outside the view).",
           "- F 302 ns: above z = 112 µm only 0.5 µm far samples exist; the raster top at f > 0.5 is 111.84 µm versus native H_any 123.53 µm, "
           "so the jet tip is undersampled in panel c.",
           "- Gas background: illustrative absolute it15 pressure shifted by D_P into the liquid frame; one-way (the gas does not see the liquid); "
           "white = no gas sample (incl. it15 ring-wall stencils). The planned face-drive panel (d) is not included in this draft."] + PAIR + NOTES
    if sp1:
        cap = ["Fig. 4 data notes, stepwise run (for the caption):"] + PAIR + NOTES
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    print("\n".join(cap))
    fig.savefig(a.out, dpi=400); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
