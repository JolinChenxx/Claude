"""Low-fluence plume and spatter after the imaging chain, in the layout of the high-fluence figures (rendering only).

python scripts/low_imaged.py --it it2 --run X_L12_mC --out results/T124/fig/low_imaged_X.png

(a) camera frames: experiment (Fig. S3) and the model through the camera at three defocus settings. The defocus is an instrument
    property fixed from the earliest experimental frames only (PREREG "S4 defocus calibration"): 0 um for the low series.
    150 um is an illustrative case: about the value if the whole width of the 10 ns experimental frame (sigma_x 33 um) came
    from defocus (uniform disk R = 0.436 D, sigma = R / 2); saturation and masking limit this estimate.
    500 um is the high-fluence setting, shown for comparison only. One gain per setting, from the 280 ns model frame (L-1 rule).
(b) shadowgraph (shock + liquid) and (c) the same with the in-focus emission on top, as composite_4e2.py does at high fluence.
"""
import argparse
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "src")]
import composite_4e2 as C  # noqa: E402
from lipsim.image import camera  # noqa: E402

FT = (15, 35, 90, 140, 280, 500, 750)          # S3 frame times (ns)
CT = (90, 210, 280, 500, 750)                  # composite times (gas, liquid and frames all exist here)
D = ((0, "sim.\nin focus"), (150, "sim.\n150 µm\ndefocus"), (500, "sim.\n500 µm\ndefocus"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--it", default="it2"); ap.add_argument("--run", default="X_L12_mC"); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--dpi", type=int, default=200); a = ap.parse_args()
    root = REPO / "results/T124" / a.it
    d = np.load(root / "frames_b_sa.npz"); um = float(d["um_per_px"]); C.UMPX = um
    tk = d["t_exp_ns"] if "t_exp_ns" in d.files else d["t_ns"]
    raw = {int(t): x for t, x in zip(tk, d["radiance"])}
    exp = pd.read_csv(REPO / "data/exp/metrics_low.csv").groupby("t_ns", as_index=False).mean(numeric_only=True)
    Lref = float(np.interp(300, exp.t_ns, exp.L))
    fr = {}
    for df, _ in D:
        b = {t: camera.blur(x, um, df) for t, x in raw.items()}
        g = camera.gain_for_reference(b[280], Lref); fr[df] = {t: camera.to_8bit(x, g) for t, x in b.items()}
        print("defocus", df, "gain %.4g" % g, "n>=250:", [int((fr[df][t] >= 250).sum()) for t in FT])
    h, w = raw[280].shape; ext = [-w * um / 2, w * um / 2, 0, h * um]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.linewidth": 0.8, "xtick.direction": "in", "ytick.direction": "in"})
    n = len(FT); m = len(CT); X0, X1 = 0.085, 0.985
    fw = (X1 - X0) / n; asp = h / w; FW = 15.0
    ph = fw * 0.95 * asp * FW                                   # inches per frame panel
    cw = (X1 - X0) / m; ch = cw * 0.92 * (500 / 840) * FW
    FH = 0.55 + 4 * (ph + 0.08) + 0.75 + 2 * (ch + 0.15) + 0.55
    fig = plt.figure(figsize=(FW, FH), facecolor="w")
    y = FH - 0.55
    rows = [("experiment", None)] + [(lab, df) for df, lab in D]
    for i, (lab, df) in enumerate(rows):
        y -= ph
        for c, t in enumerate(FT):
            ax = fig.add_axes([X0 + c * fw, y / FH, fw * 0.95, ph / FH])
            im = np.asarray(Image.open(REPO / f"data/exp/frames/low/t{t:04d}ns.png").convert("L"), float) if df is None else fr[df][t]
            e = [-im.shape[1] * um / 2, im.shape[1] * um / 2, 0, im.shape[0] * um]
            ax.imshow(im, cmap="inferno", vmin=0, vmax=255, extent=e, interpolation="nearest"); ax.set_xticks([]); ax.set_yticks([])
            if i == 0: ax.set_title(f"{t} ns", fontsize=10)
            if c == 0: ax.set_ylabel(lab, fontsize=9)
            if i == 0 and c == 0: ax.text(-0.42, 1.12, "a", transform=ax.transAxes, fontsize=13, weight="bold")
            if i == 3 and c == n - 1:
                ax.plot([e[1] - 240, e[1] - 40], [35, 35], color="w", lw=2); ax.text(e[1] - 140, 50, "200 µm", color="w", ha="center", fontsize=8)
        y -= 0.08
    y -= 0.50
    vof = next(p for p in (root / "vof" / a.run, root / "vof" / a.run.replace("_mC", "")) if p.is_dir())
    have = sorted(int(p.stem.split("_")[1]) for p in vof.glob("facets_*.dat"))
    for c, te in enumerate(CT):
        k = min(have, key=lambda q: abs(q - te - C.OFF))
        W, Z = w * um / 2, h * um
        e, kk = C.shadow_fine(vof, k, W, Z, "R")
        q = 4; nz, nx = e.shape[0] // q, e.shape[1] // q
        disp = e[: nz * q, : nx * q].reshape(nz, q, nx, q).mean((1, 3))[::-1]
        S, tg, zs = C.shock_shadow(root / "gas", te + C.OFF, W, Z)
        sg = np.clip(0.6 + 0.4 * S, 0, 1)[::-1]
        ov = np.zeros(disp.shape + (4,)); ov[..., 3] = np.clip(disp, 0, 1); e2 = [-nx * q * C.H / 2, nx * q * C.H / 2, 0, nz * q * C.H]
        img = fr[0][te]; cm = plt.get_cmap("inferno")(img / 255.0); cm[..., 3] = np.clip(img / 160.0, 0, 0.85)
        print(te, "liquid", kk - C.OFF, "gas %.1f" % (tg - C.OFF), "shock axis %.0f" % zs, "liquid top %.1f" % C.facet_points(vof / f"facets_{kk:04d}.dat")[:, 0].max())
        for r in range(2):
            ax = fig.add_axes([X0 + c * cw, (y - (r + 1) * ch - r * 0.15) / FH, cw * 0.92, ch / FH])
            ax.imshow(sg, cmap="gray", vmin=0, vmax=1, extent=[-W, W, 0, Z], interpolation="bilinear")
            if r == 1: ax.imshow(cm, extent=ext, interpolation="bilinear")
            ax.imshow(ov, extent=e2)
            ax.set_xlim(-420, 420); ax.set_ylim(0, 500); ax.tick_params(labelsize=8)
            if r == 0: ax.set_title(f"{te} ns", fontsize=10); ax.set_xticklabels([])
            else: ax.set_xlabel("x (µm)")
            if c: ax.set_yticklabels([])
            else:
                ax.set_ylabel(("shadowgraph" if r == 0 else "shadowgraph\n+ emission") + "\nz (µm)"); ax.text(-0.30, 1.02, "bc"[r], transform=ax.transAxes, fontsize=13, weight="bold")
    a.out.parent.mkdir(parents=True, exist_ok=True); fig.savefig(a.out, dpi=a.dpi); print("wrote", a.out)


if __name__ == "__main__":
    main()
