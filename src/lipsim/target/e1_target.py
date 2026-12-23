"""E1 target, surface closure E1-r1, predictor E1-r2 (astra 1223-G with 1223-K and 1223-L; data contract docs/E1_INTERFACE.md).
Per annulus, x = depth below the current surface, rho_t constant, cell means H_i:

    rho_t dx_i (H_i - H_i,old) = dt (F_left - F_right),   F = -k dT/dx - j H_up,   F_0 = q_L + q_W - B_K - B_P + B_C
    [K(T_f) - K(T_1)]/(dx_1/2) - j H_f = F_0,             K = integral of k dT

backward Euler in H, sharp H(T) with the melting plateau. The surface trace H_f, T_f = T(H_f) stores nothing; the interface temperature
served and used by every exchange is T_s = min(T_f, T_lim), and phase explosion holds H_f = H_l(T_lim). predict() offers a packet for one
interval, settle() repeats the interval from the same saved cell means with the amounts the gas took. Every violation raises an error (the
member fails). The closure without a trace (E1, commit 7ba2c17c) failed its ablation test and is not kept.

Readings of the specification:
  R1 Interior faces: k at the new temperature, but its solid/liquid table from the saved state (H >= solidus: liquid, also on the
     plateau). A first-order phase lag. The half cell at the surface has no lag.
  R2 All states of a ring lie on one path (T_f up to T_lim, then J_P up to capacity, then H_f above H_l(T_lim)); it is searched completely.
     The absorptance rises 0.01 K wide just below Tm, so a heating step can have a solid and a liquid solution: the one reached
     from the saved trace with a rising residual all the way is taken (1223-I section 2), otherwise the member fails.
  R3 The predictor sums evaporation, condensate, wall heat and light over the overlaps of the gas columns with the ring and the segments
     of the preceding interval; one Tlim and one PE rate per ring. A column without exposed history has the pressures of all its segments
     and no wall heat or condensate. Light: known pulse at the column centre, exact in time over each slice.
  R4 Every source has its own switch from condensate to evaporation. Solutions between different switches, or on none: error.
  R5 The laser reaches the whole ring (transparent rim); all other exchange scales with the exposed area.
"""
from __future__ import annotations

import math
from collections import namedtuple
from dataclasses import dataclass, field

import numpy as np
from numba import njit

from lipsim import params as P
from lipsim.target import e1_wire
from lipsim.target import model as tm
from lipsim.target.e1_eos import E1Eos, knight_ratios, knight_state, pe_state, psat

EPS = 2.0 ** -52  # math
TOL = 1e-11       # num (scalar roots; the registered limits are 1e-9)
LIMIT = 1e-9      # num (registered)
TRACE_EPS = 4.0   # num (roundoff of the surface residual in eps of its conductivity integrals: two temperatures, 2 eps each; the 64 of the allowance is wider)

# condensed Cu: T - T0 and H nodes, index of the solidus node, property tables, Drude constants; tolerance and limit of the solves.
# The kernel takes both from here, never from module constants, and is compiled afresh in every process (no disk cache: numba
# does not notice changed constants or changed functions of another file).
# kx, ka, kg: knots (T - T0), value and slope of k for the exact integral; kn, kns, kxm: smallest k, smallest solid k, largest k; cpn, cpx:
# extreme heat capacities; dAx: steepest rise of the absorptance per segment of rT (first: below its first node)
Mat = namedtuple("Mat", "tg hg im T0 Tm Lm rho kTs ks kTl kl rT rr wp2 om eps0 dA kx ka kg kn kns kxm cpn cpx dAx tol lim")
# one ring in one interval: laser at the surface, exposed fraction, pressure at the centre, wall heat (per ring area), sources, PE vapour.
# S, one row per gas column and segment of the preceding interval, pressure rising: area-time fraction of the ring, pressure, condensate (mass,
# shifted energy, kinetic energy; per ring area and second)
Ring = namedtuple("Ring", "qI f p qW S Tlim rv h a Hl blocked j0 F0 fixed")

NONE = np.empty((0, 5))  # num (index)
RECEIPT = ("K_kg", "K_J", "K_kin_J", "P_kg", "P_J", "P_kin_J", "C_kg", "C_J", "C_kin_J", "W_J", "L_J", "open_m2s", "p_mean", "trans_mean")
PACKET = ("Ts", "A", "Tlim", "rho_v", "h", "a", "J_P")
BRANCH = ("no excess", "root", "capacity", "blocked", "sealed")   # packet.branch
KIND = ("trace", "plateau", "PE rate", "fixed rate")   # unknown on a piece: Tf - T0, Hf, J_P, none
# the surface root of a ring (1224-A, section 3): saved trace, piece it was found on (KIND, evaporating sources, those among them that stopped their
# condensate, ends, residual there in W/m, direction), the unknown and the trace. Every piece is kept in Packet.pieces if there were several roots
ROOT = ("Hf_saved", "kind", "on", "switched", "x_lo", "x_hi", "r_lo", "r_hi", "direction", "x", "Hf")


class E1Error(RuntimeError):
    """state: what a failed ring was solving."""
    state: dict = {}

    @classmethod
    def ring(cls, what, i, ring, Hold, H, pieces):
        e = cls(what)
        e.state = {"ring": i, "inputs": ring._asdict() if ring else None, "H_saved": Hold.copy(), "H_trial": H.copy(), "pieces": pieces}
        return e


# ---------------------------------------------------------------------------------------------- kernel
@njit
def _temp(m, H, i):
    """T - T0 and dT/dH at enthalpy H (first segment exact, so small excesses keep their digits); i: start of the search."""
    n = len(m.hg) - 2
    while i < n and H >= m.hg[i + 1]:
        i += 1
    while i > 0 and H < m.hg[i]:
        i -= 1
    sl = (m.tg[i + 1] - m.tg[i]) / (m.hg[i + 1] - m.hg[i])
    return m.tg[i] + (H - m.hg[i]) * sl, sl, i


@njit
def _guess(m, H):
    n, im = len(m.hg), m.im
    if H < m.hg[im]:
        return max(int(H / m.hg[im] * im), 0)
    return min(im + 1 + max(int((H - m.hg[im + 1]) / (m.hg[n - 1] - m.hg[im + 1]) * (n - im - 2)), 0), n - 2)


@njit
def _lin(x, xs, ys):
    """np.interp (constant beyond the ends) with its slope."""
    n = len(xs)
    if x <= xs[0]:
        return ys[0], 0.0
    if x >= xs[n - 1]:
        return ys[n - 1], 0.0
    i = 0
    while x >= xs[i + 1]:
        i += 1
    sl = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i])
    return ys[i] + (x - xs[i]) * sl, sl


@njit
def absorptance(m, T):
    """Material.absorptance."""
    n = len(m.rT) - 1
    r = m.rr[n] + (m.rr[n] - m.rr[n - 1]) / (m.rT[n] - m.rT[n - 1]) * (T - m.rT[n]) if T > m.rT[n] else _lin(T, m.rT, m.rr)[0]
    q = np.sqrt(1.0 - m.wp2 / (m.om * m.om + 1j * m.om * (m.eps0 * m.wp2 * r)))  # math (Drude)
    return m.dA + 1.0 - abs((q - 1.0) / (q + 1.0)) ** 2


@njit
def _faces(m, H, liq, dx, j, Hdeep, T, sl, g, Fc, Fa, dL, dR):
    """Temperatures, conductive and advective fluxes of the faces 1..nz and the derivatives of Fc by H of its two cells."""
    nz = len(H)
    k0 = kp0 = 0.0
    n0 = 0
    for i in range(nz):
        T[i], sl[i], n1 = _temp(m, H[i], _guess(m, H[i]))
        k1, kp1 = _lin(T[i] + m.T0, m.kTl, m.kl) if liq[i] else _lin(T[i] + m.T0, m.kTs, m.ks)   # [R1]
        if i:
            r0, r1 = 0.5 * dx[i - 1] / k0, 0.5 * dx[i] / k1
            G = 1.0 / (r0 + r1)
            D = (H[i - 1] - H[i]) * sl[i] if n1 == n0 else T[i - 1] - T[i]   # same segment: no cancellation of rounded T
            g[i] = G
            Fc[i] = G * D
            dL[i] = (G + D * G * G * r0 / k0 * kp0) * sl[i - 1]
            dR[i] = (-G + D * G * G * r1 / k1 * kp1) * sl[i]
            Fa[i] = -j * (H[i] if j > 0 else H[i - 1])
        k0, kp0, n0 = k1, kp1, n1
    Fc[nz] = 0.0
    Fa[nz] = -j * (Hdeep if j > 0 else H[nz - 1])


