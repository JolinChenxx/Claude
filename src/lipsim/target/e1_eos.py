"""Vapour side of the E1 surface balance (E1 specification, sections 1 and 2): the table interpolation, sound speed and
Knight relations of pluto/lip/lip_tables.c and lip_physics.c, the empirical p*(T), the table state of the phase-explosion
vapour, the shift s between the two energy zeros and the condensate packet. SI, native gas energies. A state outside the
table raises an error; nothing is clamped."""
from __future__ import annotations

import hashlib
import math
from collections import namedtuple
from pathlib import Path

import numpy as np
from numba import njit

from lipsim.tables.build import read_bin
from lipsim.target import model as tm

Tab = namedtuple("Tab", "lr lt Y le lp")        # axes and log10 e, log10 p on (rho, T, Y)
Sat = namedtuple("Sat", "R p0 Tb Lv")           # p*(T) = p0 exp[(Lv/R)(1/Tb - 1/T)]
G53 = 5.0 / 3.0  # math (monatomic)


@njit(cache=True)
def _loc(ax, x):
    n = len(ax)
    eps = 1e-12 * (1.0 + abs(x))  # num (roundoff of log10 at the ends)
    if not (ax[0] - eps <= x <= ax[n - 1] + eps):
        raise ValueError("E1: state outside the gas table")
    if x <= ax[0]:
        return 0, 0.0
    if x >= ax[n - 1]:
        return n - 2, 1.0
    lo, hi = 0, n - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if ax[m] <= x:
            lo = m
        else:
            hi = m
    return lo, (x - ax[lo]) / (ax[lo + 1] - ax[lo])


@njit(cache=True)
def _interp(tab, v, rho, T, Y):
    """lip_interp with log = 1 (10^ of the trilinear interpolant), arguments checked."""
    if not (rho > 0.0 and T > 0.0):
        raise ValueError("E1: density or temperature not positive")
    i, a = _loc(tab.lr, math.log10(rho))
    j, b = _loc(tab.lt, math.log10(T))
    k, c = _loc(tab.Y, Y)
    r = 0.0
    for di in range(2):
        for dj in range(2):
            for dk in range(2):
                r += (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c) * v[i + di, j + dj, k + dk]
    return 10.0 ** r


@njit(cache=True)
def eos_e(tab, rho, T, Y):
    return _interp(tab, tab.le, rho, T, Y)


@njit(cache=True)
def eos_p(tab, rho, T, Y):
    return _interp(tab, tab.lp, rho, T, Y)


@njit(cache=True)
def eos_derivs(tab, rho, T, Y):
    """dp/drho|T, dp/dT|rho, de/dT|rho as lip_eos_cs2 forms them."""
    h = 1.0e-3  # num (same step as lip_eos_cs2)
    return ((eos_p(tab, rho * (1 + h), T, Y) - eos_p(tab, rho * (1 - h), T, Y)) / (2 * h * rho),
            (eos_p(tab, rho, T * (1 + h), Y) - eos_p(tab, rho, T * (1 - h), Y)) / (2 * h * T),
            (eos_e(tab, rho, T * (1 + h), Y) - eos_e(tab, rho, T * (1 - h), Y)) / (2 * h * T))


@njit(cache=True)
def eos_cs2(tab, rho, T, Y):
    """lip_eos_cs2 with its bound 1 <= rho c^2/p <= 5/3."""
    pr, pT, eT = eos_derivs(tab, rho, T, Y)
    c2 = pr + T * pT * pT / (rho * rho * eT) if eT > 0.0 else pr
    p = eos_p(tab, rho, T, Y)
    return min(max(c2 * rho / p, 1.0), G53) * p / rho


@njit(cache=True)
def psat(sat, T):
    return sat.p0 * math.exp(sat.Lv / sat.R * (1.0 / sat.Tb - 1.0 / T))


@njit(cache=True)
def rho_root(tab, T, p):
    """The density with p(rho, T, 1) = p. At fixed T, log p of the interpolant is piecewise linear in log rho, so the bracketing
    segment gives the root exactly. One root only, on a branch of positive isothermal compressibility."""
    j, b = _loc(tab.lt, math.log10(T))
    k, c = _loc(tab.Y, 1.0)
    lp, found, root = math.log10(p), 0, 0.0
    y0 = 0.0
    for i in range(len(tab.lr)):
        y1 = ((1 - b) * ((1 - c) * tab.lp[i, j, k] + c * tab.lp[i, j, k + 1])
              + b * ((1 - c) * tab.lp[i, j + 1, k] + c * tab.lp[i, j + 1, k + 1]))
        if i and (y0 <= lp < y1 or y1 < lp <= y0):
            found += 1
            if y1 <= y0:
                raise ValueError("E1: pressure root with negative compressibility")
            root = tab.lr[i - 1] + (lp - y0) / (y1 - y0) * (tab.lr[i] - tab.lr[i - 1])
        y0 = y1
    if found != 1:
        raise ValueError("E1: pressure root missing or not unique")
    return 10.0 ** root


