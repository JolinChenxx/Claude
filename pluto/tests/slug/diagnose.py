"""After-the-fact diagnosis of the failed checks of docs/SLUG_LOOP.md. Not a gate; it changes no result, limit or parameter.
A: the same exchange rule around the Lagrangian reference, which has no cells to cover or uncover: order of the exchange alone.
B: the solver at dz = 0.025 um for the same D: does the floor in the X and V differences fall with the mesh?
C: interface pressure per interval against the reference, by averaging window and mesh.
python diagnose.py --work DIR --pluto DIR [--run]"""
import sys
from concurrent.futures import ThreadPoolExecutor
RUN = "--run" in sys.argv
sys.argv = [x for x in sys.argv if x != "--run"] + ["--only", "none"]
import numpy as np
from numba import njit
import run_slug as rs, reference as ref


@njit
def exchange(n, tend, D, sub, mid, pb, m):
    """gas of reference.py, last node moved with constant w per interval; returns X, V at interval ends"""
    G, L0, P0, R0, C0 = 5.0 / 3.0, 10.0, 14.0, 10.70, np.sqrt(5.0 / 3.0 * 14.0 / 10.70)
    z = np.linspace(0.0, L0, n + 1); u = np.zeros(n + 1); dm = R0 * L0 / n; e = np.full(n, P0 / ((G - 1) * R0)); p = np.full(n, P0); q = np.zeros(n)
    N = int(round(tend / D)); out = np.zeros((N + 1, 3)); X, V = L0, 0.0; out[0, 1] = X; dt = D / sub
    dV = (P0 - pb) * D / m; w = V + 0.5 * dV if mid else V; Rsum = 0.0
    for k in range(N):
        J = 0.0
        for s in range(sub):
            h = 0.5 * dt if (k == 0 and s == 0) else dt
            for i in range(1, n): u[i] -= h * (p[i] + q[i] - p[i - 1] - q[i - 1]) / dm
            J += 0.5 * dt * (p[n - 1] + q[n - 1]); u[n] = w
            z += dt * u
            for i in range(n):
                vol0 = (z[i + 1] - dt * u[i + 1] - z[i] + dt * u[i]) / dm; vol = (z[i + 1] - z[i]) / dm; du = u[i + 1] - u[i]
                q[i] = (2.0 * du * du + 0.1 * C0 * abs(du)) / vol if du < 0 else 0.0
                dv = vol - vol0
                e[i] = (e[i] - (0.5 * p[i] + q[i]) * dv) / (1.0 + 0.5 * (G - 1) * dv / vol); p[i] = (G - 1) * e[i] / vol
            J += 0.5 * dt * (p[n - 1] + q[n - 1])
        dV = (J - pb * D) / m; X += w * D; Vo = V; V += dV; Rsum += (J - pb * D) * (w - 0.5 * (V + Vo)); w = V + 0.5 * dV if mid else V
        out[k + 1, 0] = (k + 1) * D; out[k + 1, 1] = X; out[k + 1, 2] = V
    return out, Rsum


T = np.arange(0, 60.01, 2.0)
def table(name, get, base):
    e = np.array([[np.max(np.abs(np.interp(T, a[:, 0], a[:, q]) - np.interp(T, base[:, 0], base[:, q]))) for q in (1, 2)] for a in map(get, (2.0, 1.0, 0.5))])
    print(name, "X", ["%.3g" % v for v in e[:, 0]], "V", ["%.3g" % v for v in e[:, 1]], "orders", np.round(np.log2(e[:-1] / e[1:]), 2).tolist())


h = 0.0025; pb = rs.PB["E"]
for mid in (True, False):
    r = {D: exchange(400, 60.0, D, int(round(D / h)), mid, pb, 4000.0) for D in (2.0, 1.0, 0.5, h)}
    table(f"A exchange rule on the Lagrangian gas, {'midpoint' if mid else 'lag'}:", lambda D: r[D][0], r[h][0])
    print("   R", ["%.3g" % r[D][1] for D in (2.0, 1.0, 0.5)])
fine = {f"F_{D}": ("E", 1, .025, .0025, int(round(D / .0025)), 4000., 0., 60.) for D in (2.0, 1.0)} | {"F_step": ("E", 1, .025, .0025, 1, 4000., 0., 60.)}
rs.JOBS |= fine
if RUN:
    with ThreadPoolExecutor(2) as ex: list(ex.map(rs.run, fine))
s = lambda n: rs.slug(n)[:, 1:4]
table("B solver dz 0.05, midpoint:", lambda D: s(f"E_mid_{D}"), s("E_mid_step"))
table("B solver dz 0.025, midpoint:", lambda D: s("E_fine" if D == 0.5 else f"F_{D}"), s("F_step"))
for c, names in (("E", ("E_coarse", "E_mid_0.5", "E_fine")), ("C", ("C_mid_0.5",))):
    L = ref.lagrange(rs.TEND[c], rs.PB[c])
    for n in names:
        a = rs.slug(n); out = []
        for g in (1, 2, 4, 8):
            t = a[::g, 1]; P = np.diff(np.interp(t, L[:, 0], L[:, 3])); J = np.add.reduceat(a[1:, 5], np.arange(0, g * (len(t) - 1), g)); out.append(np.sum(np.abs(J - P)) / np.sum(P))
        d = (a[1:, 5] - np.diff(np.interp(a[:, 1], L[:, 0], L[:, 3]))) / a[1:, 7]
        print(f"C {n}: L1 of pressure over windows 0.5, 1, 2, 4 ns", ["%.4f" % x for x in out], " mean error %.4f MPa, largest %.3f MPa at %.1f ns" % (d.mean(), np.abs(d).max(), a[1 + np.abs(d).argmax(), 1]))
