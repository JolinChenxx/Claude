"""E1 target, surface closure E1-r1 (astra 1223-G with 1223-K; data contract docs/E1_INTERFACE.md). Per annulus, x = depth below
the current surface, rho_t constant, cell means H_i:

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
  R3 The predictor uses the annulus mean of the pulse, exact in time and radius (the settled value is the gas side's).
  R4 Solutions on both sides of the switch between condensation and evaporation, or on none: error.
  R5 The laser reaches the whole ring (transparent rim); all other exchange scales with the exposed fraction.
"""
from __future__ import annotations

import math
from collections import namedtuple
from dataclasses import dataclass, field

import numpy as np
from numba import njit

from lipsim import params as P
from lipsim.target import model as tm
from lipsim.target.e1_eos import E1Eos, knight_state, pe_state, psat

EPS = 2.0 ** -52  # math
TOL = 1e-11       # num (scalar roots; the registered limits are 1e-9)
LIMIT = 1e-9      # num (registered)

# condensed Cu: T - T0 and H nodes, index of the solidus node, property tables, Drude constants; tolerance and limit of the solves.
# The kernel takes both from here, never from module constants, and is compiled afresh in every process (no disk cache: numba
# does not notice changed constants or changed functions of another file).
# kx, ka, kg: knots (T - T0), value and slope of k for the exact integral; kn, kns, kxm: smallest k, smallest solid k, largest k; cpn, cpx:
# extreme heat capacities; dAx: steepest rise of the absorptance per segment of rT (first: below its first node)
Mat = namedtuple("Mat", "tg hg im T0 Tm Lm rho kTs ks kTl kl rT rr wp2 om eps0 dA kx ka kg kn kns kxm cpn cpx dAx tol lim")
# one ring in one interval: laser at the surface, exposed fraction, pressure, wall heat, condensate (per ring area), PE vapour
Ring = namedtuple("Ring", "qI f p qW jC BC Tlim rv h a Hl blocked j0 F0 fixed")

RECEIPT = ("K_kg", "K_J", "K_kin_J", "P_kg", "P_J", "P_kin_J", "C_kg", "C_J", "C_kin_J", "W_J", "L_J", "open_m2s", "p_mean", "trans_mean")
PACKET = ("Ts", "A", "Tlim", "rho_v", "h", "a", "J_P")
BRANCH = ("no excess", "root", "capacity", "blocked", "sealed")   # packet.branch


class E1Error(RuntimeError):
    """state: what a failed ring was solving."""
    state: dict = {}

    @classmethod
    def ring(cls, what, i, ring, Hold, H):
        e = cls(what)
        e.state = {"ring": i, "inputs": ring._asdict() if ring else None, "H_saved": Hold.copy(), "H_trial": H.copy()}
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
        worst, low, step = 0.0, 0.0, 1.0
        for i in range(nz - 1, -1, -1):
            if i < nz - 1:
                d[i] -= cp[i] * d[i + 1]
            if it > 8:   # num: from here only to the first end of the plateau reached by a cell, where the slope changes (Katzenelson)
                for x in (hs, hl):
                    if (H[i] < x) != (H[i] + d[i] < x):
                        step = min(step, (abs(H[i] - x) + 1e-12 * x) / abs(d[i]))  # num (just past it)
        for i in range(nz):
            H[i] += step * d[i]
            low = min(low, H[i])
        for i in range(nz):   # a trial state below T0 (never accepted) crosses zero at some depth: no relative accuracy there
            worst = max(worst, abs(d[i]) / (abs(H[i]) - 1e-3 * low + 1e-200))  # num (guard)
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
def surface(m, tab, sat, s, r, Ts, JP, side):
    """Exchange per ring area at interface temperature Ts and PE rate; side 0: condensate, no evaporation; side 1: the reverse.
    Returns j, F0, A, J_K, b_K, u_K and the sum of the absolute surface terms."""
    u = JP / r.rv
    BP = r.f * JP * (r.h + 0.5 * u * u - s)
    if r.fixed:   # measured non-PE exchange
        return r.j0 + r.f * JP, r.F0 - BP, 0.0, 0.0, 0.0, 0.0, abs(r.F0) + BP
    A = absorptance(m, Ts)
    JK = bK = uK = 0.0
    if side and r.f > 0.0 and r.p < psat(sat, Ts) * (1.0 - 1e-12):  # num (roundoff of p* = p at Tlim)
        _, _, _, uK, JK, bK, _ = knight_state(tab, sat, Ts, r.p)
    jC, BC = (0.0, 0.0) if side else (r.jC, r.BC)
    BK = r.f * JK * (bK - s)
    return r.f * (JK + JP) - jC, A * r.qI + r.qW - BK - BP + BC, A, JK, bK, uK, A * r.qI + abs(r.qW) + BK + BP + abs(BC)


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
# Hf at Tm), then J_P from 0 to capacity with Hf = H_l(Tlim) (kind JP), then Hf above it at fixed rates (kind HOT).
TF, MELT, JP_, HOT = 0, 1, 2, 3


