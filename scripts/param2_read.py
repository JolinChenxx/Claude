"""PARAM-2 reading (PREREG_v0, 'PARAM-2' and amendment 1), written before any shock, energy share or image of T_r2 or Lstar_r2 was read.

    python3 scripts/param2_read.py T_r2 Lstar_r2 [--out results/PARAM2_1225/READING.md]

Reads results/PARAM2_1225/<member>/{budget,shock_track,metrics_b_sa_high}.csv and the same files of S4r. Standard library only.
Whether a member is qualified is decided by its gates in STATUS.md, not here. Clock: experiment = solver - 28 ns.
"""
import argparse
import csv
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REF = REPO / "results/SYNC_1223/S4r"
OFF, WINDOW, N_SHOCK = 28.0, (175.1, 756.1), 15   # registered
SHOCK_MAX, SHARE_MAX = 0.10, 0.05                 # registered


def rows(path):
    with open(path, encoding="utf-8-sig") as f:
        out = []
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            try:
                out.append({k: float(v) if v not in ("", None) else math.nan for k, v in r.items()})
            except ValueError:
                pass
    return out


def interp(t, x, y):
    if not x[0] <= t <= x[-1]:
        raise SystemExit(f"{t} ns is outside {x[0]} to {x[-1]} ns; no extrapolation")
    i = next(i for i, v in enumerate(x) if v >= t)
    return y[i] if x[i] == t else y[i - 1] + (y[i] - y[i - 1]) * (t - x[i - 1]) / (x[i] - x[i - 1])


def shock_rmse(d):
    with open(REPO / "data/exp/curves/fig3d_shock.csv", encoding="utf-8") as f:
        e = [(float(r["t_ns"]), float(r["R_um"])) for r in csv.DictReader(x for x in f if not x.startswith("#")) if r["fluence"] == "high"]
    e = [p for p in e if WINDOW[0] <= p[0] <= WINDOW[1]]
    assert len(e) == N_SHOCK, len(e)
    s = [(r["t_ns"] - OFF, r["R_axis_um"]) for r in rows(d / "shock_track.csv") if math.isfinite(r["R_axis_um"])]
    x, y = zip(*sorted(s))
    return math.sqrt(sum(math.log(interp(t, x, y) / R) ** 2 for t, R in e) / len(e))


def budget(d):
    b = rows(d / "budget.csv")[-1]
    assert abs(b["t_ns"] - 800) < 0.01, b["t_ns"]
    q = {"gas fraction": b["E_gas_abs"] / b["E_inc"], "target fraction": b["E_targ_abs"] / b["E_inc"], "escaped fraction": b["E_esc"] / b["E_inc"],
         "wall heat (uJ)": b["E_wall"] * 1e6, "radiation (uJ)": b["E_rad"] * 1e6}
    m = {"evaporation, gross, SI ledger definition (ng)": (b["M_src"] - b["M_pe"] + b["M_recondensed"]) * 1e12,
         "phase-explosion mass (ng)": b["M_pe"] * 1e12, "copper in gas (ng)": b["M_Cu"] * 1e12}
    return q, m


def camera(d):
    m = {r["t_ns"]: r for r in rows(d / "metrics_b_sa_high.csv")}
    p = [(t, math.log(r["L"])) for t, r in m.items() if 300 <= t <= 630 and r["L"] > 0]
    tm, zm = sum(t for t, _ in p) / len(p), sum(z for _, z in p) / len(p)
    k = sum((t - tm) * (z - zm) for t, z in p) / sum((t - tm) ** 2 for t, _ in p)
    return {"decay time 300-630 ns (ns)": -1 / k, "image height sigma_z at 300 ns (um)": math.sqrt(m[300]["sigma_z2_um2"]),
            "saturated pixels at 80 ns": m[80]["n_sat"], "saturated pixels at 200 ns": m[200]["n_sat"],
            "camera signal at 80 ns": m[80]["L"], "camera signal at 200 ns": m[200]["L"], "camera signal at 300 ns": m[300]["L"]}


def read(name, ref):
    d = REPO / "results/PARAM2_1225" / name
    s0, (q0, m0), c0 = ref
    s, (q, m), c = shock_rmse(d), budget(d), camera(d)
    line = lambda k, a, b, v="": f"| {k} | {a:.5g} | {b:.5g} | {100 * (b / a - 1):+.2f}% | {v} |"
    ok = lambda v: "holds" if v else "does not hold"
    share = {k: abs(q[k] / q0[k] - 1) < SHARE_MAX for k in q}
    qual = {"gas absorption > target absorption": q["gas fraction"] > q["target fraction"],
            "escaped > target absorption": q["escaped fraction"] > q["target fraction"],
            "wall heat > radiation": q["wall heat (uJ)"] > q["radiation (uJ)"]}
    out = [f"## {name}", "", f"- Shock ({N_SHOCK} points): **{ok(s <= SHOCK_MAX)}**, ln-RMSE {s:.5f} (limit {SHOCK_MAX}; S4r {s0:.5f}, change {s - s0:+.5f}).",
           f"- Energy shares within {SHARE_MAX:.0%} of S4r: **{ok(all(share.values()))}**.",
           f"- Qualitative partition: **{ok(all(qual.values()))}** ({'; '.join(f'{k}: {v}' for k, v in qual.items())}).", "",
           "| Quantity at 800 ns solver time | S4r | " + name + " | Change | Registered limit 5% |", "|---|---|---|---|---|"]
    out += [line(k, q0[k], q[k], "within" if share[k] else "outside") for k in q]
    out += [line(k, m0[k], m[k]) for k in m] + [line(k, c0[k], c[k]) for k in c if c0[k]]
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("members", nargs="*"); ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    ref = shock_rmse(REF), budget(REF), camera(REF)
    print("S4r", ref)
    if a.members:
        t = "# PARAM-2 reading\n\nWritten by `scripts/param2_read.py`; do not edit by hand. Valid only for members qualified in STATUS.md.\n\n" + "\n\n".join(read(m, ref) for m in a.members) + "\n"
        print(t)
        if a.out:
            a.out.write_text(t, encoding="utf-8")
