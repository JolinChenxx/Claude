"""Reduced-order melt-crown (spatter) model driven by the plume wall pressure (one-way: plume -> melt).

Fallback / cross-check for the VOF route (panel 1215). No free parameter: all inputs are the plume model's own wall
pressure p_wall(r, t), the target model's melt history D(t), R(t), and registry liquid-Cu properties.

Physics (axisymmetric):
1. Melt layer, 0 <= r < R(t), thickness h(r, t), depth-averaged radial velocity u(r, t) (shallow water, no gravity):
       d_t h + (1/r) d_r (r h u) = s                       s = melting source (dD/dt inside R; new annulus at depth D)
       d_t (h u) + (1/r) d_r (r h u^2) = -(h/rho) d_r (p_wall - sigma d_rr h) - 3 nu u / h
   p_wall pushes the liquid from the high-pressure centre to the pool edge. The capillary term uses the thin-film
   curvature. Bottom drag is the fully developed laminar value (an upper bound at Re ~ 1e3).
2. Pool edge r = R(t) (solid wall): the outgoing volume flux Q = 2 pi R h u (u > 0) turns upward into a crown sheet.
   Each step launches one Lagrangian sheet element (volume Q dt) at (R, 0) with vertical speed u_edge.
   Elements fly ballistically (no gravity; plume drag not included: one-way).
3. Crown rim (the top edge): a torus that absorbs every sheet element that reaches it (inelastic) and is pulled back
   by surface tension, force 2 sigma per unit length (Taylor-Culick):
       d(m w)/dt = -2 sigma + (absorbed momentum),   m = mass per unit circumference.
   Rim height H(t) is the model "spatter top" (compared with Fig. 4e1; not fitted).
4. Breakup:
   - a sheet element breaks when its age exceeds the inertial-capillary time tau_c = sqrt(rho delta^3 / sigma)
     (delta = local sheet thickness from neighbouring elements; the PREREG 2026-12-01 criterion);
   - the rim sheds drops when its Rayleigh-Plateau time 3 sqrt(rho a^3 / sigma) has elapsed since the last
     shedding. Drop radius = (rp_drop_over_jet / 2) * 2 a (registry rp_drop_over_jet).
   Broken elements and shed drops continue ballistically as droplets (count, radius, velocity, position).

Outputs (npz): pool h(r, t), u(r, t); crown elements and droplets at the frame times; H(t); ejected mass M_ej(t).

    python scripts/spatter_rom.py --pwall pw.npz --melt melt_history.csv --out rom.npz [--frames 50,80,...]
    python scripts/spatter_rom.py --selftest
pw.npz: t [s], r [m] (ring centres), pwall [Pa] shape (nt, nr). melt_history.csv: t_ns, D_m, R_m.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

RHO = 8000.0     # kg/m^3, registry cu_rho_liquid
SIGMA = 1.30     # N/m, registry cu_surface_tension_liquid
MU = 4.0e-3      # Pa s, registry cu_viscosity_liquid (liquid Cu near T_m)
RP = 1.89        # registry rp_drop_over_jet (drop diameter / jet diameter)


class Drive:
    """p_wall(r, t) by bilinear interpolation; clamped in r to the first ring, zero beyond the data."""

    def __init__(self, t, r, p):
        self.t, self.r, self.p = np.asarray(t, float), np.asarray(r, float), np.asarray(p, float)

    def __call__(self, t, rq):
        k = np.clip(np.searchsorted(self.t, t) - 1, 0, len(self.t) - 2)
        w = np.clip((t - self.t[k]) / (self.t[k + 1] - self.t[k]), 0.0, 1.0)
        row = (1 - w) * self.p[k] + w * self.p[k + 1]
        return np.interp(rq, self.r, row, left=row[0], right=row[-1])


class Melt:
    def __init__(self, t_ns, D, R):
        self.t, self.D, self.R = np.asarray(t_ns, float) * 1e-9, np.maximum.accumulate(D), np.maximum.accumulate(R)

    def __call__(self, t):
        return float(np.interp(t, self.t, self.D, left=0.0)), float(np.interp(t, self.t, self.R, left=0.0))


def run(drive: Drive, melt: Melt, t_end=800e-9, nr=200, frames_ns=(50, 80, 100, 130, 150, 200, 250, 300, 400, 500, 630, 730),
        cfl=0.3, rho=RHO, sigma=SIGMA, mu=MU):
    nu = mu / rho
    Rmax = max(melt.R.max(), 1e-6) * 1.0001
    re = np.linspace(0.0, Rmax, nr + 1)
    rc = 0.5 * (re[1:] + re[:-1])
    dr = re[1] - re[0]
    h = np.zeros(nr)
    q = np.zeros(nr)                      # h u
    D_prev, R_prev = melt(0.0)
    t = 0.0
    E = np.zeros((0, 5))                  # sheet elements: t_launch, z, w, vol, R_launch
    rim = None                            # dict z, w, m (per unit length), t_shed
    drops = []                            # [z, w, a, n, t_birth]
    Hs, Ms, ts = [], [], []
    frames, fset = {}, list(frames_ns)
    M_ej = 0.0
    while t < t_end:
        D, R = melt(t)
        live = rc < R
        # time step: gravity-free shallow water speed |u| + capillary wave speed on the grid
        u = np.where(h > 1e-12, q / np.maximum(h, 1e-12), 0.0)
        c_cap = np.sqrt(sigma * np.pi / (rho * dr)) if np.any(live) else 0.0
        smax = max(np.abs(u).max(), 1.0) + c_cap
        dt = min(cfl * dr / smax, 0.05e-9, t_end - t)
        # melting source: deepen the live layer by dD, new annulus gets depth D
        newly = live & (rc >= R_prev)
        h[newly] = np.maximum(h[newly], D)
        h[live & ~newly] += max(D - D_prev, 0.0)
        h[~live] = 0.0
        q[~live] = 0.0
        # fluxes at faces (Rusanov), axisymmetric
        p = drive(t, rc) - sigma * np.gradient(np.gradient(h, dr), dr)
        hL, hR = h[:-1], h[1:]
        qL, qR = q[:-1], q[1:]
        uL = np.where(hL > 1e-12, qL / np.maximum(hL, 1e-12), 0.0)
        uR = np.where(hR > 1e-12, qR / np.maximum(hR, 1e-12), 0.0)
        a = np.maximum(np.abs(uL), np.abs(uR)) + 1.0
        Fh = 0.5 * (qL + qR) - 0.5 * a * (hR - hL)
        Fq = 0.5 * (qL * uL + qR * uR) - 0.5 * a * (qR - qL)
        Fh = np.concatenate([[0.0], Fh, [0.0]])
        Fq = np.concatenate([[0.0], Fq, [0.0]])
        # pool edge: last live cell sends its outgoing flux into the crown
        iedge = np.nonzero(live)[0]
        Q = 0.0
        u_edge = 0.0
        if iedge.size:
            ie = iedge[-1]
            u_edge = max(u[ie], 0.0)
            Fh[ie + 1] = h[ie] * u_edge
            Fq[ie + 1] = h[ie] * u_edge * u_edge
            Q = 2 * np.pi * re[ie + 1] * h[ie] * u_edge          # m^3/s
        Ah = re * Fh
        dh = -(Ah[1:] - Ah[:-1]) / (rc * dr)
        Aq = re * Fq
        dq = -(Aq[1:] - Aq[:-1]) / (rc * dr) - (h / rho) * np.gradient(p, dr) - 3 * nu * np.where(h > 1e-12, q / np.maximum(h, 1e-12) ** 2, 0.0) * h
        h = np.maximum(h + dt * dh, 0.0)
        q = np.where(live, q + dt * dq, 0.0)
        q[0] = 0.0                                                  # axis symmetry
        # crown: launch, fly, rim, breakup (elements: arrays tl, z, w, vol, Rl)
        if Q > 0 and iedge.size:
            vol = Q * dt
            M_ej += rho * vol
            if rim is None:
                rim = {"z": 0.0, "w": u_edge, "m": rho * vol / (2 * np.pi * R), "t_shed": t, "R": R}
            else:
                E = np.vstack([E, [t, 0.0, u_edge, vol, R]])
        if E.shape[0]:
            E[:, 1] += E[:, 2] * dt
        if rim is not None:
            hit = E[:, 1] >= rim["z"]
            if hit.any():
                m_e = rho * E[hit, 3] / (2 * np.pi * E[hit, 4])
                rim["w"] = (rim["m"] * rim["w"] + (m_e * E[hit, 2]).sum()) / (rim["m"] + m_e.sum())
                rim["m"] += m_e.sum()
                E = E[~hit]
            rim["w"] -= 2 * sigma / rim["m"] * dt
            rim["z"] = max(rim["z"] + rim["w"] * dt, 0.0)
            a_r = np.sqrt(rim["m"] / (rho * np.pi))
            if t - rim["t_shed"] > 3 * np.sqrt(rho * a_r ** 3 / sigma):
                frac = 0.5                                          # half the rim mass leaves as drops per RP period
                a_d = RP * a_r
                n = frac * rim["m"] * 2 * np.pi * rim["R"] / (rho * 4 / 3 * np.pi * a_d ** 3)
                drops.append([rim["z"], rim["w"], a_d, n, t])
                rim["m"] *= 1 - frac
                rim["t_shed"] = t
        # sheet breakup by local thickness (E is ordered by launch time: z decreasing)
        if E.shape[0] > 1:
            dz = np.abs(np.diff(E[:, 1]))
            dz = np.concatenate([[dz[0]], dz])
            delta = E[:, 3] / (2 * np.pi * E[:, 4] * np.maximum(dz, 1e-9))
            brk = (t - E[:, 0] > np.sqrt(rho * delta ** 3 / sigma)) & (E[:, 1] > D)
            for k in np.nonzero(brk)[0]:
                a_d = RP * delta[k] / 2
                drops.append([E[k, 1], E[k, 2], a_d, E[k, 3] / (4 / 3 * np.pi * a_d ** 3), t])
            E = E[~brk]
        for d in drops:
            d[0] += d[1] * dt
        t += dt
        ts.append(t)
        Hs.append(rim["z"] if rim is not None else 0.0)
        Ms.append(M_ej)
        while fset and t * 1e9 >= fset[0]:
            f = fset.pop(0)
            frames[f] = {"h": h.copy(), "u": np.where(h > 1e-12, q / np.maximum(h, 1e-12), 0.0),
                         "sheet": E[:, [4, 1, 2, 3]].copy(),
                         "rim": np.array([rim["R"], rim["z"], rim["w"], rim["m"]]) if rim else np.zeros(4),
                         "drops": np.array([d[:4] for d in drops]).reshape(-1, 4), "R": R, "D": D}
        D_prev, R_prev = D, R
    return {"rc": rc, "t": np.array(ts), "H": np.array(Hs), "M_ej": np.array(Ms), "frames": frames}


def save(res, out: Path, meta: dict):
    arrs = {"rc": res["rc"], "t": res["t"][::50], "H": res["H"][::50], "M_ej": res["M_ej"][::50]}
    for f, fr in res["frames"].items():
        for k, v in fr.items():
            arrs[f"f{f}_{k}"] = np.asarray(v)
    arrs["frames_ns"] = np.array(sorted(res["frames"]))
    np.savez_compressed(out, **arrs)
    out.with_suffix(".json").write_text(json.dumps(meta, indent=1))


def selftest():
    """Synthetic drive: 200 MPa centre, Gaussian in r (10 um), 60 ns FWHM pulse centred 60 ns; melt 5 um x 10 um."""
    t = np.linspace(0, 800e-9, 1601)
    r = np.linspace(0.6e-6, 28e-6, 24)
    P = 2e8 * np.exp(-((t[:, None] - 60e-9) / 36e-9) ** 2) * np.exp(-(r[None, :] / 10e-6) ** 2) + 1e5
    mt = np.array([0, 20, 40, 60, 100, 300, 800.0])
    melt = Melt(mt, np.array([0, 0.5, 2, 3.5, 4.5, 5.8, 5.8]) * 1e-6, np.array([0, 5, 8, 9, 9.6, 9.6, 9.6]) * 1e-6)
    res = run(Drive(t, r, P), melt, t_end=400e-9, frames_ns=(50, 100, 200, 300))
    H = res["H"]
    m_pool = RHO * np.pi * (9.6e-6) ** 2 * 5.8e-6
    print(f"selftest: H(100/200/300 ns) = {np.interp([100e-9, 200e-9, 300e-9], res['t'], H) * 1e6} um; "
          f"M_ej(400 ns) = {res['M_ej'][-1] * 1e12:.2f} ng of pool {m_pool * 1e12:.1f} ng; "
          f"drops at 300 ns: {len(res['frames'][300]['drops'])}")
    assert np.all(np.isfinite(H)) and res["M_ej"][-1] <= 1.05 * m_pool
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pwall")
    ap.add_argument("--melt")
    ap.add_argument("--out")
    ap.add_argument("--t-end-ns", type=float, default=800.0)
    ap.add_argument("--frames", default="50,80,100,130,150,200,250,300,400,500,630,730")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        selftest()
        return
    pw = np.load(a.pwall)
    mh = np.genfromtxt(a.melt, delimiter=",", names=True)
    res = run(Drive(pw["t"], pw["r"], pw["pwall"]), Melt(mh["t_ns"], mh["D_m"], mh["R_m"]), t_end=a.t_end_ns * 1e-9,
              frames_ns=tuple(float(x) for x in a.frames.split(",")))
    save(res, Path(a.out), {"pwall": a.pwall, "melt": a.melt, "rho": RHO, "sigma": SIGMA, "mu": MU, "rp": RP})
    print(f"H(t) max {res['H'].max() * 1e6:.1f} um; M_ej {res['M_ej'][-1] * 1e12:.3f} ng")


if __name__ == "__main__":
    main()