@njit
def _res(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, side, x, upper):
    """Residual of the coupled face equation times the half cell (W/m) at a point of the path; H: cell means there."""
    thl = r.Tlim - m.T0
    th, J = (x, 0.0) if kind == TF else (thl, x)
    j, F0 = surface(m, tab, sat, s, r, m.T0 + th, J, side)[:2]
    W[9, 0] += column(m, H, Hold, liq, dx, dt, j, F0, W[9, 1], W)  # num (index)
    Hf = _enth(m, th, upper) if kind == TF else r.Hl
    return _kint(m, _temp(m, H[0], _guess(m, H[0]))[0], th) - 0.5 * dx[0] * (j * Hf + F0)


@njit
def _scan(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, side, a, b, sure, P, n):
    """Cuts [a, b] into pieces on which the residual is monotone or has no root and appends them to P: a, b, values there,
    direction (0: no root, direction open), kind, side. sure: monotone rising by the bounds of solve_ring. Otherwise by one-sided slopes
    at both ends that differ by less than half; what is still open at the smallest width fails."""
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, side)
    stack = [(a, b)]
    small = 1e-7 * (b - a)  # num
    while len(stack):
        x, y = stack.pop()
        fx = _res(*args, x, True)
        if sure:
            fy, d = _res(*args, y, False), 1.0
        else:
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
                raise ValueError("E1: unresolved branch: turning point of the surface equation at a root")
            else:
                stack.append((0.5 * (x + y), y))
                stack.append((x, 0.5 * (x + y)))
                continue
        if n == len(P):
            raise ValueError("E1: unresolved branch: too many pieces")
        P[n] = np.array([x, y, fx, fy, d, float(kind), float(side)])
        n += 1
    return n


@njit
def _path(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, gain, cap, P):
    """All pieces of the path. Rising by bounds: conduction k/dl outweighs the growth of the absorbed light, enlarged by the
    response of the first cell (gain), and vapour carries more enthalpy than anything it is drawn from."""
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W)
    dl, thl, thm, n = 0.5 * dx[0], r.Tlim - m.T0, m.tg[m.im], 0
    Hmax = 1.1 * Hold.max()  # num (margin)
    shut = r.f <= 0.0 or r.blocked
    con = r.jC > 0.0 and not r.fixed
    thK = np.inf   # evaporation starts
    if r.f > 0.0 and not r.fixed and r.p < psat(sat, m.T0 + m.tg[len(m.tg) - 1]):
        thK = 1.0 / (1.0 / sat.Tb - sat.R / sat.Lv * np.log(r.p / sat.p0)) - m.T0
    ends = [thl]
    if con and thK < thl:
        ends = [max(thK, 0.0), thl]
    lo, side = 0.0, 0 if con else 1
    for end in ends[: 0 if r.fixed else 2]:
        cuts = [lo]           # property knots whose neighbourhood is not covered by the bounds, and the melting point if j is not zero there
        sure = []
        nodes = len(m.rT)
        for q in range(-1, nodes):
            x = max(lo, m.rT[q] - m.T0 if q >= 0 else 0.0)
            y = min(end, m.rT[q + 1] - m.T0 if q < nodes - 1 else np.inf)
            if y <= x:
                continue
            parts = [(x, thm), (thm, y)] if x < thm < y and (side == 0 or thK < thm) else [(x, y)]
            for u, v in parts:
                ok = r.qI * m.dAx[q + 1] * (1 + gain) + (r.rv * r.a + r.jC) * m.cpx < (m.kns if v <= thm else m.kn) / dl
                ok = ok and (side == 0 or v <= thK or Hmax < -s)
                if len(sure) and sure[-1] and ok and u != thm:
                    cuts[-1] = v
                else:
                    cuts.append(v)
                    sure.append(ok)
        for q in range(len(sure)):
            if cuts[q] == thm and lo < thm and (side == 0 or thK < thm):   # the trace melts at fixed exchange
                fa, fb = _res(*args, TF, side, thm, False), _res(*args, TF, side, thm, True)
                P[n] = np.array([m.hg[m.im], m.hg[m.im + 1], fa, fb, 1.0 if fb > fa else -1.0, float(MELT), float(side)])
                n += 1
            n = _scan(*args, TF, side, cuts[q], cuts[q + 1], sure[q], P, n)
        lo, side = end, 1
    if shut:
        x, side = 0.0, 0 if con and not thK < thl else 1
        f = P[n - 1, 3] if n else 0.0  # num (index)
    else:
        b0, first = r.h - s, n
        n = _scan(*args, JP_, 1, 0.0, cap, b0 - r.Hl > gain * max(Hmax - b0, 0.0), P, n)
        if first and P[first - 1, 6] == 1:  # num (index)
            P[first, 2] = P[first - 1, 3]   # num (index); the same state: T_lim at zero rate
        x, side, f = cap, 1, P[n - 1, 3]  # num (index)
    if f < 0:
        P[n] = np.array([x, x, f, np.inf, 1.0, float(HOT), float(side)])
        n += 1
    return n


