"""W2 (panel 1216): the share of the laser beam whose first hit is liquid raised above the original face.

    python scripts/laser_interception.py results/T102/vof/X results/T102/vof/F

Inputs and assumptions:
- Beam: registry D_beam_high = 22 um (1/e^2 diameter, so w = 11 um) and tau_fwhm = 60 ns, Gaussian. t0 is at 10% of
  the peak on the leading edge, so the peak is at 54.7 ns (solver clock).
- Liquid: VOF facets every 10 ns. For each radius r (0.25 um bins), zmax(r) is the highest liquid point. The beam
  is intercepted at r when zmax(r) > h; h = 0.5, 1 and 2 um are reported.
- Output: the fraction intercepted, weighted by pulse power and by I(r) 2 pi r.
The intercepted light still lands on target liquid, a few um from the floor. The effect is a source-location shift,
not a loss.
"""
import sys
from pathlib import Path

import numpy as np

W, SIG, TP = 11.0, 60 / 2.3548, 54.7


def zmax_r(path, r):
    pts = np.array([l.split() for l in Path(path).read_text().splitlines() if l.strip()], float)
    out = np.full(len(r), -1e9)
    if len(pts):
        idx = np.clip((pts[:, 1] / 0.25).astype(int), 0, len(r) - 1)
        np.maximum.at(out, idx, pts[:, 0])
    return out


r = np.arange(0, 40, 0.25) + 0.125
I = np.exp(-2 * r ** 2 / W ** 2) * 2 * np.pi * r
for vof in sys.argv[1:]:
    tot, acc = 0.0, {0.5: 0.0, 1.0: 0.0, 2.0: 0.0}
    for t in range(0, 140, 10):
        f = Path(vof) / f"facets_{t:04d}.dat"
        if not f.exists():
            continue
        P = np.exp(-0.5 * ((t - TP) / SIG) ** 2)
        zm = zmax_r(f, r)
        tot += P
        for h in acc:
            acc[h] += P * float((I * (zm > h)).sum() / I.sum())
    print(vof, {h: round(v / tot, 3) for h, v in acc.items()})
