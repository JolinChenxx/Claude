import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d

scorer = Path(r"D:\sim_tools\SYNC_1223_score_2126881a\scripts\score_sync.py")
spec = importlib.util.spec_from_file_location("score_sync", scorer)
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)

base = Path(r"D:\sim_runs\SYNC_1223")
results = Path(r"D:\Codex\2026-11-11\wo\outputs\Claude\results\SYNC_1223")
pairs = [
    ("S3r_S4r", "S3r_retry2_TDM51", "S4r_retry2_TDM51"),
    ("S4r_S5r", "S4r_retry2_TDM51", "completed/S5r_TDM51_0020"),
]

def diagnostic(label, coarse, fine):
    a, b = (base / run / "source" for run in (coarse, fine))
    with np.load(a / "target_source.npz") as x, np.load(b / "target_source.npz") as y:
        edges = x["t"] * 1e9
        r = x["r"]
        np.testing.assert_array_equal(r, y["r"])
    left, right = edges[:-1], edges[1:]
    mid = (left + right) / 2
    dt = float(np.median(np.diff(edges)))
    y1, p1 = score.lagged(a, edges)
    y2, p2 = score.lagged(b, edges)
    stored = json.loads((results / f"{label}_pair.json").read_text())
    values = {
        "Published pressure gate": stored["gates"]["pwall_rel_l2"]["value"],
        "Pressure used, coarser bins": score.norms(left, right, r, y1, p1, y2, p2)[0]["pwall_rel_l2"],
    }
    squared = (p1 - p2) ** 2
    total = squared.sum()
    bounds = (0, 20, 40, 60, 100, 200, 800)
    for lo, hi in zip(bounds, bounds[1:]):
        mask = (mid >= lo) & ((mid < hi) if hi < 800 else (mid <= hi))
        values[f"{lo}-{hi} ns share (%)"] = 100 * squared[mask].sum() / total
    for width in (0.5, 1, 2, 5, 10):
        size = round(width / dt)
        s1 = uniform_filter1d(p1, size, axis=0, mode="nearest")
        s2 = uniform_filter1d(p2, size, axis=0, mode="nearest")
        values[f"{width:g} ns mean"] = np.linalg.norm(s1 - s2) / max(np.linalg.norm(s2), score.R_MIN_PA)
    um = r * 1e6
    for name, mask in [
        ("r < 3 um", um < 3),
        ("3 <= r <= 8 um", (um >= 3) & (um <= 8)),
        ("r > 8 um", um > 8),
    ]:
        values[f"{name} share (%)"] = 100 * squared[:, mask].sum() / total
    return values

columns = [diagnostic(*pair) for pair in pairs]
print("| Measure | S3r/S4r | S4r/S5r |")
print("|---|---:|---:|")
for label in columns[0]:
    print(f"| {label} | {columns[0][label]:.6f} | {columns[1][label]:.6f} |")
