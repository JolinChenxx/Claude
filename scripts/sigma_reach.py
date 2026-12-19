"""Forward-model reachability of sigma_z (review_1203 R1; diagnostic, imaging only, nothing enters a run).

Uses a model run's unblurred band-b frames (frames_b_sa.npz, already on the S4 pixel grid with the target at the frame's face row)
and the same blur (high defocus, 500 um -> disk R 218 um), gain rule and frame_metrics as the production imaging, then:
 A. the model frames as they are (must reproduce metrics_b_sa_high.csv);
 B. the same frames with all light below z_cut removed (z_cut = 25/50/75/100 um above the face): how far can a near-face dark gap
    alone raise sigma_z?
 C. synthetic detached sources: uniform ellipsoid of half-height a_z centred at z0 with the model sigma_x-width,
    for a grid of (z0, a_z): which sigma_z values are reachable at all with this PSF, frame and mask?
    python scripts/sigma_reach.py <image_set_dir> [--t 80 150 300]
"""
from __future__ import annotations
import argparse, sys
from dataclasses import asdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.image import camera  # noqa: E402
from lipsim.pipeline.metrics import frame_metrics  # noqa: E402

DEFOCUS_HIGH = 500.0  # reg: defocus_um_scenarios high (S4 calibration)


def face_row(fr):
    """lowest row with any light in the unblurred model frame (light is zeroed below the target)."""
    rows = np.where(fr.sum(1) > 0)[0]
    return int(rows.max())


def metrics(frame, um, G):
    m = asdict(frame_metrics(camera.to_8bit(camera.blur(frame, um, DEFOCUS_HIGH), G), 0.0, um))
    return np.sqrt(m["sigma_z2_um2"]), np.sqrt(m["sigma_x2_um2"]), m["zc_um"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("image_set", type=Path)
    ap.add_argument("--t", type=float, nargs="+", default=[80, 150, 300])
    a = ap.parse_args(argv)
    d = np.load(a.image_set / "frames_b_sa.npz")
    T, F, um = d["t_ns"], d["radiance"], float(d["um_per_px"])
    i150 = int(np.argmin(np.abs(T - 150)))
    G = None
    import pandas as pd
    ref = pd.read_csv(a.image_set / "metrics_b_sa_high.csv").set_index("t_ns")
    for t in a.t:
        k = int(np.argmin(np.abs(T - t))); fr = F[k]
        fb = camera.blur(F[i150], um, DEFOCUS_HIGH)
        exp_L = 1.0  # gain is set per series on the 150 ns frame; reproduce it from the reference L
        G = float(ref.L.loc[T[i150]]) / max(np.where(camera.to_8bit(fb, 1.0) >= 0, fb, 0).sum(), 1e-300) if G is None else G
        h, w = fr.shape
        fz = face_row(fr)
        z_um = (fz - np.arange(h)) * um            # height of each row above the face
        sz, sx, zc = metrics(fr, um, G)
        print(f"t={T[k]:.0f}  A model: sz {sz:.0f} sx {sx:.0f} zc {zc:.0f}  (ref csv sz {np.sqrt(ref.sigma_z2_um2.loc[T[k]]):.0f})  face row {fz}/{h}")
        for zcut in (25, 50, 75, 100):
            f2 = fr * (z_um[:, None] >= zcut)
            f2 *= fr.sum() / max(f2.sum(), 1e-300)
            s2, x2, c2 = metrics(f2, um, G)
            print(f"      B dark gap below {zcut:3d} um: sz {s2:.0f} sx {x2:.0f} zc {c2:.0f}")
    # C: synthetic sources, flux equal to the 150 ns model frame
    fr = F[i150]; h, w = fr.shape; fz = face_row(fr)
    z_um = (fz - np.arange(h)) * um; x_um = (np.arange(w) - (w - 1) / 2) * um
    ax_x = 60.0  # um half-width (ellipsoid), roughly the unblurred model width
    print("C synthetic uniform ellipsoid (a_x 60 um): rows z0, cols a_z -> sigma_z (sigma_x)")
    for z0 in (0, 50, 100, 150, 200, 250):
        line = []
        for az in (20, 50, 100, 150):
            src = ((z_um[:, None] - z0) / az) ** 2 + (x_um[None, :] / ax_x) ** 2 <= 1.0
            src = src & (z_um[:, None] >= 0)
            if not src.any():
                line.append("   -   "); continue
            f = src * (fr.sum() / src.sum())
            s, x, c = metrics(f, um, G)
            line.append(f"{s:4.0f}({x:3.0f})")
        print(f"   z0 {z0:3d}: " + "  ".join(line))


if __name__ == "__main__":
    main()
