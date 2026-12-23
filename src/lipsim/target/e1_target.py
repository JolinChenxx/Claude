"""E1 target: receding enthalpy grid with an energy-consistent surface (E1 specification, sections 2 and 3; data contract in
docs/E1_INTERFACE.md). Per annulus, x = depth below the current surface, rho_t constant:

    rho_t dx_i (H_i - H_i,old) = dt (F_left - F_right),   F = -k dT/dx - j H_up,   F_0 = q_L + q_W - B_K - B_P + B_C

backward Euler in H, sharp H(T) with the melting plateau. predict() offers a packet for one interval, settle() repeats the
interval from the same saved state with the amounts the gas took. Every violation raises an error (the member fails).

Numerical readings of the specification, marked [R1]..[R6] where they are used:
  R1 k at the new temperature, but its solid/liquid table from the saved state: k jumps at Tm, and with the new phase the step
     need not have a solution.
  R2 The absorptance rises steeply between two nodes of the resistivity table just below Tm, so a heating step can have two
     surface temperatures: the first one met from the saved temperature is taken.
  R3 The predictor uses the annulus mean of the pulse, exact in time and radius (the settled value is the gas side's).
  R4 No solution because the predicted condensate switches off where Knight evaporation starts: error, as at zero PE.
  R5 The laser reaches the whole ring (transparent rim); all other exchange scales with the exposed fraction.
  R6 Monotony of the excess in the PE rate is tested on every rate evaluated in the search and the quarter points of
     [0, capacity]; at capacity (no bracket) only a second solution below it is refused.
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
Mat = namedtuple("Mat", "tg hg im T0 Tm Lm rho kTs ks kTl kl rT rr wp2 om eps0 dA tol lim")
# one ring in one interval: laser at the surface, exposed fraction, pressure, wall heat, condensate (per ring area), PE vapour
Ring = namedtuple("Ring", "qI f p qW jC BC Tlim rv h a blocked j0 F0 fixed")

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
    nz = len(H)
    T, sl, g, Fc, Fa, dL, dR, cp, d, X = W[0], W[1], W[2], W[3], W[4], W[5], W[6], W[7], W[8], W[10]  # num (index)
    step, norm0 = 1.0, np.inf
    for it in range(1, 201):  # num
        _faces(m, H, liq, dx, j, Hdeep, T, sl, g, Fc, Fa, dL, dR)
        norm = 0.0
        for i in range(nz):
            norm += abs(m.rho * dx[i] * (H[i] - Hold[i]) - dt * ((F0 if i == 0 else Fc[i] + Fa[i]) - Fc[i + 1] - Fa[i + 1]))
        if it > 8 and norm > norm0 * (1.0 - 1e-4 * step) and step > 1e-6:  # num: halve the last step until sum |R| falls
            step *= 0.5
            for i in range(nz):
                H[i] = X[i] + step * d[i]
            continue
        step, norm0 = 1.0, norm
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
        worst = 0.0
        for i in range(nz - 1, -1, -1):
            if i < nz - 1:
                d[i] -= cp[i] * d[i + 1]
            X[i] = H[i]
            H[i] += d[i]
            worst = max(worst, abs(d[i]) / (abs(H[i]) + 1e-200))  # num (guard)
        if worst < m.tol:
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
def surface(m, tab, sat, s, r, Ts, JP, sup):
    """Net mass flux and surface energy flux per ring area at trial Ts and PE rate; sup: condensate off (positive PE rate).
    Returns j, F0, A, J_K, b_K, u_K, condensate on."""
    u = JP / r.rv
    BP = r.f * JP * (r.h + 0.5 * u * u - s)
    if r.fixed:   # measured non-PE exchange
        return r.j0 + r.f * JP, r.F0 - BP, 0.0, 0.0, 0.0, 0.0, False
    A = absorptance(m, Ts)
    JK = bK = uK = 0.0
    if r.f > 0.0 and r.p < psat(sat, Ts) * (1.0 - 1e-12):  # num (roundoff of p* = p at Tlim)
        _, _, _, uK, JK, bK, _ = knight_state(tab, sat, Ts, r.p)
    con = not sup and JP == 0.0 and JK == 0.0 and r.jC > 0.0
    j = r.f * (JK + JP) - (r.jC if con else 0.0)
    return j, A * r.qI + r.qW - r.f * JK * (bK - s) - BP + (r.BC if con else 0.0), A, JK, bK, uK, con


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


@njit
def _phi(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, Ts, JP, sup):
    j, F0 = surface(m, tab, sat, s, r, Ts, JP, sup)[:2]
    W[9, 0] += column(m, H, Hold, liq, dx, dt, j, F0, W[9, 1], W)  # num (index)
    return min(m.T0 + _temp(m, H[0], _guess(m, H[0]))[0], r.Tlim) - Ts


@njit
def solve_Ts(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, JP, sup):
    """Surface temperature with Ts = min(T_top(Ts), Tlim); H is left at the solution. [R2]: walk from the saved surface
    temperature over the nodes of the resistivity table to the first change of sign, then solve in that segment."""
    if r.fixed:
        _phi(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, r.Tlim, JP, sup)
        return min(m.T0 + _temp(m, H[0], _guess(m, H[0]))[0], r.Tlim)
    x1 = min(m.T0 + _temp(m, Hold[0], _guess(m, Hold[0]))[0], r.Tlim)
    f1 = _phi(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, x1, JP, sup)
    if abs(f1) <= m.tol * x1:
        return x1
    up = f1 > 0
    nodes = m.rT if up else m.rT[::-1]
    x2, f2, end = x1, f1, r.Tlim if up else m.T0
    for q in range(len(nodes) + 1):
        b = nodes[q] if q < len(nodes) else end
        if q < len(nodes) and not ((x1 < b < end) if up else (end < b < x1)):
            continue
        x2, f2 = x1, f1
        x1 = b
        f1 = _phi(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, x1, JP, sup)
        if (f1 <= 0) if up else (f1 >= 0):
            break
    else:
        raise ValueError("E1: surface below T0")
    if f1 == 0:
        return x1
    x3, f3 = x2, f2
    while True:
        best, fb = (x1, f1) if abs(f1) < abs(f2) else (x2, f2)
        w = 2 * EPS * best / abs(x2 - x1)
        if abs(fb) <= 0.1 * m.tol * best or w > 0.5:  # num
            break
        t = min(max(_next(x1, f1, x2, f2, x3, f3), w), 1 - w)
        x = x1 + t * (x2 - x1)
        f = _phi(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, x, JP, sup)
        if (f > 0) == (f1 > 0):
            x3, f3 = x1, f1
        else:
            x3, f3, x2, f2 = x2, f2, x1, f1
        x1, f1 = x, f
    if abs(fb) > m.lim * best:
        raise ValueError("E1: no surface temperature: evaporation and predicted condensate exclude each other")   # [R4]
    if best != x1:
        _phi(m, tab, sat, s, r, H, Hold, liq, dx, dt, W, best, JP, sup)
    return best


@njit
def solve_ring(m, tab, sat, s, r, H, Hold, liq, dx, dt, Hlim, W):
    """Phase-explosion complementarity: J_P = 0 with T_top <= Tlim, or T_top = Tlim, or J_P = rho_v a with an excess.
    g(J_P) = H_top - H_l(Tlim). Returns Ts, J_P, branch, evaluations of g."""
    Js, gs = np.empty(80), np.empty(80)  # num (length of the record)
    args = (m, tab, sat, s, r, H, Hold, liq, dx, dt, W)
    Ts = solve_Ts(*args, 0.0, False)
    g0 = H[0] - Hlim
    if r.f <= 0.0 or r.blocked:
        return Ts, 0.0, 0 if g0 <= 0 else (4 if r.f <= 0.0 else 3), 1
    if not r.fixed and r.jC > 0.0:   # one-sided branch of a positive rate: the condensate is off
        H1 = H.copy()
        solve_Ts(*args, 0.0, True)
        gp = H[0] - Hlim
        if (g0 <= 0) != (gp <= 0):
            raise ValueError("E1: phase explosion missing or ambiguous at the condensation switch")
        H[:] = H1
        if g0 > 0:
            g0 = gp
    if g0 <= 0:
        return Ts, 0.0, 0, 1
    cap = r.rv * r.a
    Js[0], gs[0], n = 0.0, g0, 1
    for q in (0.25, 0.5, 0.75, 1.0):  # num [R6]
        Js[n] = q * cap
        Ts = solve_Ts(*args, Js[n], True)
        gs[n] = H[0] - Hlim
        n += 1
    x1, f1, br = cap, gs[4], 2
    if f1 < 0:
        br = 1
        i = 3
        while gs[i] < 0:
            i -= 1
        x1, f1, x2, f2 = Js[i], gs[i], Js[i + 1], gs[i + 1]
        x3, f3 = x2, f2
        while True:
            best, fb = (x1, f1) if abs(f1) < abs(f2) else (x2, f2)
            w = 2 * EPS * best / abs(x2 - x1)
            if abs(fb) <= m.tol * Hlim or w > 0.5 or n == len(Js):
                break
            t = min(max(_next(x1, f1, x2, f2, x3, f3), w), 1 - w)
            x = x1 + t * (x2 - x1)
            Ts = solve_Ts(*args, x, True)
            f = H[0] - Hlim
            Js[n], gs[n] = x, f
            n += 1
            if (f > 0) == (f1 > 0):
                x3, f3 = x1, f1
            else:
                x3, f3, x2, f2 = x2, f2, x1, f1
            x1, f1 = x, f
        if abs(fb) > m.lim * Hlim:
            raise ValueError("E1: no phase-explosion rate at the limit temperature")
        if best != x1:
            x1 = best
            Ts = solve_Ts(*args, x1, True)
    o = np.argsort(Js[:n])
    for i in range(1, n):
        if gs[o[i]] <= 0 if br == 2 and o[i] != 4 else br == 1 and gs[o[i]] > gs[o[i - 1]] + m.lim * Hlim:
            raise ValueError("E1: excess enthalpy not monotone in the phase-explosion rate")
    return Ts, x1, br, n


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
    excess: np.ndarray       # standing retained energy above H_l(Tlim), J/m2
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
    fv: float                # largest local residual
    evals: np.ndarray        # [ring, 2]: evaluations of g, Newton iterations
    courant: float           # largest |j| dt/(rho_t dx_min)

    def __getattr__(self, k):
        if k in PACKET:
            return self.v[PACKET.index(k)]
        raise AttributeError(k)


CHANNELS = ("K_kg", "K_Js", "P_kg", "P_Js", "C_kg", "C_Js", "W_J", "L_J")   # settled; Js: above solid at T0
CUM = ("gross_kg_m2", "deposit_kg_m2", "Q_bot_J", "store_J", "residual_J", "abs_J", "lag_J", "lag_net_J", "overdraw_J", "overdraw_n",
       "offered_kg", "above_Tc_m2s", "excess_out_J", "excess_unsat_J", "blocked_m2s") + RECEIPT[:12]  # num (index)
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
                     mat.Tr, mat.rr, mat.wp2, mat.omega, tm.EPS0, mat.A_RT - mat.A_D_RT, TOL, LIMIT)
        self.h_sol = float(hg[self.m.im])   # solid at Tm
        e2 = np.concatenate([[0.0], 0.5 * (self.r[1:] + self.r[:-1]), [1.5 * self.r[-1] - 0.5 * self.r[-2]]]) ** 2  # math
        self.beam = -np.diff(np.exp(-2 * e2 / laser.w ** 2)) / self.A  # math (pulse fraction per m2, mean over the annulus)

    def initial(self) -> State:
        nr = len(self.r)
        z = np.zeros(nr)
        return State(0, 0.0, np.zeros((nr, len(self.dz))), z, z, z, np.zeros(nr, bool), 0.0, 0.0, z, {k: z for k in CUM},
                     {"T_top": np.full(nr, self.eos.T0), "excess_J_m2": z, "courant": 0.0, "courant_pred": 0.0, "fv": 0.0})

    def T_top(self, H):
        return np.array([self.m.T0 + _temp(self.m, h, _guess(self.m, h))[0] for h in H[:, 0]])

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
        return np.zeros((11, len(self.dz) + 1))  # num (index)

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
        branch, evals, fv, cour = np.zeros(nr, int), np.zeros((nr, 2), int), 0.0, 0.0
        liq = st.H >= self.h_sol
        for i in range(nr):
            r = None
            try:
                rv, h, a = pe_state(eos.tab, eos.sat, Tlim[i])
                r = Ring(qI[i], f[i], p[i], *(rate[:, i] * f[i]), Tlim[i], rv, h, a, bool(blocked[i]), 0.0, 0.0, False)
                W = self._work()
                args = (self.m, eos.tab, eos.sat, eos.s, r)
                Ts, JP, branch[i], evals[i, 0] = solve_ring(*args, H[i], st.H[i], liq[i], self.dz, dt, float(eos.H_l(Tlim[i])), W)
                evals[i, 1] = W[9, 0]  # num (index)
                j, F0, al, JK, bK, uK, con = surface(*args, Ts, JP, JP > 0)
                fv = max(fv, fv_residual(self.m, H[i], st.H[i], liq[i], self.dz, dt, j, F0, 0.0, W))
            except ValueError as e:
                raise E1Error.ring(f"ring {i}, t = {t:g} s: {e}", i, r, st.H[i], H[i]) from None
            cour = max(cour, abs(j) * dt / (self.mat.rho * self.dz.min()))
            u, k, c, x = JP / rv, JK * f[i], r.jC if con else 0.0, A[i] * dt
            v[:, i] = Ts, al, Tlim[i], rv, h, a, JP
            prov[:, i] = (k * x, k * x * bK, k * x * 0.5 * uK ** 2, JP * f[i] * x, JP * f[i] * x * (h + 0.5 * u * u), JP * f[i] * x * 0.5 * u * u,
                          c * x, (r.BC + eos.s * c) * x if con else 0.0, 0.0, r.qW * x, al * qI[i] * x, f[i] * x, p[i], tau[i])
        self._check_H(H, "predictor")
        if fv > LIMIT:
            raise E1Error(f"predictor residual {fv:g}")
        return Packet(t, dt, st.n, v, st.D, st.R, prov, branch, blocked, H, fv, evals, cour)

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
        Hlim, fv, JL = eos.H_l(pk.Tlim), 0.0, np.zeros(nr)
        for i in range(nr):
            W, r = self._work(), None
            try:
                column(self.m, H[i], st.H[i], liq[i], self.dz, dt, j[i], F0[i], 0.0, W)
                fv = max(fv, fv_residual(self.m, H[i], st.H[i], liq[i], self.dz, dt, j[i], F0[i], 0.0, W))
                # lag diagnostic: complementarity with the measured non-PE exchange, recorded limit and exposed area-time
                r = Ring(0.0, q["open_m2s"][i] / (A[i] * dt), 0.0, 0.0, 0.0, 0.0, pk.Tlim[i], pk.rho_v[i], pk.h[i], pk.a[i], bool(pk.blocked[i]),
                         kK[i] - kC[i], F0[i] + eP[i], True)
                JL[i] = solve_ring(self.m, eos.tab, eos.sat, eos.s, r, Hx[i], st.H[i], liq[i], self.dz, dt, Hlim[i], W)[1]
            except ValueError as e:
                raise E1Error.ring(f"settlement, ring {i}, t = {pk.t:g} s: {e}", i, r, st.H[i], H[i]) from None
        self._check_H(H, "settlement")
        if fv > LIMIT:
            raise E1Error(f"settlement residual {fv:g}")
        # heat and mass ledgers
        store = rho * (H * self.dz).sum(1) * A
        dstore = rho * ((H - st.H) * self.dz).sum(1) * A
        Qbot = np.where(j < 0, -j * H[:, -1], 0.0) * dt * A
        flux = G[7] + G[6] - G[1] - G[3] + G[5]  # num (index)
        mag = np.abs(G[[1, 3, 5, 6, 7]]).sum(0)  # num (index)
        d = st.d + j * dt / rho
        Ttop, exc = self.T_top(H), np.maximum(H[:, 0] - Hlim, 0.0) * rho * self.dz[0]
        over = np.where((rec[3] > 0) & (H[:, 0] < Hlim * (1 - LIMIT)), Hlim - H[:, 0], 0.0) * rho * self.dz[0]
        unsat = (exc > LIMIT * Hlim * rho * self.dz[0]) & ~pk.blocked & (q["open_m2s"] > 0) & (pk.J_P < pk.rho_v * pk.a * (1 - LIMIT))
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
               "abs_J": mag, "lag_J": np.abs(lagQ - G[3]), "lag_net_J": lagQ - G[3], "overdraw_J": over * A, "overdraw_n": over > 0,
               "offered_kg": pk.J_P * A * dt, "above_Tc_m2s": np.where(Ttop > self.mat.Tc, A * dt, 0.0),
               "excess_out_J": np.maximum(st.excess - exc, 0.0) * A, "excess_unsat_J": np.where(unsat, exc, 0.0) * A,
               "blocked_m2s": np.where(pk.blocked, q["open_m2s"], 0.0)}
        delta = G - prov
        for c, a, b in zip(CHANNELS, prov, delta):
            add["prov_" + c], add["settled_" + c], add["abs_settled_" + c] = a, b, np.abs(b)
        cum = {k: st.cum[k] + add[k] for k in CUM}
        pe = st.peak
        peak = {"T_top": np.maximum(pe["T_top"], Ttop), "excess_J_m2": np.maximum(pe["excess_J_m2"], exc),
                "courant": max(pe["courant"], float(cour.max())), "courant_pred": max(pe["courant_pred"], pk.courant), "fv": max(pe["fv"], fv, pk.fv)}
        new = State(st.n + 1, (st.n + 1) * dt if st.t == st.n * dt else st.t + dt, H, d, np.maximum(st.melt_max, ell), Z, molten, D, R, exc, cum, peak)
        row = {"n": new.n, "t": new.t, "D": D, "R": R, "fv": max(fv, pk.fv), "courant": float(cour.max()), **dict(zip(RECEIPT, rec)),
               **dict(zip(PACKET, pk.v)), "provisional": pk.prov, "settled": delta, "branch": pk.branch, "blocked": pk.blocked,
               "j": j, "d": d, "T_top": Ttop, "T_top_pred": self.T_top(pk.H), "melt": ell, "liquid": fl, "Z": Z, "excess_J_m2": exc,
               "overdraw_J_m2": over, "J_P_lag": JL, "lag_J": add["lag_J"], "store_J": store, "residual_J": add["residual_J"]}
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
                  "settlement_tail": (tail, LIMIT), "courant": (st.peak["courant"], 1.0), "fv_residual": (st.peak["fv"], LIMIT)}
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