@njit(cache=True)
def pe_state(tab, sat, T):
    """Phase-explosion vapour at T: rho_v, h = e + p*/rho_v, a."""
    p = psat(sat, T)
    rho = rho_root(tab, T, p)
    pr, _, eT = eos_derivs(tab, rho, T, 1.0)
    if not (pr > 0.0 and eT > 0.0):
        raise ValueError("E1: unstable phase-explosion vapour state")
    return rho, eos_e(tab, rho, T, 1.0) + p / rho, math.sqrt(eos_cs2(tab, rho, T, 1.0))


@njit(cache=True)
def knight_ratios(M):
    """knight_M of lip_physics.c: T_v/T_s and rho_v/rho_sat at exit Mach M."""
    sp = math.sqrt(math.pi)
    m = M * math.sqrt(0.5 * G53)
    b = (G53 - 1.0) / (G53 + 1.0) * 0.5 * m
    st = math.sqrt(1.0 + math.pi * b * b) - sp * b
    E = math.exp(m * m) * math.erfc(m)
    tr = st * st
    return tr, math.sqrt(1.0 / tr) * ((m * m + 0.5) * E - m / sp) + 0.5 / tr * (1.0 - sp * m * E)


@njit(cache=True)
def knight_mach(x):
    """lip_knight_bp: M(x), T_v/T_s, rho_v/rho_sat for x = p_gas/p*(Ts)."""
    tr, rr = knight_ratios(1.0)
    if x <= rr * tr:
        return 1.0, tr, rr
    if x >= 1.0:
        return 0.0, 1.0, 1.0
    lo, hi = 0.0, 1.0
    for _ in range(60):  # num (as in C)
        M = 0.5 * (lo + hi)
        tr, rr = knight_ratios(M)
        if rr * tr > x:
            lo = M
        else:
            hi = M
    M = 0.5 * (lo + hi)
    tr, rr = knight_ratios(M)
    return M, tr, rr


@njit(cache=True)
def knight_state(tab, sat, Ts, p):
    """M, rho_K, T_K, u_K, J_K, b_K (native, with u^2/2), p_table/p_kinetic. No table call without flux."""
    ps = psat(sat, Ts)
    M, tr, rr = knight_mach(p / ps)
    T, rho = tr * Ts, rr * ps / (sat.R * Ts)
    u = M * math.sqrt(5.0 * sat.R * T / 3.0)  # math (monatomic)
    J = rho * u
    if not J > 0.0:
        return M, rho, T, u, 0.0, 0.0, 1.0
    pt = eos_p(tab, rho, T, 1.0)
    return M, rho, T, u, J, eos_e(tab, rho, T, 1.0) + pt / rho + 0.5 * u * u, pt / (rho * sat.R * T)


class E1Eos:
    """Tables and constants of one run. `path` is the solver's eos.bin; all values come from `mat` (registry)."""

    def __init__(self, path, mat: tm.Material, T0: float):
        ax, f = read_bin(Path(path))
        if list(ax) != ["log10_rho", "log10_T", "Y_cu"] or not (np.all(f["e"] > 0) and np.all(f["p"] > 0)):
            raise ValueError("E1: not an EOS table with positive e and p")
        self.sha256 = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        self.tab = Tab(ax["log10_rho"], ax["log10_T"], ax["Y_cu"], np.log10(f["e"]), np.log10(f["p"]))
        self.mat, self.T0 = mat, T0
        self.sat = Sat(tm.K_B / mat.m_atom, mat.p0, mat.Tb, mat.Lv)
        self.Tg, self.hg = mat.h_table(T0, Tmax=1.0e5)  # num (specification: 24,000 points to 100,000 K)
        self.H_Tb = float(np.interp(mat.Tb, self.Tg, self.hg))
        self.s = 2.5 * self.sat.R * mat.Tb - mat.Lv - self.H_Tb  # math (neutral monatomic vapour at Tb, R1 convention)
        self.p_b = float(psat(self.sat, mat.T_lim_max))

    def e(self, rho, T, Y=1.0):
        return eos_e(self.tab, float(rho), float(T), float(Y))

    def p(self, rho, T, Y=1.0):
        return eos_p(self.tab, float(rho), float(T), float(Y))

    def cs2(self, rho, T, Y=1.0):
        return eos_cs2(self.tab, float(rho), float(T), float(Y))

    def psat(self, T):
        return psat(self.sat, float(T))

    def root(self, T, p=None):
        return rho_root(self.tab, float(T), self.psat(T) if p is None else float(p))

    def Tlim(self, p):
        """clip(Tsat(min(p, p_b)), f_Tcap Tc, 0.999 Tc)."""
        return np.asarray(self.mat.T_lim(p), float)

    def H_l(self, T):
        """Condensed enthalpy above solid at T0 (T not at Tm)."""
        return np.interp(T, self.Tg, self.hg)

    def pe_state(self, T):
        return pe_state(self.tab, self.sat, float(T))

    def knight(self, Ts, p):
        return dict(zip(("M", "rho", "T", "u", "J", "b", "p_ratio"), knight_state(self.tab, self.sat, float(Ts), float(p))))

    def condensate(self, rho, T, Y, v2=0.0):
        """Native b_C of Cu leaving a gas cell with speed^2 v2; the partial density is held at the table minimum (second value)."""
        rmin = 10.0 ** self.tab.lr[0]
        rc = max(rho * Y, rmin)
        return self.e(rc, T) + 0.5 * self.p(rc, T) / rc + 0.5 * v2, rho * Y < rmin