@njit
def column(m, H, Hold, liq, dx, dt, j, F0, Hdeep, W):
    """Backward-Euler step of one column at given net mass flux and surface flux; H holds the start value and the result.
    Newton on the piecewise linear H(T); returns the iterations. Rows are monotone, so the solution is unique at fixed k."""
    nz, hs, hl = len(H), m.hg[m.im], m.hg[m.im + 1]
    T, sl, g, Fc, Fa, dL, dR, cp, d = W[0], W[1], W[2], W[3], W[4], W[5], W[6], W[7], W[8]  # num (index)
    for it in range(1, 201 + 4 * nz):  # num
        _faces(m, H, liq, dx, j, Hdeep, T, sl, g, Fc, Fa, dL, dR)
        for i in range(nz):
            Fl = F0 if i == 0 else Fc[i] + Fa[i]
            R = m.rho * dx[i] * (H[i] - Hold[i]) - dt * (Fl - Fc[i + 1] - Fa[i + 1])
            b, a, c = m.rho * dx[i], 0.0, 0.0
            if i:
                a = -dt * (dL[i] - (0.0 if j > 0 else j))
                b -= dt * (dR[i] - (j if j > 0 else 0.0))
            if i < nz - 1:
                b += dt * (dL[i + 1] - (0.0 if j > 0 else j))
                c = dt * (dR[i + 1] - (j if j > 0 else 0.0))
            elif j < 0:
                b -= dt * j
            beta = b - a * (cp[i - 1] if i else 0.0)
            cp[i] = c / beta
            d[i] = (-R - a * (d[i - 1] if i else 0.0)) / beta
        worst, step = 0.0, 1.0
        for i in range(nz - 1, -1, -1):
            if i < nz - 1:
                d[i] -= cp[i] * d[i + 1]
            if it > 8:   # num: from here only to the first end of the plateau reached by a cell, where the slope changes (Katzenelson)
                for x in (hs, hl):
                    if (H[i] < x) != (H[i] + d[i] < x):
                        step = min(step, (abs(H[i] - x) + 1e-12 * x) / abs(d[i]))  # num (just past it)
        for i in range(nz):
            H[i] += step * d[i]
        for i in range(nz):   # the fluxes from the neighbours limit the accuracy of a cell that happens to be near H = 0
            near = max(abs(H[i - 1]) if i else 0.0, abs(H[i + 1]) if i < nz - 1 else 0.0)
            worst = max(worst, abs(d[i]) / (max(abs(H[i]), 1e-3 * near) + 1e-200))  # num (roundoff scale, guard)
        if worst < m.tol and step >= 1:
            return it
        if not worst < 1e300:  # num
            break
    raise ValueError("E1: enthalpy solve did not converge")


@njit
def fv_residual(m, H, Hold, liq, dx, dt, j, F0, Hdeep, W):
    """Largest local residual over local storage change plus face contributions, after 64 eps of the stored magnitude."""
    nz, worst = len(H), 0.0
    _faces(m, H, liq, dx, j, Hdeep, W[0], W[1], W[2], W[3], W[4], W[5], W[6])  # num (index)
    Fc, Fa = W[3], W[4]
    for i in range(nz):
        st = m.rho * dx[i] * (H[i] - Hold[i])
        l1, l2 = (F0, 0.0) if i == 0 else (Fc[i], Fa[i])
        R = abs(st - dt * (l1 + l2 - Fc[i + 1] - Fa[i + 1])) - 64 * EPS * m.rho * dx[i] * (abs(H[i]) + abs(Hold[i]))  # num (registered roundoff term)
        if R > 0.0:
            worst = max(worst, R / (abs(st) + dt * (abs(l1) + abs(l2) + abs(Fc[i + 1]) + abs(Fa[i + 1]))))
    return worst


@njit
def _enth(m, th, upper):
    """Enthalpy of the condensed phase at T0 + th; at the melting point the solid value, or the liquid one if upper."""
    i = np.searchsorted(m.tg, th, side="right") if upper else np.searchsorted(m.tg, th, side="left")
    i = min(max(i - 1, 0), len(m.tg) - 2)
    if m.tg[i + 1] == m.tg[i]:
        return m.hg[i + 1] if upper else m.hg[i]
    return m.hg[i] + (th - m.tg[i]) / (m.tg[i + 1] - m.tg[i]) * (m.hg[i + 1] - m.hg[i])


@njit
def _kint(m, a, b):
    """Exact integral of k from T0 + a to T0 + b: solid table below Tm, liquid above, constant beyond the ends."""
    lo, hi, tot = min(a, b), max(a, b), 0.0
    for i in range(len(m.ka)):
        x, y = max(lo, m.kx[i]), min(hi, m.kx[i + 1])
        if y > x:
            tot += (y - x) * (m.ka[i] + m.kg[i] * (0.5 * (x + y) - m.kx[i]))
    return tot if b >= a else -tot


@njit
def _k(m, th):
    i = len(m.ka) - 1
    while i > 0 and th < m.kx[i]:
        i -= 1
    return m.ka[i] + m.kg[i] * (th - m.kx[i])


@njit
def face(m, H1, j, F0, dl):
    """Trace enthalpy Hf with [K(Tf) - K(T1)]/dl = j Hf + F0 at given fluxes. Off the melting plateau the residual rises at
    k/(dl cp) - j, on it at -j: with j > 0 the plateau can hide three solutions, which are refused."""
    th1 = _temp(m, H1, _guess(m, H1))[0]
    hs, hl, thm = m.hg[m.im], m.hg[m.im + 1], m.tg[m.im]
    if not m.kn > 2 * j * dl * m.cpx:  # num (margin)
        raise ValueError("E1: surface trace not unique, half-cell conduction too weak for the mass flux")
    Km = _kint(m, th1, thm) - dl * F0
    PS, PL = Km - dl * j * hs, Km - dl * j * hl
    if hl > hs:
        if j > 0 and PS >= 0 and PL <= 0:
            raise ValueError("E1: three surface traces at the melting point")
        if j == 0 and PS == 0:
            return min(max(H1, hs), hl)      # undetermined molten fraction of the trace: a label only
        if j < 0 and PS <= 0 and PL >= 0:
            return hs + PS / (dl * j)
    lo, hi = (0.0, hs) if PS > 0 else (hl, m.hg[len(m.hg) - 1])
    if lo == 0.0:
        P0 = _kint(m, th1, 0.0) - dl * F0
        if P0 >= 0:
            if P0 > 64 * EPS * _kint(m, 0.0, th1):  # num (roundoff)
                raise ValueError("E1: surface below T0")
            return 0.0
    H = min(max(H1 + (F0 + j * H1) * dl * m.cpx / _k(m, th1), lo), hi)
    for _ in range(200):  # num
        th, sl, _ = _temp(m, H, _guess(m, H))
        P = _kint(m, th1, th) - dl * (j * H + F0)
        if P > 0:
            hi = H
        else:
            lo = H
        sl = _k(m, th) * sl - dl * j
        new = H - P / sl if sl > 0 else lo - 1.0
        if not lo <= new <= hi:
            new = 0.5 * (lo + hi)
        if abs(new - H) <= 2 * EPS * H or P == 0:
            return new
        H = new
    if hi - lo > 1e-13 * hi:  # num
        raise ValueError("E1: surface trace did not converge")
    return H


@njit
def exchange(tab, sat, s, S, Ts, on):
    """Exchange of the sources at Ts, per ring area: evaporation of the first `on` of them where p < p*(Ts), condensate of the others.
    Knight mass, shifted energy, kinetic energy; condensate mass, shifted energy, kinetic energy."""
    ps, jK, eK, kK, jC, eC, kC = psat(sat, Ts), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    choke, u, J, b = 0.0, 0.0, 0.0, 0.0
    for n in range(len(S)):
        p = S[n, 1]
        if n >= on:
            jC, eC, kC = jC + S[n, 2], eC + S[n, 3], kC + S[n, 4]  # num (index)
        elif p < ps:
            if not p <= choke:     # below the sonic limit one state serves all pressures
                M, _, _, u, J, b, _ = knight_state(tab, sat, Ts, p)
                if M == 1.0:
                    tr, rr = knight_ratios(1.0)
                    choke = rr * tr * ps * (1 - 4 * EPS)
            if J > 0:
                w = S[n, 0] * J
                jK, eK, kK = jK + w, eK + w * (b - s), kK + w * 0.5 * u * u
    return jK, eK, kK, jC, eC, kC


@njit
def surface(m, s, r, Ts, JP, X):
    """Net mass flux, F_0, absorptance and the sum of the absolute surface terms per ring area; X: result of exchange()."""
    u = JP / r.rv
    BP = r.f * JP * (r.h + 0.5 * u * u - s)
    if r.fixed:   # measured non-PE exchange
        return r.j0 + r.f * JP, r.F0 - BP, 0.0, abs(r.F0) + BP
    A = absorptance(m, Ts)
    return X[0] + r.f * JP - X[3], A * r.qI + r.qW - X[1] - BP + X[4], A, A * r.qI + abs(r.qW) + X[1] + BP + abs(X[4])  # num (index)


@njit
def _next(x1, f1, x2, f2, x3, f3):
    """Chandrupatla's step in [0, 1] from x1 to x2: inverse quadratic interpolation where it is safe, else bisection; the
    secant when only two points are known."""
    if x3 == x2 or f3 == f2 or f3 == f1:
        return f1 / (f1 - f2) if x3 == x2 else 0.5
    xi, ph = (x1 - x2) / (x3 - x2), (f1 - f2) / (f3 - f2)
    if ph * ph < xi and (1 - ph) ** 2 < 1 - xi:
        return f1 / (f2 - f1) * f3 / (f2 - f3) + (x3 - x1) / (x2 - x1) * f1 / (f3 - f1) * f2 / (f3 - f2)
    return 0.5


