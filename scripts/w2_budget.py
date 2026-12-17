"""W2: plasma -> liquid interaction budget along the VOF surfaces (PREREG_v0.md "W2", registered 2026-12-17 08:30).

    python scripts/w2_budget.py --vof results/T104/vof/X_mC --label "X mode C" --out results/T105/X_mC

One-way diagnostic: the it15 gas state (T100 snapshots) is sampled at the midpoint of each above-face VOF facet
segment (z_V > 0.5 um), in the PLUTO frame z_P = z_V + D_P(t). Heat-flux brackets K_lo/K_up/S_lo/S_up, energy-limited
evaporation, the leading set (z_V >= H_any - 10.72 um) and its evaporated depth versus V/A, and the decisions
E-kill / Cu-branch / exchange omission, all exactly as registered.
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
      "S_lo": dict(a=0.65, g=6.5, b=0.85, rad=0.0, fvs=np.log(2.0)), "S_up": dict(a=1.0, g=8.5, b=1.0, rad=1.0, fvs=1.0)}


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


def sample(snap, zP, r, D, R):
    """Gas state at (zP, r); invalid cells (tr2 > 0.5 or inside the analytic ring) -> nearest valid within 2 um."""
    z_um, r_um = snap["z_um"], snap["r_um"]
    iz = np.clip(np.searchsorted(z_um, zP), 0, len(z_um) - 1)
    ir = np.clip(np.searchsorted(r_um, r), 0, len(r_um) - 1)
    iz = np.where((iz > 0) & (np.abs(z_um[iz - 1] - zP) < np.abs(z_um[iz] - zP)), iz - 1, iz)
    ir = np.where((ir > 0) & (np.abs(r_um[ir - 1] - r) < np.abs(r_um[ir] - r)), ir - 1, ir)

    def bad(i, j):
        zz, rr = z_um[i], r_um[j]
        ring = (D > 0) & (R > 0) & (zz < D) & (rr >= R) & (rr < R + max(D, 0.5))
        return (snap["tr2"][i, j] > 0.5) | ring | (zz < 0)

    b = bad(iz, ir)
    ok = ~b
    for n in np.nonzero(b)[0]:                         # nearest valid within 2 um
        zs = np.nonzero(np.abs(z_um - zP[n]) <= 2.0)[0]
        rs = np.nonzero(np.abs(r_um - r[n]) <= 2.0)[0]
        best, bd = None, 1e9
        for i in zs:
            for j in rs:
                if not bad(np.array(i), np.array(j)):
                    d = np.hypot(z_um[i] - zP[n], r_um[j] - r[n])
                    if d < bd:
                        best, bd = (i, j), d
        if best is not None:
            iz[n], ir[n] = best
            ok[n] = True
    g = {k: snap[k][iz, ir] for k in ("rho", "T", "ne", "tr1", "prs")}
    return g, ok


def q_brackets(g):
    T, rho, Y = g["T"], g["rho"], np.clip(g["tr1"], 0, 1)
    mbar = 1.0 / (Y / M_CU + (1 - Y) / M_AIR)
    nh = rho / mbar
    ni = np.minimum(g["ne"], nh)
    vbar = np.sqrt(8 * K_B * T / (np.pi * mbar))
    cs = np.sqrt(2 * K_B * T / mbar)
    qkin = 0.25 * nh * vbar * 2 * K_B * T
    out = {}
    for name, b in BR.items():
        q = b["a"] * qkin + b["g"] * ni * cs * K_B * T + b["b"] * ni * cs * E_I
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
        A_bad = dA[~ok].sum()
        row = log[np.argmin(abs(log["t_ns"] - k))]
        Hany = float(row["H_um"])
        lead = mid[:, 0] >= Hany - UMPX
        pc = pieces(a.vof / f"pieces_{k:04d}.dat")
        lab = piece_of(mid, pc)
        llab = lab[lead & ok]
        if pc is not None and len(llab) and (llab >= 0).all():
            va = min(v_over_a(pc, i) for i in set(llab.tolist()))
            va_src = "detached"
        elif pc is not None and len(llab) and (llab >= 0).any():
            va = min([v_over_a(pc, i) for i in set(llab[llab >= 0].tolist())] + [0.125])
            va_src = "mixed (attached edge 0.125)"
        else:
            va, va_src = 0.125, "attached edge 0.125" if pc is not None else "no pieces file: cell size 0.125"
        lw = dA * (lead & ok)
        rec = dict(t_snap_ns=tn, vof_k=k, A_um2=A * 1e12, A_bad_frac=A_bad / A if A > 0 else 0.0, H_any=Hany,
                   M_above_ng=float(row["M_ej_ng"]), lead_A_um2=lw.sum() * 1e12, lead_VA_um=va, lead_VA_src=va_src,
                   lead_dp_MPa=float(np.average(g["prs"] - 0.101325, weights=lw)) if lw.sum() > 0 else np.nan)
        for name in ("K_lo", "K_up", "S_lo", "S_up", "rad_only"):
            qq = np.where(ok, q[name], 0.0)
            rec[f"P_{name}_W"] = float((qq * dA).sum())
            rec[f"qlead_{name}"] = float(np.average(q[name], weights=lw)) if lw.sum() > 0 else 0.0
        rows.append(rec)
        print(f"t {tn:6.1f} k {k} A {A*1e12:9.1f} um2 bad {rec['A_bad_frac']:.3f} H {Hany:6.1f} lead V/A {va:.3f} ({va_src}) "
              f"qlead K_up {rec['qlead_K_up']:.3g} S_lo {rec['qlead_S_lo']:.3g} S_up {rec['qlead_S_up']:.3g} rad {rec['qlead_rad_only']:.3g}")
    t = np.array([r["t_snap_ns"] for r in rows]) * 1e-9
    res = {"label": a.label, "vof": str(a.vof), "rows": rows, "bounds": {}, "decisions": {}}
    i528 = int(np.argmin(abs(t * 1e9 - 528)))
    for name in ("K_lo", "K_up", "S_lo", "S_up"):
        P = np.array([r[f"P_{name}_W"] for r in rows])
        ql = np.array([r[f"qlead_{name}"] for r in rows])
        E = np.concatenate([[0], np.cumsum(0.5 * (P[1:] + P[:-1]) * np.diff(t))])
        Q = np.concatenate([[0], np.cumsum(0.5 * (ql[1:] + ql[:-1]) * np.diff(t))])
        pre = P[0] * t[0]
        for h in ("gen", "nom"):
            res["bounds"][f"{name}_{h}"] = dict(
                M_ev_ng_528=float(E[i528] / H_EV[h] * 1e12), M_ev_ng_788=float(E[-1] / H_EV[h] * 1e12),
                M_ev_ng_pre108_bound=float(pre / H_EV[h] * 1e12),
                delta_lead_um_528=float(Q[i528] / (RHO_L * H_EV[h]) * 1e6), delta_lead_um_788=float(Q[-1] / (RHO_L * H_EV[h]) * 1e6))
    va528 = rows[i528]["lead_VA_um"]
    bad_max = max(r["A_bad_frac"] for r in rows)
    dS_up = res["bounds"]["S_up_gen"]["delta_lead_um_528"]
    dS_lo = res["bounds"]["S_lo_gen"]["delta_lead_um_528"]
    res["decisions"]["void_dropped_area>20%"] = bad_max > 0.2
    res["decisions"]["E_kill"] = ("rejected: S_up cannot remove the leading liquid by exp 500 ns" if dS_up < va528 else
                                  "possible only at the most generous bound (S_up), not S_lo" if dS_lo < va528 else
                                  "removal possible already under S_lo")
    res["decisions"]["E_kill_numbers"] = dict(delta_S_up_um=dS_up, delta_S_lo_um=dS_lo, lead_VA_um=va528)
    m_lead_Slo = dS_lo * 1e-6 * rows[i528]["lead_A_um2"] * 1e-12 * RHO_L * 1e12      # ng, generous
    res["decisions"]["Cu_branch"] = dict(lead_mass_ev_S_lo_ng=m_lead_Slo, triggered=m_lead_Slo > 0.05)
    Mlo = res["bounds"]["S_lo_gen"]["M_ev_ng_528"]
    res["decisions"]["exchange_omission"] = dict(M_ev_S_lo_ng=Mlo, omit=Mlo < 0.01 * 0.3)
    (a.out / "w2_budget.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({"bounds": res["bounds"], "decisions": res["decisions"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
