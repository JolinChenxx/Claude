"""Independent reference of docs/SLUG_LOOP.md: Lagrangian gas column (staggered von Neumann-Richtmyer, energy equation) with the slug as last node,
and the exact simple wave before the first reflection. Shares no code with the solver. Units: um, ns, km/s, kg/m3, MPa."""
import numpy as np
from numba import njit
from scipy.integrate import solve_ivp

RHO0, P0, L0, GAM, M_SLUG = 10.70, 14.0, 10.0, 5.0 / 3.0, 4000.0
C0 = np.sqrt(GAM * P0 / RHO0)


@njit(cache=True)
def _run(n, tend, pb, m, v0, every):
    z = np.linspace(0.0, L0, n + 1); u = np.zeros(n + 1); u[n] = v0
    dm = RHO0 * L0 / n; e = np.full(n, P0 / ((GAM - 1) * RHO0)); p = np.full(n, P0); q = np.zeros(n)
    steps = int(np.ceil(tend / (0.25 * (L0 / n) / (1.6 * C0)) / every)) * every; dt = tend / steps
    out = np.zeros((steps // every + 1, 4)); out[0, 1] = L0; out[0, 2] = v0
    J = 0.0
    for s in range(1, steps + 1):
        h = 0.5 * dt if s == 1 else dt                       # node velocities at half steps
        for i in range(1, n): u[i] -= h * (p[i] + q[i] - p[i - 1] - q[i - 1]) / dm
        f = p[n - 1] + q[n - 1]
        ub = u[n]; u[n] += h * (f - pb) / (m + 0.5 * dm)
        z += dt * u
        for i in range(n):
            vol0 = (z[i + 1] - dt * u[i + 1] - z[i] + dt * u[i]) / dm; vol = (z[i + 1] - z[i]) / dm; du = u[i + 1] - u[i]
            q[i] = 0.0
            if du < 0.0: q[i] = (2.0 * du * du + 0.1 * C0 * abs(du)) / vol
            dv = vol - vol0                                   # e1 = e0 - (p_mean + q) dv, ideal gas: closed form
            e[i] = (e[i] - (0.5 * p[i] + q[i]) * dv) / (1.0 + 0.5 * (GAM - 1) * dv / vol)
            p[i] = (GAM - 1) * e[i] / vol
        if s % every == 0:
            f1 = p[n - 1] + q[n - 1]                          # slug velocity at the full step
            k = s // every; out[k, 0] = s * dt; out[k, 1] = z[n]; out[k, 2] = u[n] + 0.5 * dt * (f1 - pb) / (m + 0.5 * dm)
    return out


def lagrange(tend, pb, n=2000, m=M_SLUG, v0=0.0, every=20):
    """t, X, V, J (impulse per area received by the slug, from its own momentum)"""
    a = _run(n, tend, pb, m, v0, every); a[:, 3] = m * (a[:, 2] - v0) + pb * a[:, 0]
    return a


def simple_wave(tend, pb, m=M_SLUG):
    f = lambda t, y: [y[1], (P0 * (1 - 0.5 * (GAM - 1) * y[1] / C0) ** (2 * GAM / (GAM - 1)) - pb) / m]
    return solve_ivp(f, (0, tend), [L0, 0.0], rtol=1e-11, atol=1e-13, dense_output=True).sol


def piston_pressure(v):
    """pressure at a piston started impulsively with velocity v away from the gas (v > 0) or into it (v < 0)"""
    if v > 0: return P0 * (1 - 0.5 * (GAM - 1) * v / C0) ** (2 * GAM / (GAM - 1))
    a, b, U = 2 / ((GAM + 1) * RHO0), (GAM - 1) / (GAM + 1) * P0, -v
    return P0 + 0.5 * (U * U + U * np.sqrt(U * U + 4 * a * (P0 + b))) / a