# The admissible states of a ring form one path: Tf from T0 to Tlim with J_P = 0 (kind TF, unknown Tf - T0; kind MELT, unknown
# Hf at Tm), then J_P from 0 to capacity with Hf = H_l(Tlim) (kind JP), then Hf above it at fixed rates (kind HOT). The sources start to
# evaporate one after the other along it, in the order of their pressures; on: their number. Each stops its condensate there (a switch), all do for J_P > 0.
TF, MELT, JP_, HOT = 0, 1, 2, 3


@njit
def _res(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, on, x, upper):
    """Residual of the coupled face equation times the half cell (W/m) at a point of the path; H: cell means there."""
    thl = r.Tlim - m.T0
    th, J = (x, 0.0) if kind == TF else (thl, x)
    if kind == TF or W[10, 0] != on + 1:  # num (index)
        X = exchange(tab, sat, s, r.S, m.T0 + th, on)
        if kind != TF:      # the same at every rate
            W[10, 0], W[10, 1], W[10, 2], W[10, 3], W[10, 4], W[10, 5], W[10, 6] = on + 1, *X  # num (index)
    else:
        X = (W[10, 1], W[10, 2], W[10, 3], W[10, 4], W[10, 5], W[10, 6])  # num (index)
    j, F0 = surface(m, s, r, m.T0 + th, J, X)[:2]
    W[9, 0] += column(m, H, Hold, liq, dx, dt, j, F0, W[9, 1], W)  # num (index)
    Hf = _enth(m, th, upper) if kind == TF else r.Hl
    return _kint(m, _temp(m, H[0], _guess(m, H[0]))[0], th) - 0.5 * dx[0] * (j * Hf + F0)


@njit
def _put(P, n, a, b, fa, fb, d, kind, on, last):
    if n == len(P):
        raise ValueError("E1: unresolved branch: too many pieces")
    P[n, 0], P[n, 1], P[n, 2], P[n, 3], P[n, 4], P[n, 5], P[n, 6], P[n, 7] = a, b, fa, fb, d, kind, on, last  # num (index)
    P[n, 8] = 0.0  # num (index; 1: holds a root)
    return n + 1


@njit
def _scan(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, on, a, b, P, n):
    """Cuts [a, b] into pieces on which the residual is monotone or has no root and appends them to P: a, b, values there,
    direction (0: no root, direction open), kind, on. Decided by one-sided slopes at both ends that differ by less than half; what is
    still open at the smallest width fails."""
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, on)
    stack = [(a, b)]
    small = 1e-7 * (b - a)  # num
    while len(stack):
        x, y = stack.pop()
        fx = _res(*args, x, True)
        h = 0.01 * (y - x)  # num
        sx = (_res(*args, x + h, True) - fx) / h
        fy = _res(*args, y, False)
        sy = (fy - _res(*args, y - h, False)) / h
        W[9, 2] += 1  # num (index)
        top = max(abs(sx), abs(sy))
        if sx * sy > 0 and (abs(sx - sy) <= 0.5 * min(abs(sx), abs(sy)) or y - x <= small):  # num
            d = 1.0 if sx > 0 else -1.0
        elif fx * fy > 0 and min(abs(fx), abs(fy)) > 2 * top * (y - x):  # num (margin)
            d = 0.0
        elif y - x <= small:
            _put(P, n, x, y, fx, fy, np.nan, kind, on, on)   # for the record
            raise ValueError("E1: unresolved branch: turning point of the surface equation at a root")
        else:
            stack.append((0.5 * (x + y), y))
            stack.append((x, 0.5 * (x + y)))
            continue
        n = _put(P, n, x, y, fx, fy, d, kind, on, on)
    return n


@njit
def _path(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, gain, cap, P):
    """All pieces of the path. Rising by bounds: conduction k/dl outweighs the growth of the absorbed light, enlarged by the
    response of the first cell (gain), and vapour carries more enthalpy than anything it is drawn from. The residual jumps where a source
    stops its condensate; upwards if that brings more enthalpy than the surface has. Neighbouring rising pieces are taken together and only
    cut, at the starts of evaporation, where the sign changes."""
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W)
    dl, thl, thm, n, S = 0.5 * dx[0], r.Tlim - m.T0, m.tg[m.im], 0, r.S
    Hmax = 1.1 * Hold.max()  # num (margin)
    shut, jC = r.f <= 0.0 or r.blocked, S[:, 2].sum()  # num (index)
    ns = len(S)
    nl, ps = 0, psat(sat, r.Tlim)        # sources that evaporate at Tlim, by the test of the gas
    while nl < ns and S[nl, 1] < ps:
        nl += 1
    if not r.fixed:
        # cuts x[0..q] with the state between them: number of evaporating sources, rising by the bounds; at them: joined to the piece before
        x, on, sure, join = [0.0], [0], [False], [False]
        q, k = 0, 0
        while q < ns and q < nl and S[q, 1] < psat(sat, m.T0):
            q += 1
        while x[len(x) - 1] < thl:
            a = x[len(x) - 1]
            while k < len(m.rT) and m.rT[k] - m.T0 <= a:
                k += 1
            b = min(thl, m.rT[k] - m.T0) if k < len(m.rT) else thl
            if a < thm < b:
                b = thm
            up, was = True, q
            if q < nl:
                th = max(1.0 / (1.0 / sat.Tb - sat.R / sat.Lv * np.log(S[q, 1] / sat.p0)) - m.T0, a)
                if th <= b:
                    b = th
                    while q < nl and S[q, 1] == S[was, 1]:
                        c = S[q, 2]  # num (index)
                        if c > 0:
                            bc = S[q, 3] / c  # num (index)
                            up = up and bc - _enth(m, b, True) > gain * max(Hmax - bc, 0.0)
                        q += 1
            if b > a:
                ok = r.qI * m.dAx[k] * (1 + gain) + (r.rv * r.a + jC) * m.cpx < (m.kns if b <= thm else m.kn) / dl
                on.append(was)
                sure.append(ok and (was == 0 or Hmax < -s))
                x.append(b)
                join.append(up)
            else:
                join[len(join) - 1] = join[len(join) - 1] and up
        i, end = 1, len(x) - 1
        while i <= end:
            if x[i - 1] == thm and thm > 0 and (on[i] > 0 or jC > 0):   # the trace melts at fixed exchange
                fa, fb = _res(*args, TF, on[i], thm, False), _res(*args, TF, on[i], thm, True)
                n = _put(P, n, m.hg[m.im], m.hg[m.im + 1], fa, fb, 1.0 if fb > fa else -1.0, MELT, on[i], on[i])
            if not sure[i]:
                n = _scan(*args, TF, on[i], x[i - 1], x[i], P, n)
                i += 1
                continue
            e = i
            while e < end and sure[e + 1] and join[e] and not (x[e] == thm and (on[e + 1] > 0 or jC > 0)):
                e += 1
            lo, hi = i - 1, e
            flo, fhi = _res(*args, TF, on[i], x[lo], True), _res(*args, TF, on[e], x[hi], False)
            if flo < 0 < fhi and hi > lo + 1:
                fa, fb = flo, fhi
                while hi > lo + 1:
                    k2 = (lo + hi) // 2
                    f = _res(*args, TF, on[k2], x[k2], False)
                    if f >= 0:
                        hi, fhi = k2, f
                        continue
                    f2 = _res(*args, TF, on[k2 + 1], x[k2], True)
                    if f2 > 0:      # the zero falls into the jump: no solution here
                        lo = hi = k2
                        flo, fhi = f, f2
                    else:
                        lo, flo = k2, f2
                if lo > i - 1:
                    n = _put(P, n, x[i - 1], x[lo], fa, flo if hi == lo else min(flo, -1e-300), 1.0, TF, on[i], on[lo])  # num (sign only)
                if hi > lo:
                    n = _put(P, n, x[lo], x[hi], flo, fhi, 1.0, TF, on[lo + 1], on[lo + 1])
                if hi < e:
                    n = _put(P, n, x[hi], x[e], fhi if hi == lo else max(fhi, 1e-300), fb, 1.0, TF, on[hi + 1], on[e])  # num (sign only)
            else:
                n = _put(P, n, x[lo], x[hi], flo, fhi, 1.0, TF, on[i], on[e])
            i = e + 1
    if shut:
        y, k, f = 0.0, nl, 0.0
        if n:
            f = P[n - 1, 3] if _switches(S, int(P[n - 1, 7])) == _switches(S, nl) else _res(*args, JP_, nl, 0.0, True)  # num (index)
    else:
        b0, first = r.h - s, n
        if b0 - r.Hl > gain * max(Hmax - b0, 0.0):
            n = _put(P, n, 0.0, cap, _res(*args, JP_, ns, 0.0, True), _res(*args, JP_, ns, cap, False), 1.0, JP_, ns, ns)
        else:
            n = _scan(*args, JP_, ns, 0.0, cap, P, n)
        if first and _switches(S, int(P[first - 1, 7])) == _switches(S, ns):  # num (index)
            P[first, 2] = P[first - 1, 3]   # num (index); the same state: T_lim at zero rate
        y, k, f = cap, ns, P[n - 1, 3]  # num (index)
    if f < 0:
        n = _put(P, n, y, y, f, np.inf, 1.0, HOT, k, k)
    return n


