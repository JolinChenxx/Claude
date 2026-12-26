"""Plume comparison sheet: experiment on top, one row per run, simulated camera images at the experimental times.

    python scripts/paper_plume_sheet.py [--runs it15 C1 S1=folder ...] [--times 80 150 ...] [--out results/PAPER_1228/plume_sheet.pdf]

One imaging chain for every run (lipsim.image.camera, as in lipsim.image.run): frames_b_sa.npz (band b, self-absorbed,
10 ns gate, +28 ns clock) -> registered high-fluence defocus -> one gain per run, set by the registered rule (summed
signal of the 300 ns frame equals the experiment's) -> clipped to 0-255. The colour scale is 0-255 for all rows. There is
no per-run option. metrics_b_sa_high.csv, where archived, must agree with the images drawn here.
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml
from PIL import Image

import paper_runs as pr
import paperstyle as ps

sys.path.insert(0, str(pr.REPO / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.image import camera  # noqa: E402

TREF = P.get("t_ref_norm") * 1e9 if P.get("t_ref_norm") < 1 else P.get("t_ref_norm")
DEFOCUS = P.get("defocus_um_scenarios")["high"]
TIMES = [20, 80, 150, 200, 250, 300, 400, 500, 630, 730]     # subset of the published frames; --times all for every frame


def camera_series(run, times=None):
    """({t: 8-bit image}, gain, um per px); frames that were not rendered are absent."""
    d = np.load(run["frames"]); um = float(d["um_per_px"]); t = d["t_ns"].astype(float); rad = d["radiance"]
    em = pr.exp_metrics(); ok = [i for i in range(len(t)) if np.isfinite(rad[i]).all()]
    if not ok or min(abs(t[ok] - TREF)) > 0:
        raise SystemExit(f"{run['key']}: no {TREF:.0f} ns frame, the registered gain rule cannot be applied")
    blur = {t[i]: camera.blur(rad[i], um, DEFOCUS) for i in ok}
    gain = camera.gain_for_reference(blur[TREF], float(np.interp(TREF, em.index, em.L)))
    img = {k: camera.to_8bit(v, gain) for k, v in blur.items()}
    if "metrics" in run:
        m = pr.table(run["metrics"]).set_index("t_ns")
        bad = [k for k in img if k in m.index and int((img[k] >= 250).sum()) != int(m.n_sat[k])]
        print(f"{run['key']}: gain {gain:.6g}; saturated-pixel counts differ from the archived metrics at {bad or 'no frame'}")
    return img, gain, um


def exp_frame(t):
    p = pr.REPO / f"data/exp/frames/high/t{int(t):04d}ns.png"
    return np.asarray(Image.open(p).convert("L"), float)


def show(ax, img):
    im = ax.imshow(img, cmap="inferno", vmin=0, vmax=255, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    return im


def scalebar(ax, shape, um, length=200):
    h, w = shape
    ax.plot([w - 6 - length / um, w - 6], [h - 6, h - 6], color="w", lw=1.2)
    ax.text(w - 4, h - 9, f"{length} µm", color="w", fontsize=6, ha="right", va="bottom")


def sheet_label(run):
    """Label the archived exchange interval without changing shared figure labels."""
    key = run["key"]
    if key == "it15":
        return "Prescribed source,\nbulk conduction\ndefect"
    if not key.startswith("S") or key[1:2] not in tuple("12345"):
        return run["label"]
    interval = 0.05 / 2 ** (int(key[1]) - 1)
    if "W-" in key:
        variant = "wall jump, " + ("low α" if key.endswith("-lo") else "high α")
    else:
        variant = "rebuilt droplets" if key.endswith("r") else "original droplets"
    return f"{interval:g} ns,\n{variant}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="+", default=pr.DEFAULT)
    ap.add_argument("--times", nargs="+", default=TIMES)
    ap.add_argument("--out", type=Path, default=pr.REPO / "results/PAPER_1228/plume_sheet.pdf")
    a = ap.parse_args(argv)
    every = sorted(int(f.stem[1:5]) for f in (pr.REPO / "data/exp/frames/high").glob("t*ns.png"))
    times = every if a.times == ["all"] else [float(t) for t in a.times]
    if set(times) - set(every):
        raise SystemExit(f"no published frame at {sorted(set(times) - set(every))} ns")
    ps.apply()
    runs = [r for r in pr.existing(a.runs, ("frames",))]
    ncol = min(len(times), 10); blocks = [times[i:i + ncol] for i in range(0, len(times), ncol)]
    W = 175.0; x0 = 24.0; right = 14.0; g = 0.8; fw = (W - x0 - right - (ncol - 1) * g) / ncol
    fh = fw * exp_frame(300).shape[0] / exp_frame(300).shape[1]
    nr = 1 + len(runs); bh = nr * (fh + g) + 5.0; H = len(blocks) * bh + 2
    fig = plt.figure(figsize=(W * ps.MM, H * ps.MM))
    mm = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
    rows = [("Experiment", {t: exp_frame(t) for t in times})]
    um = float(np.load(runs[0]["frames"])["um_per_px"]) if runs else 10.72
    for r in runs:
        img, _, _ = camera_series(r); rows.append((sheet_label(r), img))
    im = None
    for b, ts in enumerate(blocks):
        top = H - b * bh - 5.0
        for j, (lab, imgs) in enumerate(rows):
            y = top - (j + 1) * fh - j * g
            fig.text((x0 - 1.5) / W, (y + fh / 2) / H, lab.replace(", ", ",\n"), ha="right", va="center", fontsize=6.2)
            for i, t in enumerate(ts):
                ax = mm(x0 + i * (fw + g), y, fw, fh)
                if t in imgs:
                    im = show(ax, imgs[t])
                else:
                    ax.set_facecolor("0.93"); ax.set_xticks([]); ax.set_yticks([])
                    ax.text(0.5, 0.5, "no frame", transform=ax.transAxes, ha="center", va="center", fontsize=6, color="0.4")
                if j == 0:
                    ax.set_title(f"{t:g} ns", fontsize=6.5, pad=2)
                if b == j == 0 and i == len(ts) - 1:
                    scalebar(ax, imgs[t].shape, um)
    y1 = H - 5.0; hh = min(nr * (fh + g) - g, 45.0)
    cb = fig.colorbar(im, cax=mm(W - right + 2, y1 - hh, 2.0, hh)); cb.set_ticks([0, 100, 200, 255]); cb.ax.tick_params(labelsize=6)
    cb.set_label("Camera level (8 bit)", fontsize=6, labelpad=3)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(a.out.with_suffix(".png"), dpi=300); print("wrote", a.out)


if __name__ == "__main__":
    main()
