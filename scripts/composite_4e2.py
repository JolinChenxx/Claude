"""Synthetic Fig. 4e2 / SI Fig. S14 composite (panel 1216, W1): liquid shadow (+ shock shadow) merged with plume emission.

    python scripts/composite_4e2.py --vof results/T102/vof/X --label "X (S-v0 one-way, Linux)" \
        --img results/T094/camera/C2X/frames_b_sa.npz [--shock results/T100] --out results/T102/fig/X

Channels:
  Liquid shadow. The axisymmetric VOF liquid is revolved and treated as opaque. For any axisymmetric opaque body,
    a probe ray at lateral offset x and height z is blocked iff |x| <= R_out(z), the largest liquid radius at that
    height. R_out(z) comes from the facet points.
    Branch T (literal axisymmetric): every liquid ring is a full torus.
    Branch D (declared, diagnostic): a detached ring (pieces file) is a Rayleigh-Plateau broken ring of drops that
      occupies 0.42 of its circumference. That is d/lambda = 1.89*2a / 9.02a: Rayleigh-Plateau drop diameter
      1.89*2a, spacing 9.02a. So a ray crossing it is blocked with probability 0.42 instead of 1.
  Fine raster at 0.25 um, integrated over camera pixels (10.72 um). Displayed as transmission (1 = no shadow).
  H_vis = the highest pixel row whose mean extinction (1 - transmission) is >= 0.1 (PREREG W1 definition, draft).
  Shock shadow: the transverse Laplacian of the line-of-sight integrated refractive index (Gladstone-Dale air)
    from the T100 snapshots, when --shock is given. Otherwise it is omitted and the panel says so.
  Emission: the it15 band-b synthetic frame (camera blur, 300 ns gain, 8 bit, as lipsim.image). The frame source is
    stated on the figure; C0 frames come from T101, and before that the C2X/C2F branch is a stand-in.
Clock: experiment time = solver - 28 ns. VOF snapshots are every 10 ns, so the nearest is used and stated.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
OFF = 28.0
UMPX = 10.72
H = 0.25                      # fine raster (um)
OCC_D = 1.89 * 2 / 9.02       # Rayleigh-Plateau ring occupancy, about 0.42
TIMES = (150, 210, 330, 500)


def facet_points(path):
    pts = [ln.split() for ln in Path(path).read_text().splitlines() if ln.strip()]
    return np.array(pts, float) if pts else np.zeros((0, 2))      # z, r


def pieces(path):
    rows = [ln.split() for ln in Path(path).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    a = np.array(rows, float) if rows else np.zeros((0, 8))
    return a      # label V z r uz ur a_eq pool


def shadow_fine(vof: Path, t_solver: float, W: float, Z: float, branch="T"):
    """Fine-raster extinction in [0, 1] on x in [-W, W] and z in [0, Z] (um)."""
    k = int(round(t_solver / 10.0)) * 10
    pts = facet_points(vof / f"facets_{k:04d}.dat")
    nz, nx = int(Z / H), int(2 * W / H)
    xc = -W + (np.arange(nx) + 0.5) * H
    ext = np.zeros((nz, nx))
    if branch == "T" or not (vof / f"pieces_{k:04d}.dat").exists():
        P = pts
    else:
        pc = pieces(vof / f"pieces_{k:04d}.dat")
        det = pc[pc[:, 7] == 0]
        # remove facet points belonging to detached pieces (within a_eq + 2 cells of a detached centroid)
        keep = np.ones(len(pts), bool)
        for p in det:
            keep &= np.hypot(pts[:, 0] - p[2], pts[:, 1] - p[3]) > p[6] + 0.25
        P = pts[keep]
        for p in det:                                      # broken rings of drops
            z0, r0, a = p[2], p[3], max(p[6], 0.05)
            j0, j1 = int(max(z0 - a, 0) / H), int(min(z0 + a, Z) / H) + 1
            for j in range(j0, min(j1, nz)):
                ext[j, np.abs(xc) <= r0 + a] = np.maximum(ext[j, np.abs(xc) <= r0 + a], OCC_D)
    zi = (P[:, 0] / H).astype(int)
    ok = (zi >= 0) & (zi < nz)
    Rout = np.full(nz, -1.0)
    np.maximum.at(Rout, zi[ok], P[ok, 1])
    for j in np.nonzero(Rout >= 0)[0]:
        ext[j, np.abs(xc) <= Rout[j]] = 1.0
    return ext, k


def to_pixels(ext, nzp, nxp):
    """Average a fine raster (bottom row = face, centred axis) into camera pixels (row 0 = top)."""
    f = int(round(UMPX / H))
    nz, nx = ext.shape
    ez = ext[: (nz // f) * f, : (nx // f) * f].reshape(nz // f, f, nx // f, f).mean(axis=(1, 3))
    out = np.zeros((nzp, nxp))
    cz, cx = min(nzp, ez.shape[0]), min(nxp, ez.shape[1])
    x0 = (nxp - cx) // 2
    out[nzp - cz:, x0:x0 + cx] = ez[:cz][::-1]
    return out


def h_vis(ext_px):
    rows = np.nonzero((ext_px >= 0.1).any(axis=1))[0]
    return (ext_px.shape[0] - rows.min()) * UMPX if len(rows) else 0.0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vof", type=Path, required=True); ap.add_argument("--label", default="")
    ap.add_argument("--img", type=Path, required=True); ap.add_argument("--img-tag", default="C2X stand-in until T101 C0")
    ap.add_argument("--shock", type=Path, default=None); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--times", default=",".join(map(str, TIMES)))
    a = ap.parse_args(argv)
    sys.path.insert(0, str(REPO / "src"))
    from lipsim import params as P
    from lipsim.image import camera
    import pandas as pd
    times = [int(t) for t in a.times.split(",")]
    d = np.load(a.img)
    dfoc = P.get("defocus_um_scenarios")["high"]
    fr = {int(t): camera.blur(x, float(d["um_per_px"]), dfoc) for t, x in zip(d["t_ns"], d["radiance"]) if np.isfinite(x).all()}
    exp = pd.read_csv(REPO / "data/exp/metrics_high.csv").groupby("t_ns", as_index=False).mean(numeric_only=True)
    g = camera.gain_for_reference(fr[min(fr, key=lambda t: abs(t - 300))], float(np.interp(300, exp.t_ns, exp.L)))
    a.out.mkdir(parents=True, exist_ok=True)
    log = np.genfromtxt(a.vof / "crown.log", names=True)
    fig, ax = plt.subplots(3, len(times), figsize=(2.6 * len(times), 8.4))
    rows = []
    for c, te in enumerate(times):
        tt = min(fr, key=lambda t: abs(t - te))
        img = camera.to_8bit(fr[tt], g).astype(float)
        nzp, nxp = img.shape
        W, Z = nxp * UMPX / 2, nzp * UMPX
        sh = {}; fine = {}
        for br in ("T", "D"):
            e, k = shadow_fine(a.vof, te + OFF, W, Z, br)
            sh[br] = to_pixels(e, nzp, nxp); fine[br] = e
        f8 = 8                                             # display raster 2 um
        eD = fine["D"]; nz8, nx8 = eD.shape[0] // f8, eD.shape[1] // f8
        disp = eD[: nz8 * f8, : nx8 * f8].reshape(nz8, f8, nx8, f8).mean(axis=(1, 3))[::-1]
        row = log[np.argmin(abs(log["t_ns"] - (te + OFF)))]
        hv_T, hv_D = h_vis(sh["T"]), h_vis(sh["D"])
        # plume bottom at grayscale 80 on the axis column band (main component: lowest row >= 80 below the peak)
        col = img[:, nxp // 2 - 1: nxp // 2 + 2].max(axis=1)
        above = np.nonzero(col >= 80)[0]
        b80 = (nzp - above.max() - 1) * UMPX if len(above) else np.nan
        rows.append((te, k, tt, row["H_um"], row["H_conn_um"], hv_T, hv_D, b80))
        ext = [-W, W, 0, Z]
        ext2 = [-nx8 * f8 * H / 2, nx8 * f8 * H / 2, 0, nz8 * f8 * H]
        ax[0, c].imshow(1 - disp, cmap="gray", vmin=0, vmax=1, extent=ext2)
        ax[0, c].set_title(f"exp {te} ns (VOF snap exp {k - OFF:.0f}, img {tt})", fontsize=7)
        ax[1, c].imshow(img, cmap="inferno", vmin=0, vmax=255, extent=ext)
        ax[2, c].imshow(img, cmap="inferno", vmin=0, vmax=255, extent=ext)
        ov = np.zeros(disp.shape + (4,)); ov[..., 3] = np.clip(disp, 0, 1)
        ax[2, c].imshow(ov, extent=ext2)
        for r_ in range(3):
            ax[r_, c].set_xlim(-250, 250); ax[r_, c].set_ylim(0, 400)
            ax[r_, c].tick_params(labelsize=6)
        ax[2, c].axhline(hv_T, color="c", lw=0.6, ls="--")
        if np.isfinite(b80):
            ax[2, c].axhline(b80, color="lime", lw=0.6, ls=":")
    ax[0, 0].set_ylabel("liquid shadow (D, 2 um)\nz (um)", fontsize=8); ax[1, 0].set_ylabel(f"emission band b\n({a.img_tag})", fontsize=8)
    ax[2, 0].set_ylabel("composite\ncyan H_vis, green B80", fontsize=8)
    shock_note = "shock shadow: not yet included (needs T100 fields)" if a.shock is None else "shock shadow included"
    fig.suptitle(f"Synthetic Fig. 4e2-style composite [C], {a.label}", fontsize=10)
    fig.text(0.5, 0.012, f"One-way S-v0 liquid (revolved, opaque; shown: branch D, detached rings as broken drop rings, 2 um raster; metrics in table for T and D) over it15 band-b emission; 1 px = {UMPX} um; "
             f"experiment clock = solver - 28 ns; VOF nearest 10 ns snapshot. {shock_note}.", ha="center", fontsize=6, color="0.3", wrap=True)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(a.out / "composite_4e2.png", dpi=170); plt.close(fig)
    with open(a.out / "composite_metrics.md", "w") as fp:
        fp.write("| exp t (ns) | VOF solver ns | img t | H_any (um) | H_conn (um) | H_vis T (um) | H_vis D (um) | B80 axis (um) |\n|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            fp.write("| %d | %d | %d | %.1f | %.1f | %.1f | %.1f | %.1f |\n" % r)
    print(open(a.out / "composite_metrics.md").read())


if __name__ == "__main__":
    main()
