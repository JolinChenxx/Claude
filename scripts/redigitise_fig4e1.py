"""Pixel re-digitisation of Fig. 4e1 'Top of spatter' (black squares, 12x12 px) from data/exp/paper/droplets_fig4e1.png.
Axes: frame left line x = 0 ns, label centres 200/400/600 ns; frame bottom y = 0, label centres 40/80/120/160 um.
Overlapping markers are separated by their visible square corners (listed explicitly)."""
import numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[1]
# marker centres (col, row), from connected components; blobs split by corners (see DECISIONS 2026-12-23)
px = [(134.5, 494.5), (139.5, 481.5), (152.5, 474.5), (169.5, 479.5), (181.5, 478.5), (193.5, 477.0), (216.5, 443.5), (234.5, 446.5),
      (251.5, 377.5), (274.5, 392.5), (284.5, 363.5), (314.5, 351.5), (315.5, 327.5), (352.5, 312.5), (381.5, 276.5), (381.5, 281.5),
      (392.5, 286.5), (427.5, 251.5), (432.5, 215.5), (452.0, 134.5), (497.5, 140.5), (508.5, 134.5), (564.5, 136.5)]
x0 = np.polyfit([134.0, 268.0, 402.0, 536.5], [0, 200, 400, 600], 1)     # label centres 168/302/436.5 + 100 px crop offset
y0 = np.polyfit([492.5, 404.0, 316.5, 228.5, 139.5], [0, 40, 80, 120, 160], 1)
rows = sorted((max(0.0, np.polyval(x0, c)), max(0.0, np.polyval(y0, r))) for c, r in px)
out = R / "data/exp/paper/spatter_top_fig4e1_px.csv"
out.write_text("# Fig. 4e1 'Top of spatter', pixel re-digitisation 2026-12-23 (scripts/redigitise_fig4e1.py). Reading uncertainty about\n"
               "# +-3 ns, +-2 um; the overlapping markers below 90 ns are less certain. Supersedes the visual reading in spatter_top_fig4e1.csv.\n"
               "t_ns,h_um\n" + "".join(f"{t:.0f},{h:.1f}\n" for t, h in rows))
a = np.array(rows); print(np.round(a, 1).tolist())
m = (a[:, 0] >= 130) & (a[:, 0] <= 446)
print("OLS 130-446 ns: %.1f m/s, n=%d; residual sd %.1f um" % (np.polyfit(a[m, 0], a[m, 1], 1)[0] * 1e3, m.sum(), np.std(a[m, 1] - np.polyval(np.polyfit(a[m, 0], a[m, 1], 1), a[m, 0]))))
m2 = a[:, 0] >= 470; print("plateau", a[m2].round(1).tolist(), "mean", a[m2, 1].mean().round(1))
for n in "XF":
    b = np.genfromtxt(R / f"results/P2_AUDIT/{n}_L13_mC_crown.log", names=True); t = b["t_ns"] - 28
    q = a[(a[:, 0] >= 90) & (a[:, 0] <= 645)]
    print(n, "RMSE 90-645 %.1f" % np.sqrt(np.mean((np.interp(q[:, 0], t, b["H_um"]) - q[:, 1]) ** 2)))