@njit
def _switches(S, on):
    """Sources among the first `on` that have stopped their condensate."""
    k = 0
    for n in range(on):
        k += S[n, 2] > 0  # num (index)
    return k


@njit
def _refine(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, p):
    """Root in one certified piece, as its unknown."""
    x2, x1, f2, f1, _, k, sd = p[:7]  # num (index)
    kind, on = int(k), int(sd)
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, on)
    size = m.T0 + p[1] if kind == TF else r.rv * r.a
    x3, f3 = x2, f2
    while f1 != 0 and f2 != 0:
        w = 0.05 * m.tol * size  # num
        if abs(x2 - x1) <= 2 * w:
            break
        w /= abs(x2 - x1)
        t = min(max(_next(x1, f1, x2, f2, x3, f3), w), 1 - w)
        x = x1 + t * (x2 - x1)
        f = _res(*args, x, True)
        if (f > 0) == (f1 > 0):
            x3, f3 = x1, f1
        else:
            x3, f3, x2, f2 = x2, f2, x1, f1
        x1, f1 = x, f
    return x1 if abs(f1) < abs(f2) else x2


@njit
def solve_ring(m, tab, sat, s, r, H, Hold, liq, dx, dt, Hfold, gain, W, P):
    """Cell means, trace and PE rate of one interval. All pieces of the path are searched. One root is taken; several only if they lie
    between the same condensation switches and the residual rises all the way from the saved trace to the next one. Returns
    Tf, Hf, J_P, number of evaporating sources, branch, number of roots. For the record only: P, all pieces; W[9, 3:]: piece taken, piece and
    residual at the saved trace (several roots), the unknown."""
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W)
    W[10, 0] = 0.0  # num (index)
    P[:] = np.nan
    W[9, 3], W[9, 4], W[9, 5], W[9, 6] = -1.0, -1.0, np.nan, np.nan  # num (index)
    cap, thl = r.rv * r.a, r.Tlim - m.T0
    if r.fixed and (r.f <= 0.0 or r.blocked or _res(*args, JP_, 0, 0.0, True) >= 0):   # measured exchange: only the PE rate is asked for
        return m.T0, 0.0, 0.0, 0, 0, 1
    n = _path(*args, gain, cap, P)
    pick, roots, least, most, end = -1, 0, len(r.S), 0, 1.0
    for i in range(n):
        fa, fb = P[i, 2], P[i, 3]  # num (index)
        if fa * fb < 0 or fb == 0 or (fa == 0 and end != 0):
            k = _switches(r.S, int(P[i, 6]))  # num (index)
            P[i, 8] = 1.0  # num (index)
            pick, roots, least, most = i, roots + 1, min(least, k), max(most, k)
        end = fb
    if roots == 0:
        raise ValueError("E1: no surface state: evaporation and predicted condensate exclude each other" if _switches(r.S, len(r.S)) else "E1: surface below T0")   # [R4]
    if most > least:
        raise ValueError("E1: solutions on both sides of the condensation switch")
    if roots > 1:   # [R2]
        th0, i = _temp(m, Hfold, _guess(m, Hfold))[0], 0
        while i < n - 1 and (P[i, 5] == TF and P[i, 1] < th0 or P[i, 5] == MELT and P[i, 1] < Hfold or P[i, 5] == TF and th0 >= thl):  # num (index)
            i += 1
        if P[i, 4] > 0 and P[i, 2] * P[i, 3] > 0 or P[i, 5] != TF:  # num (index)
            f0 = P[i, 2]  # num (index)
        else:
            f0 = _res(*args, TF, int(P[i, 6]), min(max(th0, P[i, 0]), P[i, 1]), False)  # num (index)
        up = f0 <= 0
        W[9, 4], W[9, 5] = i, f0  # num (index)
        while True:
            if i < 0 or i >= n or P[i, 4] <= 0 or _switches(r.S, int(P[i, 6])) != least or _switches(r.S, int(P[i, 7])) != least:  # num (index)
                raise ValueError("E1: several surface states and no unique continuation from the saved one")
            if P[i, 3] >= 0 if up else P[i, 2] <= 0:  # num (index)
                break
            i += 1 if up else -1
        pick = i
    kind, on = int(P[pick, 5]), int(P[pick, 6])  # num (index)
    W[9, 3] = pick  # num (index)
    J = x = _refine(*args, P[pick]) if kind == TF or kind == JP_ else P[pick, 0]
    W[9, 6] = x  # num (index)
    H[:] = Hold    # the end state does not depend on the search
    if kind == TF:
        J = 0.0
        _res(*args, TF, on, x, True)
        Ts = m.T0 + x
    elif kind == MELT:
        J, Ts = 0.0, m.T0 + m.tg[m.im]
        _res(*args, TF, on, m.tg[m.im], True)
    else:
        Ts = r.Tlim
        _res(*args, JP_, on, J, True)
    j, F0 = surface(m, s, r, Ts, J, exchange(tab, sat, s, r.S, Ts, on))[:2]
    Hf = face(m, H[0], j, F0, 0.5 * dx[0])
    Tf = m.T0 + _temp(m, Hf, _guess(m, Hf))[0]
    if not (abs(Hf - r.Hl) <= m.lim * r.Hl if kind == JP_ else Hf >= r.Hl * (1 - m.lim) if kind == HOT else abs(Tf - Ts) <= m.lim * Ts):
        raise ValueError("E1: the surface equation has no solution where its residual changes sign")
    shut = r.f <= 0.0 or r.blocked
    branch = 0 if kind < JP_ else 1 if kind == JP_ else (4 if r.f <= 0.0 else 3) if shut else 2  # num (index)
    return Tf, Hf, J, on, branch, roots


@njit
def face_residual(m, H1, Hf, j, F0, size, dl):
    """|Rf| over conductive, advective and individual surface terms: as it is, and after 64 eps of the conductivity integrals; and |Rf| in eps of
    those integrals. The first is above the limit through roundoff alone where the terms are small."""
    a, b = _temp(m, H1, _guess(m, H1))[0], _temp(m, Hf, _guess(m, Hf))[0]
    q = _kint(m, a, b) / dl
    R, e, d = abs(q - j * Hf - F0), EPS * (_kint(m, 0.0, a) + _kint(m, 0.0, b)) / dl, abs(q) + abs(j * Hf) + size
    if not R > 0:
        return 0.0, 0.0, 0.0
    left = max(R - 64 * e, 0.0)  # num (roundoff term as for the cells)
    return R / d if d > 0 else np.inf, left / d if d > 0 else np.inf if left > 0 else 0.0, R / e if e > 0 else np.inf


def resolved(x):
    """x: [3, ring] of face_residual. The largest residual that roundoff does not explain: what the registered limit applies to besides the second row."""
    return float(np.max(np.where(x[2] > TRACE_EPS, x[0], 0.0)))  # num (index)


@njit
def first_cell_gain(m, dx, dt):
    """Bound of (k1/dl) dT1/dF0: response of the first cell to surface heat with the smallest k and cp of the tables (a resistor
    network, whose input resistance falls with every conductance); factor 2 for advection and the slope of k."""
    y = 0.0
    for i in range(len(dx) - 1, -1, -1):
        y += m.rho * dx[i] * m.cpn / dt
        if i:
            y = 1.0 / (1.0 / y + 0.5 * dx[i] / m.kn + 0.5 * dx[i - 1] / (m.kn if i > 1 else m.kxm))
    return 2 * m.kxm / (0.5 * dx[0]) / y  # num


# ---------------------------------------------------------------------------------------------- interface
@dataclass
class State:
    """Committed target at t = t0 + n intervals; per ring unless noted. Never changed in place."""
    n: int
    t: float
    H: np.ndarray            # J/kg above solid at T0, [ring, cell]
    d: np.ndarray            # surface displacement, m (positive into the sample, signed)
    melt_max: np.ndarray     # largest contiguous melt thickness so far, m
    Z: np.ndarray            # deepest melt front below the original plane while molten, m
    molten: np.ndarray       # ever molten
    D: float                 # crater proxies (scalar), m, non-decreasing
    R: float
    excess: np.ndarray       # standing retained energy of the first cell above H_l(Tlim), J/m2
    Hf: np.ndarray           # surface trace, J/kg: a diagnostic and the start of the branch search, no stored energy
    Hlim: np.ndarray         # H_l(Tlim) of the last interval, J/kg
    cum: dict = field(default_factory=dict)    # sums per ring
    peak: dict = field(default_factory=dict)   # maxima


