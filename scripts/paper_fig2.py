"""Paper Fig. 2: it15 plume and shock, and validation against the high-fluence experiment (rendering only).

(a) mirrored it15 fields (left log T + Cu contours, right schlieren + per-ray shock proxy) at the T100 snapshot times;
(b) experiment Fig. S4 frames (inverted jet gray levels) vs synthetic C0 band-b frames (T101, series gain 0.00363797 at 300 ns);
(c) axial shock track (it15 shock_track.csv, near-axis p > 1.2 outer ambient) vs digitized Fig. 3d (high);
(d) plume widths sigma_x, sigma_z and normalized summed signal L from image moments: T101 C0 vs data/exp/metrics_high.csv.
Usage: python scripts/paper_fig2.py --out results/paper/fig2.pdf
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

import paperstyle as ps
import hero_figure as H

REPO = Path(__file__).resolve().parents[1]
GAIN = 0.00363797190317  # T101 report: stored 300 ns S4 C0 frame series gain
DEFOCUS_UM = 500.0       # registered high-fluence defocus scenario (disk radius 0.436 x 500 = 218 um)


def c0_frame(rad, um_per_px):
    """Exact C0 camera step (src/lipsim/image/camera.py blur + to_8bit); reproduces T101 metrics L bit-for-bit."""
    from scipy import ndimage as ndi
    R = 0.436 * DEFOCUS_UM / um_per_px; n = int(np.ceil(R))
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; k = (xx ** 2 + yy ** 2 <= R ** 2).astype(float)
    return np.clip(np.rint(GAIN * ndi.convolve(rad, k / k.sum(), mode="constant")), 0, 255)
FIELD_T = [79.5, 149.5, 299.5, 499.5, 759.5]   # experiment ns, T100 snapshot times (solver 107.5 ... 787.5)
FRAME_T = [20, 80, 150, 300, 500, 730]


def csv(path):
    rows = [l.strip().split(",") for l in open(path) if l.strip() and not l.startswith("#")]
    hd = rows[0]; data = rows[1:]
    out = {}
    for j, h in enumerate(hd):
        col = []
        for r in data:
            try:
                col.append(float(r[j]) if r[j] != "" else np.nan)
            except (ValueError, IndexError):
                col.append(np.nan)
        out[h] = np.array(col)
    out["_raw"] = data
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    ps.apply()
    W, Hh = ps.DOUBLE, 150 * ps.MM
    fig = plt.figure(figsize=(W, Hh))
    mm = lambda x, y, w, h: fig.add_axes([x * ps.MM / W, y * ps.MM / Hh, w * ps.MM / W, h * ps.MM / Hh])

    # (a) field row: 5 panels, 920 x 700 um each (equal aspect)
    pw, ph = 31.0, 31.0 * 700 / 920
    im1 = None
    for i, t in enumerate(FIELD_T):
        ax = mm(12 + i * 32.5, 150 - 8 - ph, pw, ph)
        d, im1 = H.field_panel(ax, t, 460, 700, 4.0, None, None, stream=False)
        ax.set_title(f"{float(d['t_ns']) - ps.OFF:.1f} ns", fontsize=6.5, pad=2)
        ax.set_xticks([-400, 0, 400]); ax.tick_params(labelsize=5.5)
        if i:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel("z (µm)"); ps.panel_label(ax, "a", x=-0.36, y=1.06)
        ax.set_xlabel("x (µm)", labelpad=0.5, fontsize=6)
    cax = mm(12 + 5 * 32.5 + 1, 150 - 8 - ph, 1.8, ph)
    cb = fig.colorbar(im1, cax=cax); cb.set_label("log$_{10}$ T (K)", fontsize=6); cb.ax.tick_params(labelsize=5.5)

    # (b) frames: experiment (top) vs synthetic C0 (bottom)
    C0 = np.load(REPO / "results/T101/C0/frames_b_sa.npz")
    fw = 16.0; fh = fw * 84 / 81; y0 = 150 - 8 - ph - 14 - 2 * fh
    for i, t in enumerate(FRAME_T):
        e = np.asarray(Image.open(REPO / f"data/exp/frames/high/t{t:04d}ns.png").convert("L"), float)
        k = int(np.nonzero(C0["t_ns"] == t)[0][0])
        mdl = c0_frame(C0["radiance"][k], float(C0["um_per_px"]))
        for row, img in enumerate((e, mdl)):
            ax = mm(12 + i * (fw + 1.2), y0 + (1 - row) * (fh + 1.2), fw, fh)
            ax.imshow(img, cmap="inferno", vmin=0, vmax=255, interpolation="nearest")
            ax.set_xticks([]); ax.set_yticks([])
            if row == 0:
                ax.set_title(f"{t} ns", fontsize=6, pad=1.5)
            if i == 0:
                ax.set_ylabel("exp. S4" if row == 0 else "model it15", fontsize=6)
                if row == 0:
                    ps.panel_label(ax, "b", x=-0.55, y=1.1)
            if i == len(FRAME_T) - 1 and row == 1:
                px = 200 / float(C0["um_per_px"])
                ax.plot([81 - 4 - px, 81 - 4], [84 - 5, 84 - 5], color="w", lw=1.2)
                ax.text(81 - 4 - px / 2, 84 - 8, "200 µm", color="w", fontsize=4.8, ha="center")
    mt = csv(REPO / "results/T101/C0/metrics_b_sa_high.csv")
    nsat = [int(mt["n_sat"][int(np.nonzero(mt["t_ns"] == t)[0][0])]) for t in FRAME_T]
    fig.text((12 + 6 * (fw + 1.2) + 2) * ps.MM / W, (y0 + 2 * fh) * ps.MM / Hh,
             "8-bit gray levels (0–255).\nExperiment: jet-inverted\nfigure levels, not CCD counts.\n"
             f"Model: T078 r3 it15 (Picard\niteration 15), unmasked camera,\nband b, self-absorbed,\ndefocus disk R = 218 µm,\none series gain set at 300 ns,\nsolver = t + 28 ns; target surface\nat the frame bottom (the S4 crop\norigin is not stated in the paper).\nSaturated model px (T101):\n"
             + ", ".join(f"{t}: {n}" for t, n in zip(FRAME_T, nsat)), fontsize=5, va="top", color="0.25")

    # (c) shock track vs Fig. 3d
    axC = mm(14, 12, 66, 44)
    st = csv(REPO / "results/T078/pe2_thin_G0wr_v1x9_r3/it15/shock_track.csv")
    axC.plot(st["t_ns"] - ps.OFF, st["R_axis_um"], color=ps.COL["shock"], lw=1.1, label="model it15, axial shock (p > 1.2 p$_{\\rm out}$)")
    sh = [r for r in csv(REPO / "data/exp/curves/fig3d_shock.csv")["_raw"] if r[0] == "high"]
    tt = np.array([float(r[1]) for r in sh]); rr = np.array([float(r[2]) for r in sh])
    axC.plot(tt, rr, label="Fig. 3d high (digitized)", **ps.exp_marker())
    axC.set_xlim(0, 800); axC.set_ylim(0, 700)
    axC.set_xlabel("t (ns)"); axC.set_ylabel("shock radius on axis (µm)")
    axC.legend(loc="lower right")
    axC.text(0.03, 0.95, "log-RMSE 0.096 (21 of 23 points covered)", transform=axC.transAxes, fontsize=5.6, va="top")
    ps.panel_label(axC, "c", x=-0.2)

    # (d) image moments: sigma_x, sigma_z, L/L(300)
    m = csv(REPO / "results/T101/C0/metrics_b_sa_high.csv"); e = csv(REPO / "data/exp/metrics_high.csv")
    axD = mm(98, 12, 52, 44); axL = axD.twinx()
    for src, sty, lab in ((m, dict(ls="-", marker="o", ms=2.2), "model it15"), (e, dict(ls="none", marker="s", ms=2.6), "experiment")):
        axD.plot(src["t_ns"], np.sqrt(src["sigma_x2_um2"]), color="#1f6fb4", **sty)
        axD.plot(src["t_ns"], np.sqrt(src["sigma_z2_um2"]), color="#c4342d", **sty)
        L = src["L"]; l300 = np.interp(300, src["t_ns"], L)
        axL.plot(src["t_ns"], L / l300, color="0.35", **{**sty, "ms": sty["ms"] * 0.8})
    axD.set_xlim(0, 760); axD.set_ylim(0, 260); axL.set_yscale("log"); axL.set_ylim(0.03, 30)
    axD.set_xlabel("t (ns)"); axD.set_ylabel("width σ (µm)"); axL.set_ylabel("L / L(300 ns)", color="0.35")
    from matplotlib.lines import Line2D
    axD.legend(handles=[Line2D([], [], color="#1f6fb4", label="σ$_x$"), Line2D([], [], color="#c4342d", label="σ$_z$"),
                        Line2D([], [], color="0.35", label="L/L(300)"),
                        Line2D([], [], color="k", marker="o", ms=2.2, label="model it15 (line)"),
                        Line2D([], [], color="k", marker="s", ms=2.6, ls="none", label="experiment")],
               loc="upper right", fontsize=5.2, ncol=2)
    ps.panel_label(axD, "d", x=-0.3)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