@njit
def _refine(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, p):
    """Root in one certified piece, as its unknown."""
    x2, x1, f2, f1, _, k, sd = p
    kind, side = int(k), int(sd)
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W, kind, side)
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
def solve_ring(m, tab, sat, s, r, H, Hold, liq, dx, dt, Hfold, gain, W):
    """Cell means, trace and PE rate of one interval. All pieces of the path are searched. One root is taken; several only if they lie
    on one side of the condensation switch and the residual rises all the way from the saved trace to the next one. Returns
    Tf, Hf, J_P, side, branch, number of roots."""
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W)
    P = np.empty((200, 7))  # num (pieces, record)
    cap, thl = r.rv * r.a, r.Tlim - m.T0
    if r.fixed and (r.f <= 0.0 or r.blocked or _res(*args, JP_, 1, 0.0, True) >= 0):   # measured exchange: only the PE rate is asked for
        return m.T0, 0.0, 0.0, 1, 0, 1
    n = _path(*args, gain, cap, P)
    pick, roots, sides, end = -1, 0, 0, 1.0
    for i in range(n):
        fa, fb = P[i, 2], P[i, 3]  # num (index)
        if fa * fb < 0 or fb == 0 or (fa == 0 and end != 0):
            pick, roots, sides = i, roots + 1, sides | (1 << int(P[i, 6]))  # num (index)
        end = fb
    if roots == 0:
        raise ValueError("E1: no surface state: evaporation and predicted condensate exclude each other" if r.jC > 0 else "E1: surface below T0")   # [R4]
    if sides == 3:  # num (both bits)
        raise ValueError("E1: solutions on both sides of the condensation switch")
    if roots > 1:   # [R2]
        th0, i = _temp(m, Hfold, _guess(m, Hfold))[0], 0
        while i < n - 1 and (P[i, 5] == TF and P[i, 1] < th0 or P[i, 5] == MELT and P[i, 1] < Hfold or P[i, 5] == TF and th0 >= thl):  # num (index)
            i += 1
        if P[i, 5] == TF:  # num (index)
            f0 = _res(*args, TF, int(P[i, 6]), min(max(th0, P[i, 0]), P[i, 1]), False)  # num (index)
        else:
            f0 = P[i, 2]  # num (index)
        side0, up = P[i, 6], f0 <= 0  # num (index)
        while True:
            if i < 0 or i >= n or P[i, 4] <= 0 or P[i, 6] != side0:  # num (index)
                raise ValueError("E1: several surface states and no unique continuation from the saved one")
            if P[i, 3] >= 0 if up else P[i, 2] <= 0:  # num (index)
                break
            i += 1 if up else -1
        pick = i
    kind, side = int(P[pick, 5]), int(P[pick, 6])  # num (index)
    J = x = _refine(*args, P[pick]) if kind == TF or kind == JP_ else P[pick, 0]
    H[:] = Hold    # the end state does not depend on the search
    if kind == TF:
        J = 0.0
        _res(*args, TF, side, x, True)
        Ts = m.T0 + x
    elif kind == MELT:
        J, Ts = 0.0, m.T0 + m.tg[m.im]
        _res(*args, TF, side, m.tg[m.im], True)
    else:
        Ts = r.Tlim
        _res(*args, JP_, side, J, True)
    j, F0 = surface(m, tab, sat, s, r, Ts, J, side)[:2]
    Hf = face(m, H[0], j, F0, 0.5 * dx[0])
    Tf = m.T0 + _temp(m, Hf, _guess(m, Hf))[0]
    if not (abs(Hf - r.Hl) <= m.lim * r.Hl if kind == JP_ else Hf >= r.Hl * (1 - m.lim) if kind == HOT else abs(Tf - Ts) <= m.lim * Ts):
        raise ValueError("E1: the surface equation has no solution where its residual changes sign")
    shut = r.f <= 0.0 or r.blocked
    branch = 0 if kind < JP_ else 1 if kind == JP_ else (4 if r.f <= 0.0 else 3) if shut else 2  # num (index)
    return Tf, Hf, J, side, branch, roots


