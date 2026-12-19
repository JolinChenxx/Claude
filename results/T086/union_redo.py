from pathlib import Path
import json
import numpy as np

ROOT = Path(r"D:\sim_runs\T085")
OUT = Path(r"results\T086\union_postdown_metrics.json")
CASES = {"it15": ["it15_x.npz", "it15_latep.npz", "it15_full_a8.npz"],
         "it16": ["it16_x.npz", "it16_latep.npz", "it16_full_a8.npz"]}
THRESHOLDS = {"PE block 337.91 MPa": 337.91e6 * (1.0 - 1e-12),
              "0.9 Tc landmark 202.85 MPa": 202.85e6}
WINDOW_S = 5e-9

def areas(r):
    dr = float(np.median(np.diff(r)))
    edges = np.r_[max(0.0, r[0] - dr/2), (r[:-1] + r[1:])/2, r[-1] + dr/2]
    return np.pi * (edges[1:]**2 - edges[:-1]**2)

def integrate(path):
    with np.load(path) as z:
        t, r = z["t"], z["r"]
        p, q = z["pwall_applied"], z["mdot_pe"]
    if p.shape != q.shape or p.shape != (t.size, r.size):
        raise ValueError(f"inconsistent dimensions: {path}")
    a = areas(r)
    dt = np.diff(t)
    total_by_ring = np.trapezoid(q, t, axis=0) * a
    total = float(total_by_ring.sum())
    result = {"file": str(path), "t_start_ns": float(t[0]*1e9), "t_stop_ns": float(t[-1]*1e9),
              "total_pe_kg": total, "thresholds": {}}
    right_t = t[1:]
    for label, threshold in THRESHOLDS.items():
        blocked = p >= threshold
        down = [np.flatnonzero(blocked[:-1, k] & ~blocked[1:, k]) + 1 for k in range(r.size)]
        union = np.zeros((t.size-1, r.size), dtype=bool)
        repeated_by_ring = np.zeros(r.size)
        for k, inds in enumerate(down):
            for i in inds:
                use = (right_t >= t[i]) & (right_t < t[i] + WINDOW_S)
                union[:, k] |= use
                repeated_by_ring[k] += float(np.sum(q[1:, k][use] * dt[use]) * a[k])
        union_by_ring = np.sum(q[1:] * dt[:, None] * union, axis=0) * a
        result["thresholds"][label] = {
            "threshold_pa": float(threshold),
            "upcrossings_per_ring": np.sum((~blocked[:-1]) & blocked[1:], axis=0).astype(int).tolist(),
            "downcrossings_per_ring": [int(x.size) for x in down],
            "union_postdown_pe_kg": float(union_by_ring.sum()),
            "union_postdown_pct_of_own_total": float(100*union_by_ring.sum()/total) if total else None,
            "repeated_event_windows_pe_kg": float(repeated_by_ring.sum()),
            "repeated_event_windows_pct_of_own_total": float(100*repeated_by_ring.sum()/total) if total else None,
            "union_by_ring_kg": union_by_ring.tolist(),
            "repeated_by_ring_kg": repeated_by_ring.tolist(),
        }
    return result

all_results = {}
for member, files in CASES.items():
    for suffix in files:
        label = suffix.split("_", 1)[1].removesuffix(".npz")
        all_results[f"{member}_{label}"] = integrate(ROOT / suffix)
OUT.write_text(json.dumps(all_results, indent=2) + "\n", encoding="utf-8")
for key, row in all_results.items():
    print(f"{key}: PE_total={row['total_pe_kg']:.9e} kg")
    for name, v in row["thresholds"].items():
        print(f"  {name}: down={sum(v['downcrossings_per_ring'])}, union={v['union_postdown_pe_kg']:.9e} kg ({v['union_postdown_pct_of_own_total']:.4f}%), repeated={v['repeated_event_windows_pe_kg']:.9e} kg ({v['repeated_event_windows_pct_of_own_total']:.4f}%)")
print(f"JSON: {OUT}")