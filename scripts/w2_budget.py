"""W2: plasma -> liquid interaction budget along the VOF surfaces (PREREG_v0.md "W2", registered 2026-12-17 08:30).

    python scripts/w2_budget.py --vof results/T104/vof/X_mC --label "X mode C" --out results/T105/X_mC

One-way diagnostic: the it15 gas state (T100 snapshots) is sampled at the midpoint of each above-face VOF facet
segment (z_V > 0.5 um), in the PLUTO frame z_P = z_V + D_P(t). Heat-flux brackets K_lo/K_up/S_lo/S_up, energy-limited
evaporation, the leading set (z_V >= H_any - 10.72 um) and its evaporated depth versus V/A, and the decisions
E-kill / Cu-branch / exchange omission, as registered, with W2 amendment 1 (astra 1217-A): instantaneous leading-set
integral, screening scope, containing-cell sampling, analytic ring mask only (tr2 is not a wall), two Cu denominators,
cumulative histories, pressure impulse, and the sensitivities S_lo_n (neutral-only kinetic) and S_up_norad.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
K_B, AMU, EV, SIG = 1.380649e-23, 1.66053907e-27, 1.602176634e-19, 5.670374e-8
M_CU, M_AIR = 63.546 * AMU, 28.96 * AMU
E_I = 7.73 * EV
RHO_L = 8000.0
H_EV = {"gen": 4.73e6, "nom": 5.46e6}            # J/kg: L_v at T_b (generous); + c_p (T_b - T_m) (nominal)
SNAP_T = (108, 178, 188, 208, 228, 238, 278, 328, 358, 528, 788)
UMPX = 10.72
OFF = 28.0
BR = {"K_lo": dict(a=0.65, g=0.0, b=0.0, rad=0.0, fvs=1.0), "K_up": dict(a=1.0, g=0.0, b=0.0, rad=0.0, fvs=1.0),
      "S_lo": dict(a=0.65, g=6.5, b=0.85, rad=0.0, fvs=np.log(2.0)), "S_up": dict(a=1.0, g=8.5, b=1.0, rad=1.0, fvs=1.0),
      "S_lo_n": dict(a=0.65, g=6.5, b=0.85, rad=0.0, fvs=np.log(2.0), neutral=True),
      "S_up_norad": dict(a=1.0, g=8.5, b=1.0, rad=0.0, fvs=1.0)}
NAMES = ("K_lo", "K_up", "S_lo", "S_up", "S_lo_n", "S_up_norad")


def facets(path):
    """Segments (z1, r1, z2, r2) from a Basilisk facets file (pairs of points, blank-line separated)."""
    segs, cur = [], []
    for ln in Path(path).read_text().splitlines():
        if not ln.strip():
            if len(cur) == 2:
                segs.append(cur[0] + cur[1])
            cur = []
            continue
        cur.append([float(v) for v in ln.split()[:2]])
    if len(cur) == 2:
        segs.append(cur[0] + cur[1])
    return np.array(segs) if segs else np.zeros((0, 4))


def pieces(path):
    if not Path(path).exists():
        return None
    rows = [ln.split() for ln in Path(path).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    return np.array(rows, float) if rows else np.zeros((0, 8))    # label V z r uz ur a_eq pool


def crater():
    c = np.loadtxt(REPO / "results/T078/it15_setup/lip_tables/crater.txt")
    return c[:, 0], c[:, 1], c[:, 2]


def nearest_snapshot(vof: Path, t_solver: float):
    ks = sorted(int(p.stem.split("_")[1]) for p in vof.glob("facets_*.dat"))
    k = min(ks, key=lambda v: abs(v - t_solver))
    return k


def faces(c):
    e = np.empty(len(c) + 1)
    e[1:-1] = 0.5 * (c[1:] + c[:-1])
    e[0], e[-1] = c[0] - (e[1] - c[0]), c[-1] + (c[-1] - e[-2])
    return e


def sample(snap, zP, r, D, R):
    """Gas state of the cell containing (zP, r) (cell faces); cells inside the analytic it15 ring (or below z = 0) are
    invalid -> nearest valid cell centre within a Euclidean 2 um, else dropped. tr2 is not a wall flag (amendment 1)."""
    z_um, r_um = snap["z_um"], snap["r_um"]
    ez, er = faces(z_um), faces(r_um)
    iz = np.clip(np.searchsorted(ez, zP) - 1, 0, len(z_um) - 1)
    ir = np.clip(np.searchsorted(er, r) - 1, 0, len(r_um) - 1)

    def bad(zz, rr):
        return ((D > 0) & (R > 0) & (zz < D) & (rr >= R) & (rr < R + max(D, 0.5))) | (zz < 0)

    b = bad(z_um[iz], r_um[ir])
    ok = ~b
    for n in np.nonzero(b)[0]:
        zs = np.nonzero(np.abs(z_um - zP[n]) <= 2.0)[0]
        rs = np.nonzero(np.abs(r_um - r[n]) <= 2.0)[0]
        if len(zs) == 0 or len(rs) == 0:
            continue
        ZZ, RR = np.meshgrid(z_um[zs], r_um[rs], indexing="ij")
        d = np.hypot(ZZ - zP[n], RR - r[n])
        d[bad(ZZ, RR) | (d > 2.0)] = np.inf
        if np.isfinite(d).any():
            a, b2 = np.unravel_index(np.argmin(d), d.shape)
            iz[n], ir[n] = zs[a], rs[b2]
            ok[n] = True
    g = {k: snap[k][iz, ir] for k in ("rho", "T", "ne", "tr1", "prs")}
    return g, ok


def cu_inventory_ng(snap):
    """Contemporaneous plume Cu inventory: integral of rho * tr1 over the full cylindrical grid (ng)."""
    ez, er = faces(snap["z_um"]) * 1e-6, faces(snap["r_um"]) * 1e-6
    dV = np.diff(ez)[:, None] * (np.pi * np.diff(er ** 2))[None, :]
    return float((snap["rho"] * np.clip(snap["tr1"], 0, 1) * dV).sum() * 1e12)


def q_brackets(g):
    T, rho, Y = g["T"], g["rho"], np.clip(g["tr1"], 0, 1)
    mbar = 1.0 / (Y / M_CU + (1 - Y) / M_AIR)
    nh = rho / mbar
    ni = np.minimum(g["ne"], nh)
    vbar = np.sqrt(8 * K_B * T / (np.pi * mbar))
    cs = np.sqrt(2 * K_B * T / mbar)
    qkin = 0.25 * nh * vbar * 2 * K_B * T
    out = {}
    qkin_n = 0.25 * np.maximum(nh - ni, 0) * vbar * 2 * K_B * T
    for name, b in BR.items():
        q = b["a"] * (qkin_n if b.get("neutral") else qkin) + b["g"] * ni * cs * K_B * T + b["b"] * ni * cs * E_I
        out[name] = q * b["fvs"] + b["rad"] * SIG * T ** 4
    out["rad_only"] = SIG * T ** 4
    return out


def piece_of(mid, pc):
    """Index of the detached piece a facet midpoint belongs to (within a_eq + 0.25 um of its centroid), else -1."""
    if pc is None or len(pc) == 0:
        return np.full(len(mid), -1)
    det = np.nonzero(pc[:, 7] == 0)[0]
    lab = np.full(len(mid), -1)
    best = np.full(len(mid), np.inf)
    for i in det:
        d = np.hypot(mid[:, 0] - pc[i, 2], mid[:, 1] - pc[i, 3])
        m = (d <= pc[i, 6] + 0.25) & (d < best)
        lab[m], best[m] = i, d[m]
    return lab


def v_over_a(pc, i):
    V, r0, aeq = pc[i, 1], pc[i, 3], max(pc[i, 6], 0.05)
    if r0 < 2 * aeq:
        return aeq / 3.0
    at = np.sqrt(V / (2 * np.pi ** 2 * r0))
    rd = (3 * V / max(1, round(2 * np.pi * r0 / (9.02 * at))) / (4 * np.pi)) ** (1 / 3)
    return min(at / 2.0, rd / 3.0)          # the thinner of the intact tube and its drops (generous to removal)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vof", type=Path, required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    tc, Dc, Rc = crater()
    log = np.genfromtxt(a.vof / "crown.log", names=True)
    rows = []
    for ts in SNAP_T:
        snap = np.load(REPO / f"results/T100/it15_snap_{ts}.npz")
        tn = float(snap["t_ns"])
        k = nearest_snapshot(a.vof, tn)
        S = facets(a.vof / f"facets_{k:04d}.dat")
        mid = np.c_[(S[:, 0] + S[:, 2]) / 2, (S[:, 1] + S[:, 3]) / 2]
        ds = np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1])
        keep = mid[:, 0] > 0.5
        mid, ds = mid[keep], ds[keep]
        dA = 2 * np.pi * mid[:, 1] * ds * 1e-12                     # m^2
        D, R = np.interp(tn, tc, Dc), np.interp(tn, tc, Rc)
        g, ok = sample(snap, mid[:, 0] + D, mid[:, 1], D, R)
        q = q_brackets(g)
        A = dA.sum()
        row = log[np.argmin(abs(log["t_ns"] - k))]
        Hany = float(row["H_um"])
        lead = (mid[:, 0] >= Hany - UMPX) & ok
        lw = dA * lead
        pc = pieces(a.vof / f"pieces_{k:04d}.dat")
        lab = piece_of(mid, pc)
        llab = sorted(set(lab[lead].tolist()))
        det = [i for i in llab if i >= 0]
        if pc is not None and det:
            va_min = min(v_over_a(pc, i) for i in det) if all(i >= 0 for i in llab) else min([v_over_a(pc, i) for i in det] + [0.125])
            itop = max(det, key=lambda i: pc[i, 2])
            va_top, z_top = v_over_a(pc, itop), float(pc[itop, 2])
            src = "detached" if all(i >= 0 for i in llab) else "mixed (attached edge 0.125)"
        else:
            va_min = va_top = 0.125
            z_top = np.nan
            src = "attached edge 0.125" if pc is not None else "no pieces file: cell size 0.125"
        dp = (g["prs"] - 0.101325) * 1e6                             # Pa
        rec = dict(t_snap_ns=tn, vof_k=k, A_um2=A * 1e12, A_bad_frac=float(dA[~ok].sum() / A) if A > 0 else 0.0,
                   H_any=Hany, M_above_ng=float(row["M_ej_ng"]), cu_inventory_ng=cu_inventory_ng(snap),
                   lead_A_um2=float(lw.sum() * 1e12), lead_VA_min_um=va_min, lead_VA_top_um=va_top, lead_top_piece_z=z_top,
                   lead_VA_src=src, lead_dp_Pa=float(np.average(dp, weights=lw)) if lw.sum() > 0 else 0.0)
        for name in NAMES + ("rad_only",):
            qq = np.where(ok, q[name], 0.0)
            rec[f"P_{name}_W"] = float((qq * dA).sum())
            rec[f"Plead_{name}_W"] = float((qq * lw).sum())
            rec[f"qlead_{name}"] = float((qq * lw).sum() / lw.sum()) if lw.sum() > 0 else 0.0
        rows.append(rec)
        print(f"t {tn:6.1f} k {k} A {A*1e12:8.0f} bad {rec['A_bad_frac']:.3f} H {Hany:6.1f} leadA {rec['lead_A_um2']:7.1f} "
              f"V/A min {va_min:.3f} top {va_top:.3f} ({src}) Cu_inv {rec['cu_inventory_ng']:.3f} "
              f"qlead S_lo {rec['qlead_S_lo']:.3g} S_up {rec['qlead_S_up']:.3g}")
    t = np.array([r["t_snap_ns"] for r in rows]) * 1e-9

    def cum(y):
        y = np.asarray(y, float)
        return np.concatenate([[0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(t))])

    i528 = int(np.argmin(abs(t * 1e9 - 528)))
    res = {"label": a.label, "vof": str(a.vof), "amendment": "W2 amendment 1 (astra 1217-A)", "rows": rows,
           "t_ns": (t * 1e9).tolist(), "histories": {}, "at_528": {}, "decisions": {}}
    for name in NAMES:
        E = cum([r[f"P_{name}_W"] for r in rows])
        El = cum([r[f"Plead_{name}_W"] for r in rows])
        Q = cum([r[f"qlead_{name}"] for r in rows])
        for h in ("gen", "nom"):
            key = f"{name}_{h}"
            res["histories"][key] = dict(capacity_ng=(E / H_EV[h] * 1e12).tolist(), lead_mass_ng=(El / H_EV[h] * 1e12).tolist(),
                                         lead_depth_um=(Q / (RHO_L * H_EV[h]) * 1e6).tolist())
            res["at_528"][key] = dict(capacity_ng=float(E[i528] / H_EV[h] * 1e12), lead_mass_ng=float(El[i528] / H_EV[h] * 1e12),
                                      lead_depth_um=float(Q[i528] / (RHO_L * H_EV[h]) * 1e6),
                                      pre108_constant_power_extrapolation_ng=float(rows[0][f"P_{name}_W"] * t[0] / H_EV[h] * 1e12))
    imp = cum([r["lead_dp_Pa"] for r in rows])
    va = rows[i528]
    res["pressure_impulse"] = dict(lead_impulse_Pa_s_528=float(imp[i528]),
                                   dv_mps_on_VA_top=float(imp[i528] / (RHO_L * va["lead_VA_top_um"] * 1e-6)),
                                   note="informational; mode C already applies the gas pressure")
    void = bool(max(r["A_bad_frac"] for r in rows) > 0.2)
    d = lambda n: res["at_528"][f"{n}_gen"]["lead_depth_um"]
    res["decisions"]["void"] = void
    res["decisions"]["E_screen"] = dict(
        scope="sampled interval solver 108-528 ns; screening, area-mean dose of the instantaneous leading set",
        VA_min_um=va["lead_VA_min_um"], VA_top_um=va["lead_VA_top_um"],
        depth_um={n: d(n) for n in NAMES},
        removal_vs_min={n: bool(d(n) >= va["lead_VA_min_um"]) for n in NAMES},
        removal_vs_top={n: bool(d(n) >= va["lead_VA_top_um"]) for n in NAMES})
    ml = res["at_528"]["S_lo_gen"]["lead_mass_ng"]
    res["decisions"]["Cu_branch"] = dict(lead_mass_S_lo_ng=ml, triggered=bool(ml > 0.05 and not void))
    inv = min(0.3, rows[i528]["cu_inventory_ng"])
    cap = res["at_528"]["S_lo_gen"]["capacity_ng"]
    res["decisions"]["exchange_omission"] = dict(capacity_S_lo_ng=cap, denominators_ng=dict(source_estimate_low=0.3,
                                                 full_grid_inventory_528=rows[i528]["cu_inventory_ng"]),
                                                 threshold_ng=0.01 * inv, omit=bool(cap < 0.01 * inv and not void))
    (a.out / "w2_budget.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"at_528": {k: v for k, v in res["at_528"].items() if k.endswith("_gen")},
                      "pressure_impulse": res["pressure_impulse"], "decisions": res["decisions"]}, indent=1))


if __name__ == "__main__":
    main()