@njit
def face_residual(m, H1, Hf, j, F0, size, dl):
    """|Rf| over conductive, advective and individual surface terms, after 64 eps of the conductivity integrals."""
    a, b = _temp(m, H1, _guess(m, H1))[0], _temp(m, Hf, _guess(m, Hf))[0]
    q = _kint(m, a, b) / dl
    R = abs(q - j * Hf - F0) - 64 * EPS * (_kint(m, 0.0, a) + _kint(m, 0.0, b)) / dl  # num (roundoff term as for the cells)
    return R / (abs(q) + abs(j * Hf) + size) if R > 0 else 0.0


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

    def __getattr__(self, k):
        if k in PACKET:
            return self.v[PACKET.index(k)]
        raise AttributeError(k)


CHANNELS = ("K_kg", "K_Js", "P_kg", "P_Js", "C_kg", "C_Js", "W_J", "L_J")   # settled; Js: above solid at T0
CUM = ("gross_kg_m2", "deposit_kg_m2", "Q_bot_J", "store_J", "residual_J", "abs_J", "lag_J", "lag_net_J", "overdraw_m2s", "unsat_m2s",
       "offered_kg", "above_Tc_m2s", "excess_reclass_J", "excess_in_J", "excess_out_J", "excess_crossings", "excess_unsat_J", "blocked_m2s", "traced_n") + RECEIPT[:12]  # num (index)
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
        e2 = np.concatenate([[0.0], 0.5 * (self.r[1:] + self.r[:-1]), [1.5 * self.r[-1] - 0.5 * self.r[-2]]]) ** 2  # math
        self.beam = -np.diff(np.exp(-2 * e2 / laser.w ** 2)) / self.A  # math (pulse fraction per m2, mean over the annulus)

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
                     {"T_top": np.full(nr, self.eos.T0), "T_cell": np.full(nr, self.eos.T0), "excess_J_m2": z, "overdraw_J_kg": z, "unsat_J_kg": z, "face": 0.0, "courant": 0.0, "courant_pred": 0.0, "fv": 0.0})

    def T_of(self, H):
        return np.array([self.m.T0 + _temp(self.m, h, _guess(self.m, h))[0] for h in H])

    def pulse_mean(self, t, dt):
        """Mean incident intensity over [t, t + dt], annulus mean [R3]."""
        sg = self.laser.fwhm / (2 * math.sqrt(2 * math.log(2.0))) * math.sqrt(2.0)  # math
        x = [(q - self.laser.t_peak) / sg for q in (t, t + dt)]
        frac = 0.5 * (math.erf(x[1]) - math.erf(x[0])) if x[0] * x[1] < 0 else 0.5 * abs(math.erfc(abs(x[0])) - math.erfc(abs(x[1])))  # math
        return self.laser.E * frac / dt * self.beam

    def _check_H(self, H, what):
        if not (np.isfinite(H).all() and H.min() >= -1e-12 * self.h_sol and H.max() <= self.eos.hg[-1]):  # num (roundoff)
            raise E1Error(f"{what}: enthalpy outside the table ({H.min():g}..{H.max():g} J/kg)")

    def _work(self):
        return np.zeros((11, max(len(self.dz) + 1, 3)))  # num (index)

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
            tau, p, rate = np.ones(nr), np.full(nr, self.mat.p0), np.zeros((3, nr))
        else:
            if np.shape(fb.last) != (len(RECEIPT), nr) or not (np.isfinite(fb.last).all() and np.all(fb.last[RECEIPT.index("p_mean")] > 0)):
                raise E1Error("feedback: wrong shape, non-finite value or pressure not positive")
            q = dict(zip(RECEIPT, fb.last))
            op = q["open_m2s"]
            tau, p = np.minimum(q["trans_mean"], 1.0), q["p_mean"]
            rate = np.stack([q["W_J"], q["C_kg"], q["C_J"] - eos.s * q["C_kg"]]) / np.where(op > 0, op, np.inf)
        Tlim, blocked = eos.Tlim(p), p >= eos.p_b * (1 - 1e-12)  # num (existing roundoff guard)
        qI = tau * self.pulse_mean(t, dt)   # [R5]
        v, prov, H = np.zeros((len(PACKET), nr)), np.zeros((len(RECEIPT), nr)), st.H.copy()
        branch, evals, fv, fr, cour = np.zeros(nr, int), np.zeros((nr, 3), int), 0.0, 0.0, 0.0
        liq, Hlim, Hf, gain, dl = st.H >= self.h_sol, eos.H_l(Tlim), np.zeros(nr), self._gain(dt), 0.5 * self.dz[0]
        for i in range(nr):
            r = None
            try:
                rv, h, a = pe_state(eos.tab, eos.sat, Tlim[i])
                r = Ring(qI[i], f[i], p[i], *(rate[:, i] * f[i]), Tlim[i], rv, h, a, float(Hlim[i]), bool(blocked[i]), 0.0, 0.0, False)
                W = self._work()
                args = (self.m, eos.tab, eos.sat, eos.s, r)
                Tf, Hf[i], JP, side, branch[i], evals[i, 0] = solve_ring(*args, H[i], st.H[i], liq[i], self.dz, dt, st.Hf[i], gain, W)
                evals[i, 1:] = W[9, 0], W[9, 2]  # num (index)
                Ts = min(Tf, Tlim[i])
                j, F0, al, JK, bK, uK, size = surface(*args, Ts, JP, side)
                fv = max(fv, fv_residual(self.m, H[i], st.H[i], liq[i], self.dz, dt, j, F0, 0.0, W))
                fr = max(fr, face_residual(self.m, H[i, 0], Hf[i], j, F0, size, dl))
            except ValueError as e:
                raise E1Error.ring(f"ring {i}, t = {t:g} s: {e}", i, r, st.H[i], H[i]) from None
            cour = max(cour, abs(j) * dt / (self.mat.rho * self.dz.min()))
            u, k, c, x = JP / rv, JK * f[i], 0.0 if side else r.jC, A[i] * dt
            v[:, i] = Ts, al, Tlim[i], rv, h, a, JP
            prov[:, i] = (k * x, k * x * bK, k * x * 0.5 * uK ** 2, JP * f[i] * x, JP * f[i] * x * (h + 0.5 * u * u), JP * f[i] * x * 0.5 * u * u,
                          c * x, 0.0 if side else (r.BC + eos.s * c) * x, 0.0, r.qW * x, al * qI[i] * x, f[i] * x, p[i], tau[i])
        self._check_H(H, "predictor")
        if max(fv, fr) > LIMIT:
            raise E1Error(f"predictor residual {fv:g}, surface {fr:g}")
        return Packet(t, dt, st.n, v, st.D, st.R, prov, branch, blocked, H, Hf, fv, fr, evals, cour)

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

    def settle(self, st: State, receipt, pk: Packet):
        """Section 3, items 6 and 7: the interval again from the saved state with the receipts; returns the new state and a row."""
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
        Hlim, fv, fr, JL, Hf, dl, gain = eos.H_l(pk.Tlim), 0.0, 0.0, np.zeros(nr), np.zeros(nr), 0.5 * self.dz[0], self._gain(dt)
        size, F32 = L_J + np.abs(W_J) + eK + eP + eC, np.zeros(nr)
        for i in range(nr):
            W, r = self._work(), None
            try:
                column(self.m, H[i], st.H[i], liq[i], self.dz, dt, j[i], F0[i], 0.0, W)
                fv = max(fv, fv_residual(self.m, H[i], st.H[i], liq[i], self.dz, dt, j[i], F0[i], 0.0, W))
                Hf[i] = face(self.m, H[i, 0], j[i], F0[i], dl)
                fr = max(fr, face_residual(self.m, H[i, 0], Hf[i], j[i], F0[i], size[i], dl))
                F32[i] = W[3, 1] + W[4, 1]  # num (index)
                # lag diagnostic: complementarity with the measured non-PE exchange, recorded limit and exposed area-time
                r = Ring(0.0, q["open_m2s"][i] / (A[i] * dt), 0.0, 0.0, 0.0, 0.0, pk.Tlim[i], pk.rho_v[i], pk.h[i], pk.a[i], Hlim[i], bool(pk.blocked[i]),
                         kK[i] - kC[i], F0[i] + eP[i], True)
                JL[i] = solve_ring(self.m, eos.tab, eos.sat, eos.s, r, Hx[i], st.H[i], liq[i], self.dz, dt, st.Hf[i], gain, W)[2]
            except ValueError as e:
                raise E1Error.ring(f"settlement, ring {i}, t = {pk.t:g} s: {e}", i, r, st.H[i], H[i]) from None
        self._check_H(H, "settlement")
        if max(fv, fr) > LIMIT:
            raise E1Error(f"settlement residual {fv:g}, surface {fr:g}")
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
        lagQ = JL * q["open_m2s"] * (pk.h + 0.5 * (JL / pk.rho_v) ** 2 - eos.s)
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
               "abs_J": mag, "lag_J": np.abs(lagQ - G[3]), "lag_net_J": lagQ - G[3], "overdraw_m2s": np.where(over > 0, q["open_m2s"], 0.0), "unsat_m2s": np.where(unsat, q["open_m2s"], 0.0),
               "offered_kg": pk.J_P * A * dt, "above_Tc_m2s": np.where(T1 > self.mat.Tc, A * dt, 0.0),
               "excess_reclass_J": (was - st.excess) * A, "excess_in_J": np.maximum(moved, 0.0) * A, "excess_out_J": np.maximum(-moved, 0.0) * A,
               "excess_crossings": (H[:, 0] > Hlim) != (st.H[:, 0] > Hlim), "traced_n": pk.evals[:, 0] > 1 if pk.evals is not None else 0 * j, "excess_unsat_J": np.where(unsat, exc, 0.0) * A,
               "blocked_m2s": np.where(pk.blocked, q["open_m2s"], 0.0)}
        delta = G - prov
        for c, a, b in zip(CHANNELS, prov, delta):
            add["prov_" + c], add["settled_" + c], add["abs_settled_" + c] = a, b, np.abs(b)
        cum = {k: st.cum[k] + add[k] for k in CUM}
        pe = st.peak
        peak = {"T_top": np.maximum(pe["T_top"], Tf), "T_cell": np.maximum(pe["T_cell"], T1),
                "overdraw_J_kg": np.maximum(pe["overdraw_J_kg"], over), "unsat_J_kg": np.maximum(pe["unsat_J_kg"], np.where(unsat, g, 0.0)),
                "face": max(pe["face"], fr, pk.face), "excess_J_m2": np.maximum(pe["excess_J_m2"], exc),
                "courant": max(pe["courant"], float(cour.max())), "courant_pred": max(pe["courant_pred"], pk.courant), "fv": max(pe["fv"], fv, pk.fv)}
        new = State(st.n + 1, (st.n + 1) * dt if st.t == st.n * dt else st.t + dt, H, d, np.maximum(st.melt_max, ell), Z, molten, D, R, exc, Hf, Hlim, cum, peak)
        row = {"n": new.n, "t": new.t, "D": D, "R": R, "fv": max(fv, pk.fv), "face": max(fr, pk.face), "courant": float(cour.max()), **dict(zip(RECEIPT, rec)),
               **dict(zip(PACKET, pk.v)), "provisional": pk.prov, "settled": delta, "branch": pk.branch, "blocked": pk.blocked,
               "j": j, "d": d, "T_top": Tf, "T_top_pred": self.T_of(pk.Hf), "T_cell": T1, "g_J_kg": g, "melt": ell, "liquid": fl, "Z": Z, "excess_J_m2": exc,
               "excess_reclass_J_m2": was - st.excess, "excess_change_J_m2": moved, "F0_J_m2": F0 * dt, "F32_J_m2": F32 * dt,
               "solutions": pk.evals[:, 0] if pk.evals is not None else 0 * pk.branch, "J_P_lag": JL, "lag_J": add["lag_J"], "store_J": store, "residual_J": add["residual_J"]}
        return new, row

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
                  "settlement_tail": (tail, LIMIT), "courant": (st.peak["courant"], 1.0), "fv_residual": (st.peak["fv"], LIMIT), "face_residual": (st.peak["face"], LIMIT)}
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