@dataclass
class Feedback:
    A_open: np.ndarray            # exposed area at the start of the interval, m2
    last: np.ndarray | None = None   # receipt of the preceding interval, [len(RECEIPT), ring]
    open_now: np.ndarray | None = None   # exposed gas columns at the start of the interval
    seg: np.ndarray | None = None    # segment records of the preceding interval (e1_wire.segment_dtype); None only if every ring is one gas column


@dataclass
class Packet:
    t: float
    dt: float
    n: int
    v: np.ndarray            # [len(PACKET), ring]
    D: float
    R: float
    prov: np.ndarray         # provisional receipt, [len(RECEIPT), ring]
    branch: np.ndarray
    blocked: np.ndarray
    H: np.ndarray            # predictor's end state
    Hf: np.ndarray           # its surface trace
    fv: float                # largest local residual of the cells
    face: float              # and of the surface equation
    evals: np.ndarray        # [ring, 3]: number of solutions found, Newton iterations, pieces certified by slopes
    courant: float           # largest |j| dt/(rho_t dx_min)
    history: tuple           # pressure and weight of the predictor's sources, [segment, column]
    trace: np.ndarray        # face_residual, [3, ring]
    root: np.ndarray         # [len(ROOT), ring]
    pieces: list             # records of the rings with several roots

    def __getattr__(self, k):
        if k in PACKET:
            return self.v[PACKET.index(k)]
        raise AttributeError(k)


CHANNELS = ("K_kg", "K_Js", "P_kg", "P_Js", "C_kg", "C_Js", "W_J", "L_J")   # settled; Js: above solid at T0
# diagnostics of the lag (1223-L, check 2), shifted energies. Knight at the served Ts on the exposure of the interval: ring-centre pressure (centre),
# the columns' pressures (same), those of the preceding interval (old). lag0, lag1: |change of the PE energy| solved again with the predicted
# other exchange and with the measured Knight part alone; lag_switch: the part of lag_J where PE changes between on and off. *_miss: rebuilt against measured
LAG = ("K_centre_J", "K_same_J", "K_old_J", "K_space_J", "K_delay_J", "K_mask_J", "lag0_J", "lag1_J", "lag_switch_J", "lag_switch_n", "K_miss_kg", "K_miss_J", "L_miss_J")
CUM = ("gross_kg_m2", "deposit_kg_m2", "Q_bot_J", "store_J", "residual_J", "abs_J", "lag_J", "lag_net_J", "overdraw_m2s", "unsat_m2s",
       "offered_kg", "above_Tc_m2s", "excess_reclass_J", "excess_in_J", "excess_out_J", "excess_crossings", "excess_unsat_J", "blocked_m2s", "traced_n") + LAG + RECEIPT[:12]  # num (index)
CUM += tuple(a + "_" + c for a in ("prov", "settled", "abs_settled") for c in CHANNELS)


def shifted(rec, s):
    """CHANNELS of a receipt."""
    r = dict(zip(RECEIPT, rec))
    return np.stack([r["K_kg"], r["K_J"] - s * r["K_kg"], r["P_kg"], r["P_J"] - s * r["P_kg"],
                     r["C_kg"], r["C_J"] - s * r["C_kg"], r["W_J"], r["L_J"]])


class E1Target:
    def __init__(self, mat: tm.Material, laser: tm.Laser, r, eos: E1Eos, dz=None):
        if laser.waveform:
            raise E1Error("E1 is registered for the Gaussian pulse")
        self.mat, self.laser, self.r, self.eos = mat, laser, np.asarray(r, float), eos
        self.A = tm.ring_area(self.r)
        self.dz = tm.depth_grid() if dz is None else np.asarray(dz, float)
        self.zface = np.concatenate([[0.0], np.cumsum(self.dz)])
        hg = eos.hg
        self.m = Mat(eos.Tg - eos.T0, hg, int(np.argmax(eos.Tg == mat.Tm)), eos.T0, mat.Tm, mat.Lm, mat.rho, mat.Tks, mat.ks, mat.Tkl, mat.kl,
                     mat.Tr, mat.rr, mat.wp2, mat.omega, tm.EPS0, mat.A_RT - mat.A_D_RT, *self._tables(mat, eos), TOL, LIMIT)
        self.gain = {}
        self.h_sol = float(hg[self.m.im])   # solid at Tm
        self.columns(self.r, e1_wire.ring_edges(self.r))

    def columns(self, centres, edges):
        """Gas columns: overlaps with the rings (column, ring, area) and pulse fraction per m2 at the centres. Default: one column per ring."""
        self.col, self.ring, self.area = e1_wire.overlaps(self.r, np.asarray(edges, float))
        if np.any(np.abs(self.sum(self.area) - self.A) > 1e-12 * self.A):  # num (roundoff)
            raise E1Error("the gas columns do not cover the rings")
        self.x, w = np.asarray(centres, float), self.laser.w
        self.plain = np.array_equal(self.x, self.r)
        self.beam = 2 / (math.pi * w * w) * np.exp(-2 * self.x ** 2 / (w * w))  # math

    def sum(self, v):
        """Overlaps -> rings."""
        return np.bincount(self.ring, v, len(self.r))

    @staticmethod
    def _tables(mat, eos):
        """Exact-integral form of k(T) and the bounds used to certify the branches."""
        Tk = [np.array([eos.T0, *(x for x in mat.Tks if eos.T0 < x < mat.Tm), mat.Tm]), np.array([mat.Tm, *(x for x in mat.Tkl if x > mat.Tm), 1e6])]  # num (beyond every table)
        k = [np.interp(Tk[0], mat.Tks, mat.ks), np.interp(Tk[1], mat.Tkl, mat.kl)]
        up = eos.hg[1:] > eos.hg[:-1]
        cp = np.diff(eos.hg)[up & (np.diff(eos.Tg) > 0)] / np.diff(eos.Tg)[up & (np.diff(eos.Tg) > 0)]
        kx = np.concatenate([Tk[0], Tk[1][1:]]) - eos.T0
        kg = np.concatenate([np.diff(y) / np.diff(x) for x, y in zip(Tk, k)])
        nodes = np.concatenate([[eos.T0], mat.Tr, [eos.Tg[-1]]])
        dA = np.zeros(len(nodes) - 1)
        for q, (x, y) in enumerate(zip(nodes[:-1], nodes[1:])):
            if y > x:   # sampled; the resistivity is linear on the segment
                z = np.linspace(x, y, 65)  # num
                dA[q] = 1.1 * max(np.max(np.diff(mat.absorptance(z)) / np.diff(z)), 0.0)  # num (margin)
        ks = np.concatenate(k)
        return kx, np.concatenate([k[0][:-1], k[1][:-1]]), kg, ks.min(), k[0].min(), ks.max(), cp.min(), cp.max(), dA

    def _gain(self, dt):
        if dt not in self.gain:
            self.gain[dt] = first_cell_gain(self.m, self.dz, dt)
        return self.gain[dt]

    def initial(self) -> State:
        nr = len(self.r)
        z = np.zeros(nr)
        return State(0, 0.0, np.zeros((nr, len(self.dz))), z, z, z, np.zeros(nr, bool), 0.0, 0.0, z, z,
                     self.eos.H_l(self.eos.Tlim(np.full(nr, self.mat.p0))), {k: z for k in CUM},
                     {"T_top": np.full(nr, self.eos.T0), "T_cell": np.full(nr, self.eos.T0), "excess_J_m2": z, "overdraw_J_kg": z, "unsat_J_kg": z, "face": 0.0, "face_raw": 0.0, "face_resolved": 0.0, "face_eps": 0.0, "courant": 0.0, "courant_pred": 0.0, "fv": 0.0})

    def T_of(self, H):
        return np.array([self.m.T0 + _temp(self.m, h, _guess(self.m, h))[0] for h in H])

    def pulse_mean(self, t, dt):
        """Mean incident intensity over [t, t + dt] at the column centres."""
        sg = self.laser.fwhm / (2 * math.sqrt(2 * math.log(2.0))) * math.sqrt(2.0)  # math
        x = [(q - self.laser.t_peak) / sg for q in (t, t + dt)]
        frac = 0.5 * (math.erf(x[1]) - math.erf(x[0])) if x[0] * x[1] < 0 else 0.5 * abs(math.erfc(abs(x[0])) - math.erfc(abs(x[1])))  # math
        return self.laser.E * frac / dt * self.beam

    def _records(self, rec, seg, dt):
        """The segment records; for one column per ring made from the receipt, which may then hold a fractional exposure."""
        if seg is not None:
            return {k: np.asarray(seg[k], float) for k in seg.dtype.names}
        if not self.plain:
            raise E1Error("segment records are missing")
        q = dict(zip(RECEIPT, rec))
        return {"duration": np.array([dt]), "p": q["p_mean"][None], "trans": q["trans_mean"][None], "open": q["open_m2s"][None] / (self.A * dt), **{k: q[k][None] for k in e1_wire.OVERLAP}}

    def _sources(self, fb, f, t, dt):
        """Per ring: rows of Ring.S, wall heat and light; and pressure and weight per segment and column."""
        i, k, A, s = self.col, self.ring, self.area, self.eos.s
        if fb.last is None:
            one = np.ones((1, len(self.x)))
            g = {"duration": np.array([dt]), "p": self.mat.p0 * one, "trans": one, "open": one, **{c: np.zeros((1, len(A))) for c in e1_wire.OVERLAP}}
        else:
            g = self._records(fb.last, fb.seg, dt)
        if fb.open_now is None:      # one column per ring, or everything exposed
            if not self.plain and np.any(f < 1):
                raise E1Error("the exposed columns are missing")
            now = f if self.plain else np.ones(len(self.x))
        else:
            now = np.asarray(fb.open_now, float)
        if np.any(np.abs(self.sum(A * now[i]) - f * self.A) > 1e-9 * self.A):  # num
            raise E1Error("exposed area and exposed columns differ")
        d, o = g["duration"][:, None], g["open"]
        D = (d * o).sum(0)
        w = np.where(D > 0, d * o / np.where(D > 0, D, 1.0), d / d.sum())
        x = A * now[i] / self.A[k]
        rate = now[i] / self.A[k] / np.where(D > 0, D, np.inf)[i]     # of an amount of the preceding interval, per ring area and second
        C = np.stack([g["C_kg"], g["C_J"] - s * g["C_kg"], g["C_kin_J"]]) * rate
        S = np.stack([w[:, i] * x, g["p"][:, i], *C], -1)
        W = self.sum(g["W_J"].sum(0) * rate)
        e = np.concatenate([[0.0], np.cumsum(g["duration"])]) / g["duration"].sum()   # the segments' shares of the interval, now ahead
        I = sum(np.minimum(tau, 1.0) * self.pulse_mean(t + a * dt, (b - a) * dt) * (b - a) for tau, a, b in zip(g["trans"], e[:-1], e[1:]))
        qI = self.sum(A * np.broadcast_to(I, self.x.shape)[i]) / self.A
        out = []
        for q in range(len(self.r)):
            R = S[:, (k == q) & (now[i] > 0)].reshape(-1, 5)  # num (index)
            R = R[(R[:, 0] > 0)]
            out.append(np.ascontiguousarray(R[np.argsort(R[:, 1], kind="stable")]))
        return out, W, qI, (g["p"], w)

    def knight(self, Ts, p, w):
        """Knight mass, shifted and kinetic energy per ring at its Ts; p, w: [segment, column]; w: exposed time or weight."""
        X = np.zeros((3, len(self.area)))
        for q, (i, k) in enumerate(zip(self.col, self.ring)):
            S = np.zeros((len(p), 5))  # num (index)
            S[:, 0], S[:, 1] = w[:, i], p[:, i]
            X[:, q] = exchange(self.eos.tab, self.eos.sat, self.eos.s, S[np.argsort(p[:, i])], Ts[k], len(p))[:3]  # num (index)
        return X

    def _check_H(self, H, what):
        if not (np.isfinite(H).all() and H.min() >= -1e-12 * self.h_sol and H.max() <= self.eos.hg[-1]):  # num (roundoff)
            raise E1Error(f"{what}: enthalpy outside the table ({H.min():g}..{H.max():g} J/kg)")

    def _work(self):
        return np.zeros((11, max(len(self.dz) + 1, 7)))  # num (index)

    @staticmethod
    def _pieces(S):
        return np.full((400 + 4 * len(S), 9), np.nan)  # num (pieces, record)

    @staticmethod
    def branches(n, i, stage, S, W, P, Hfold, why=None):
        """Record of a ring whose search found several roots or failed: all pieces in full precision. A sign change between two pieces is a jump, not a root;
        a direction that is null marks the stretch where the search gave up."""
        q = P[~np.isnan(P[:, 0])]
        cut = np.concatenate([[0], np.cumsum(S[:, 2] > 0)])  # num (index)
        on, last = (q[:, k].astype(int) for k in (6, 7))  # num (index)
        w = [None if np.isnan(x) else float(x) for x in W[9, 3:7]]  # num (index)
        d = {"n": n, "ring": i, "stage": stage, "Hf_saved": float(Hfold), "sources": len(S), "roots": int(np.nansum(q[:, 8])),  # num (index)
             "lo": q[:, 0], "hi": q[:, 1], "r_lo": q[:, 2], "r_hi": q[:, 3], "direction": [None if np.isnan(x) else int(x) for x in q[:, 4]], "holds_root": [bool(x == 1) for x in q[:, 8]],  # num (index)
             "kind": [KIND[int(k)] for k in q[:, 5]], "on": on, "on_end": last, "switched": cut[on], "switched_end": cut[last],  # num (index)
             "taken": int(w[0]) if len(q) and w[0] >= 0 else None, "saved_piece": int(w[1]) if len(q) and w[1] >= 0 else None, "r_saved": w[2], "x": w[3], "failure": why}
        return {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in d.items()}

    def predict(self, st: State, fb: Feedback, t, dt) -> Packet:
        """Section 3, items 3 and 4: the interval [t, t + dt] with the preceding interval's means and rates."""
        eos, A, nr = self.eos, self.A, len(self.r)
        if abs(t - st.t) > 1e-9 * dt or not dt > 0:  # num
            raise E1Error(f"predict at {t!r} s from a state at {st.t!r} s")
        t = st.t   # one clock: the knot of the saved state
        Ao = np.asarray(fb.A_open, float)
        if not (Ao.shape == A.shape and np.isfinite(Ao).all() and np.all(Ao >= 0) and np.all(Ao <= A * (1 + LIMIT))):
            raise E1Error("exposed area outside 0..A_ring")
        f = np.minimum(Ao / A, 1.0)
        if fb.last is None:
            if st.n:
                raise E1Error("the receipt of the preceding interval is missing")
            tau, p = np.ones(nr), np.full(nr, self.mat.p0)
        else:
            if np.shape(fb.last) != (len(RECEIPT), nr) or not (np.isfinite(fb.last).all() and np.all(fb.last[RECEIPT.index("p_mean")] > 0)):
                raise E1Error("feedback: wrong shape, non-finite value or pressure not positive")
            q = dict(zip(RECEIPT, fb.last))
            tau, p = np.minimum(q["trans_mean"], 1.0), q["p_mean"]
        Tlim, blocked = eos.Tlim(p), p >= eos.p_b * (1 - 1e-12)  # num (existing roundoff guard)
        S, qW, qI, history = self._sources(fb, f, t, dt)   # [R3, R5]
        v, prov, H = np.zeros((len(PACKET), nr)), np.zeros((len(RECEIPT), nr)), st.H.copy()
        branch, evals, fv, cour = np.zeros(nr, int), np.zeros((nr, 3), int), 0.0, 0.0
        trace, root, several = np.zeros((3, nr)), np.zeros((len(ROOT), nr)), []
        liq, Hlim, Hf, gain, dl = st.H >= self.h_sol, eos.H_l(Tlim), np.zeros(nr), self._gain(dt), 0.5 * self.dz[0]
        for i in range(nr):
            r, W, B = None, self._work(), self._pieces(S[i])
            try:
                rv, h, a = pe_state(eos.tab, eos.sat, Tlim[i])
                r = Ring(qI[i], f[i], p[i], qW[i], S[i], Tlim[i], rv, h, a, float(Hlim[i]), bool(blocked[i]), 0.0, 0.0, False)
                args = (self.m, eos.tab, eos.sat, eos.s, r)
                Tf, Hf[i], JP, on, branch[i], evals[i, 0] = solve_ring(*args, H[i], st.H[i], liq[i], self.dz, dt, st.Hf[i], gain, W, B)
                evals[i, 1:] = W[9, 0], W[9, 2]  # num (index)
                b = B[int(W[9, 3])]  # num (index)
                root[:, i] = st.Hf[i], b[5], on, _switches(r.S, on), *b[:5], W[9, 6], Hf[i]  # num (index)
                if not (b[4] == 1 and b[2] <= 0 <= b[3]):  # num (index); 1224-A: a guard, the search cannot return this inside the gas table
                    raise ValueError("E1: the surface residual does not rise through zero at the root taken")
                if evals[i, 0] > 1:
                    several.append(self.branches(st.n, i, "packet", S[i], W, B, st.Hf[i]))
                Ts = min(Tf, Tlim[i])
                X = exchange(eos.tab, eos.sat, eos.s, r.S, Ts, on)
                j, F0, al, size = surface(self.m, eos.s, r, Ts, JP, X)
                fv = max(fv, fv_residual(self.m, H[i], st.H[i], liq[i], self.dz, dt, j, F0, 0.0, W))
                trace[:, i] = face_residual(self.m, H[i, 0], Hf[i], j, F0, size, dl)
            except ValueError as e:
                raise E1Error.ring(f"ring {i}, t = {t:g} s: {e}", i, r, st.H[i], H[i], self.branches(st.n, i, "packet", S[i], W, B, st.Hf[i], str(e))) from None
            cour = max(cour, abs(j) * dt / (self.mat.rho * self.dz.min()))
            u, x = JP / rv, A[i] * dt
            v[:, i] = Ts, al, Tlim[i], rv, h, a, JP
            prov[:, i] = (X[0] * x, (X[1] + eos.s * X[0]) * x, X[2] * x, JP * f[i] * x, JP * f[i] * x * (h + 0.5 * u * u), JP * f[i] * x * 0.5 * u * u,  # num (index)
                          X[3] * x, (X[4] + eos.s * X[3]) * x, X[5] * x, r.qW * x, al * qI[i] * x, f[i] * x, p[i], tau[i])  # num (index)
        self._check_H(H, "predictor")
        fr = float(trace[1].max())
        if max(fv, fr, resolved(trace)) > LIMIT:
            raise E1Error(f"predictor residual {fv:g}, surface {fr:g}, {resolved(trace):g} before the allowance")
        return Packet(t, dt, st.n, v, st.D, st.R, prov, branch, blocked, H, Hf, fv, fr, evals, cour, history, trace, root, several)

    def _receipt(self, rec, pk):
        """The refusals of docs/E1_INTERFACE.md."""
        rec = np.asarray(rec, float)
        if rec.shape != pk.prov.shape or not np.isfinite(rec).all():
            raise E1Error("receipt: wrong shape or non-finite value")
        q = dict(zip(RECEIPT, rec))
        op, one, kin = q["open_m2s"], 1 + LIMIT, 0.5 * (pk.J_P / pk.rho_v) ** 2
        bad = [n for n, x in {
            "negative amount": [q[k] < 0 for k in RECEIPT if k != "W_J"],
            "exposed area-time": [op > self.A * pk.dt * one],
            "exchange on a sealed ring": [(op == 0) & (q[k] != 0) for k in ("K_kg", "P_kg", "C_kg", "W_J")],
            "energy without mass": [(q[c + "_kg"] == 0) & (q[c + "_J"] != 0) for c in "KPC"],
            "kinetic part": [q[c + "_kin_J"] > q[c + "_J"] * one for c in "KPC"],
            "pressure not positive": [q["p_mean"] <= 0],
            "phase explosion differs from the offer": [abs(q["P_kg"] - pk.J_P * op) > LIMIT * pk.J_P * op],   # every open overlap takes it
            "phase-explosion energy": [abs(q["P_J"] - q["P_kg"] * (pk.h + kin)) > LIMIT * q["P_J"]],
            "phase-explosion kinetic part": [abs(q["P_kin_J"] - q["P_kg"] * kin) > LIMIT * q["P_kin_J"]],
            "transmission": [q["trans_mean"] > one]}.items() if np.any(x)]
        if bad:
            raise E1Error("receipt: " + ", ".join(bad))
        return rec, q

    def settle(self, st: State, receipt, pk: Packet, seg=None):
        """Section 3, items 6 and 7: the interval again from the saved state with the receipts; returns the new state and a row.
        seg: the segment records, used by the diagnostics only."""
        if pk.n != st.n or pk.t != st.t:
            raise E1Error("packet and state belong to different intervals")
        rec, q = self._receipt(receipt, pk)
        eos, A, dt, rho, nr = self.eos, self.A, pk.dt, self.mat.rho, len(self.r)
        G, prov = shifted(rec, eos.s), shifted(pk.prov, eos.s)
        kK, eK, kP, eP, kC, eC, W_J, L_J = G / (A * dt)
        j = kK + kP - kC
        F0 = L_J + W_J - eK - eP + eC
        cour = np.abs(j) * dt / (rho * self.dz.min())
        if cour.max() > 1:
            raise E1Error(f"settlement: recession {cour.max():g} of the first cell in one interval")
        H, Hx, liq = st.H.copy(), st.H.copy(), st.H >= self.h_sol   # from the saved state: no exchange leaves it exactly alone
        Hlim, fv, trace, JL, Hf, dl, gain = eos.H_l(pk.Tlim), 0.0, np.zeros((3, nr)), np.zeros((3, nr)), np.zeros(nr), 0.5 * self.dz[0], self._gain(dt)  # num (stages)
        size, F32, several = L_J + np.abs(W_J) + eK + eP + eC, np.zeros(nr), []
        for i in range(nr):
            W, r, B, stage = self._work(), None, self._pieces(NONE), "settlement"
            try:
                column(self.m, H[i], st.H[i], liq[i], self.dz, dt, j[i], F0[i], 0.0, W)
                fv = max(fv, fv_residual(self.m, H[i], st.H[i], liq[i], self.dz, dt, j[i], F0[i], 0.0, W))
                Hf[i] = face(self.m, H[i, 0], j[i], F0[i], dl)
                trace[:, i] = face_residual(self.m, H[i, 0], Hf[i], j[i], F0[i], size[i], dl)
                F32[i] = W[3, 1] + W[4, 1]  # num (index)
                # lag diagnostic: complementarity with the recorded limit; 0: predicted exchange, 1: with the measured Knight part, 2: all measured
                g0, fs = prov[:, i] / (A[i] * dt), pk.prov[RECEIPT.index("open_m2s"), i] / (A[i] * dt)
                pre = g0[7] + g0[6] + g0[5]  # num (index)
                for q_, (j0, F, f) in enumerate(((g0[0] - g0[4], pre - g0[1], fs), (kK[i] - g0[4], pre - eK[i], fs), (kK[i] - kC[i], F0[i] + eP[i], q["open_m2s"][i] / (A[i] * dt)))):  # num (index)
                    r = Ring(0.0, f, 0.0, 0.0, NONE, pk.Tlim[i], pk.rho_v[i], pk.h[i], pk.a[i], Hlim[i], bool(pk.blocked[i]), j0, F, True)
                    stage = f"lag{q_}"
                    y = solve_ring(self.m, eos.tab, eos.sat, eos.s, r, Hx[i], st.H[i], liq[i], self.dz, dt, st.Hf[i], gain, W, B)
                    JL[q_, i] = y[2]
                    if y[-1] > 1:
                        several.append(self.branches(st.n, i, stage, NONE, W, B, st.Hf[i]))
            except ValueError as e:
                raise E1Error.ring(f"settlement, ring {i}, t = {pk.t:g} s: {e}", i, r, st.H[i], H[i], self.branches(st.n, i, stage, NONE, W, B, st.Hf[i], str(e))) from None
        self._check_H(H, "settlement")
        fr = float(trace[1].max())
        if max(fv, fr, resolved(trace)) > LIMIT:
            raise E1Error(f"settlement residual {fv:g}, surface {fr:g}, {resolved(trace):g} before the allowance")
        # heat and mass ledgers
        store = rho * (H * self.dz).sum(1) * A
        dstore = rho * ((H - st.H) * self.dz).sum(1) * A
        Qbot = np.where(j < 0, -j * H[:, -1], 0.0) * dt * A
        flux = G[7] + G[6] - G[1] - G[3] + G[5]  # num (index)
        mag = np.abs(G[[1, 3, 5, 6, 7]]).sum(0)  # num (index)
        d = st.d + j * dt / rho
        Tf, T1, cell = self.T_of(Hf), self.T_of(H[:, 0]), rho * self.dz[0]
        exc, was = (np.maximum(x - Hlim, 0.0) * cell for x in (H[:, 0], st.H[:, 0]))
        open_, g = q["open_m2s"] > 0, Hf - Hlim      # g: surface enthalpy above the limit after settlement
        over = np.where((rec[3] > 0) & (g < -LIMIT * Hlim), -g, 0.0)
        unsat = (g > LIMIT * Hlim) & ~pk.blocked & open_ & (pk.J_P < pk.rho_v * pk.a * (1 - LIMIT))
        moved = exc - was                            # at the new threshold; the rest of the change is a new threshold
        pe_J = lambda J, x: J * x * (pk.h + 0.5 * (J / pk.rho_v) ** 2 - eos.s)  # noqa: E731
        lagQ, lag = pe_J(JL[2], q["open_m2s"]), self._lag(rec, seg, pk)  # num (index)
        off = np.abs(lagQ - G[3])  # num (index)
        turn = (JL[2] > 0) != (pk.J_P > 0)  # num (index)
        lag.update({f"lag{k}_J": np.abs(pe_J(JL[k], pk.prov[RECEIPT.index("open_m2s")]) - prov[3]) for k in (0, 1)},  # num (index)
                   lag_switch_J=np.where(turn, off, 0.0), lag_switch_n=turn)
        # melt and crater proxies (section 3)
        lm = H >= self.h_sol
        ell = self.zface[np.where(lm.all(1), H.shape[1], np.argmin(lm, 1))]
        fl = (np.clip((H - self.h_sol) / self.mat.Lm, 0.0, 1.0) * self.dz).sum(1) if self.mat.Lm > 0 else 0.0 * ell
        now = ell > 0
        Z = np.where(now, np.where(st.molten, np.maximum(st.Z, d + ell), d + ell), st.Z)
        molten = st.molten | now
        D, R = st.D, st.R
        if molten.any():
            D = max(D, float((Z * A)[molten].sum() / A[molten].sum()))
            R = max(R, float(self.r[molten].max()))
        add = {**dict(zip(RECEIPT[:12], rec[:12])),  # num (index)
               "gross_kg_m2": (kK + kP) * dt, "deposit_kg_m2": kC * dt, "Q_bot_J": Qbot, "store_J": dstore, "residual_J": dstore + Qbot - flux,
               "abs_J": mag, **lag, "lag_J": off, "lag_net_J": lagQ - G[3], "overdraw_m2s": np.where(over > 0, q["open_m2s"], 0.0), "unsat_m2s": np.where(unsat, q["open_m2s"], 0.0),
               "offered_kg": pk.J_P * A * dt, "above_Tc_m2s": np.where(T1 > self.mat.Tc, A * dt, 0.0),
               "excess_reclass_J": (was - st.excess) * A, "excess_in_J": np.maximum(moved, 0.0) * A, "excess_out_J": np.maximum(-moved, 0.0) * A,
               "excess_crossings": (H[:, 0] > Hlim) != (st.H[:, 0] > Hlim), "traced_n": pk.evals[:, 0] > 1 if pk.evals is not None else 0 * j, "excess_unsat_J": np.where(unsat, exc, 0.0) * A,
               "blocked_m2s": np.where(pk.blocked, q["open_m2s"], 0.0)}
        delta = G - prov
        for c, a, b in zip(CHANNELS, prov, delta):
            add["prov_" + c], add["settled_" + c], add["abs_settled_" + c] = a, b, np.abs(b)
        cum = {k: st.cum[k] + add[k] for k in CUM}
        pe, both = st.peak, np.stack([pk.trace, trace], 1)     # [face_residual, packet | settlement, ring]
        peak = {"T_top": np.maximum(pe["T_top"], Tf), "T_cell": np.maximum(pe["T_cell"], T1),
                "overdraw_J_kg": np.maximum(pe["overdraw_J_kg"], over), "unsat_J_kg": np.maximum(pe["unsat_J_kg"], np.where(unsat, g, 0.0)),
                "face": max(pe["face"], fr, pk.face), "face_raw": max(pe["face_raw"], float(both[0].max())), "face_resolved": max(pe["face_resolved"], resolved(both)),
                "face_eps": max(pe["face_eps"], float(both[2].max())), "excess_J_m2": np.maximum(pe["excess_J_m2"], exc),
                "courant": max(pe["courant"], float(cour.max())), "courant_pred": max(pe["courant_pred"], pk.courant), "fv": max(pe["fv"], fv, pk.fv)}
        new = State(st.n + 1, (st.n + 1) * dt if st.t == st.n * dt else st.t + dt, H, d, np.maximum(st.melt_max, ell), Z, molten, D, R, exc, Hf, Hlim, cum, peak)
        row = {"n": new.n, "t": new.t, "D": D, "R": R, "fv": max(fv, pk.fv), "face": max(fr, pk.face), "courant": float(cour.max()), **dict(zip(RECEIPT, rec)),
               **dict(zip(PACKET, pk.v)), "provisional": pk.prov, "settled": delta, "branch": pk.branch, "blocked": pk.blocked,
               "j": j, "d": d, "T_top": Tf, "T_top_pred": self.T_of(pk.Hf), "T_cell": T1, "g_J_kg": g, "melt": ell, "liquid": fl, "Z": Z, "excess_J_m2": exc,
               "excess_reclass_J_m2": was - st.excess, "excess_change_J_m2": moved, "F0_J_m2": F0 * dt, "F32_J_m2": F32 * dt,
               "solutions": pk.evals[:, 0] if pk.evals is not None else 0 * pk.branch, "root": pk.root, "face_raw": both[0], "face_left": both[1], "J_P_lag": JL, "lag_J": off, **{k: 1.0 * lag[k] for k in LAG}, "store_J": store, "residual_J": add["residual_J"], "pieces": several}
        return new, row

    def _lag(self, rec, seg, pk):
        """Knight flux and light of the interval formed again at the served Ts and absorptance, and the parts of the Knight mismatch."""
        q, i, k, dt = dict(zip(RECEIPT, rec)), self.col, self.ring, pk.dt
        g = self._records(rec, seg, dt)
        x = g["duration"][:, None] * g["open"]
        same = self.knight(pk.Ts, g["p"], x) * self.area
        old = self.knight(pk.Ts, *pk.history) * self.area * x.sum(0)[i]
        pc = np.array([e1_wire.at_rings(self.r, self.x, p) for p in g["p"]])     # ring centres, [segment, ring]
        cen = np.zeros(len(self.r))
        for n in range(len(self.r)):
            S = np.zeros((len(pc), 5))  # num (index)
            S[:, 0], S[:, 1] = np.array([self.area[k == n] @ y for y in x[:, i[k == n]]]), pc[:, n]
            cen[n] = exchange(self.eos.tab, self.eos.sat, self.eos.s, S[np.argsort(pc[:, n])], pk.Ts[n], len(S))[1]
        t = pk.t + np.concatenate([[0.0], np.cumsum(g["duration"])[:-1]])
        sg = self.laser.fwhm / (2 * math.sqrt(2 * math.log(2.0)))  # math
        P_t = self.laser.E / (sg * math.sqrt(2 * math.pi)) * np.exp(-0.5 * ((t - self.laser.t_peak) / sg) ** 2)  # math (at the segment start, as the gas)
        L = pk.A * self.sum(self.area * ((P_t * g["duration"]) @ g["trans"] * self.beam)[i])
        kg, sm, od, pv = self.sum(same[0]), self.sum(same[1]), self.sum(old[1]), pk.prov[1] - self.eos.s * pk.prov[0]
        miss = seg is not None       # without records there is nothing to compare
        return {"K_centre_J": cen, "K_same_J": sm, "K_old_J": od, "K_space_J": np.abs(sm - cen), "K_delay_J": np.abs(sm - od), "K_mask_J": np.abs(od - pv),
                "K_miss_kg": miss * np.abs(kg - q["K_kg"]), "K_miss_J": miss * np.abs(sm - q["K_J"] + self.eos.s * q["K_kg"]), "L_miss_J": miss * np.abs(L - q["L_J"])}

    def finish(self, st: State):
        """Totals and the target-side checks at a closed endpoint; `failed` lists what the member did not pass."""
        T = {k: float(v.sum()) for k, v in st.cum.items()}
        L = T["L_J"]
        abs_sum = {k + "_abs": float(np.abs(v).sum()) for k, v in st.cum.items()}
        dM = -float((st.d * self.A).sum()) * self.mat.rho
        M = T["K_kg"] + T["P_kg"] + T["C_kg"]
        S = shifted(np.stack([st.cum[k] for k in RECEIPT[:12]] + [0 * self.A] * 2), self.eos.s)  # num (index)
        tail = max(float(np.abs(g - st.cum["prov_" + c] - st.cum["settled_" + c]).sum() / max(np.abs(g).sum(), 1e-300))  # num (guard)
                   for c, g in zip(CHANNELS, S))
        checks = {"lag_defect": (T["lag_J"] / L if L > 0 else math.inf, 0.01),            # num (registered); registered limits
                  "target_residual_over_L": (abs(T["residual_J"]) / L if L > 0 else math.inf, 0.01),  # num (registered)
                  "target_residual_over_throughput": (abs_sum["residual_J_abs"] / T["abs_J"] if T["abs_J"] > 0 else math.inf, LIMIT),
                  "mass_identity": (abs(dM + T["K_kg"] + T["P_kg"] - T["C_kg"]) / M if M > 0 else math.inf, LIMIT),
                  "settlement_tail": (tail, LIMIT), "courant": (st.peak["courant"], 1.0), "fv_residual": (st.peak["fv"], LIMIT), "face_residual": (st.peak["face"], LIMIT), "face_resolved": (st.peak["face_resolved"], LIMIT)}
        S = {"K_miss_kg": T["K_kg"], "K_miss_J": S[1].sum(), "L_miss_J": L}  # num (index)
        checks.update({k: (T[k] / x if x > 0 else 0.0 if T[k] == 0 else math.inf, LIMIT) for k, x in S.items()})   # 1223-L, check 1
        return {"intervals": st.n, "t": st.t, "D_m": st.D, "R_m": st.R, "totals": T, "abs_totals": abs_sum, "target_mass_change_kg": dM,
                "excess_end_J": float((st.excess * self.A).sum()), "peak": {k: np.asarray(v).tolist() for k, v in st.peak.items()},
                "checks": checks, "failed": [k for k, (v, lim) in checks.items() if not v < lim], **self.drop_rebuild(st)}

    def drop_rebuild(self, st: State):
        """Parcel inputs rebuilt by the frozen rules of batch.py from gross admitted vapour and the largest melt thickness."""
        M = float((st.cum["K_kg"] + st.cum["P_kg"]).sum())
        mo = st.molten
        ell = float((st.melt_max * self.A)[mo].sum() / self.A[mo].sum()) if mo.any() else 0.0
        return {"DROP_M": max(P.get("cu_removal_efficiency") * self.laser.E * self.mat.rho - M, 0.0),
                "DROP_A0": 0.5 * P.get("rp_drop_over_jet") * ell, "melt_max_mean_m": ell}
