"""Knight evaporation and absorbed light of an E1 run, formed again from the segment records (docs/E1_WIRE.md), and the gas half of
check 2 of results/SYNC_1223/astra_1223L_lag.md: where the Knight flux differs from what a predictor with ring pressures or with old
pressures expects. Own evaluation of the kinetic law and of the table; nothing is taken from the solver or the target."""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
from scipy.special import erfc

from lipsim import params as P
from lipsim.tables.build import read_bin


class Vapour:
    """Pure Cu (last Y node) of eos.bin, bilinear in the logarithms, and the kinetic evaporation law."""
    def __init__(self, eos_bin, s, sat=None):
        """s: energy shift, J/kg; sat: (p0, Lv, Tb, R) of the pressure curve, default from the registry."""
        ax, f = read_bin(Path(eos_bin))
        self.x, self.y, self.s = ax["log10_rho"], ax["log10_T"], s
        self.f = {k: np.log10(f[k][:, :, -1]) for k in ("e", "p")}
        self.p0, self.Lv, self.Tb, self.R = sat or (P.get("p_ambient"), P.get("cu_L_vap"), P.get("cu_T_boil"), P.get("k_B") / (P.get("A_Cu") * P.get("amu")))
        self.M = np.linspace(0, 1, 4001)  # num (nodes of the inverse)
        self.pr = np.multiply(*self.jump(self.M))

    def psat(self, T):
        return self.p0 * np.exp(self.Lv / self.R * (1 / self.Tb - 1 / T))

    def table(self, k, rho, T):
        a, b = np.log10(rho), np.log10(T)
        i = np.clip(np.searchsorted(self.x, a, "right") - 1, 0, len(self.x) - 2)
        j = np.clip(np.searchsorted(self.y, b, "right") - 1, 0, len(self.y) - 2)
        u, v, f = (a - self.x[i]) / (self.x[i + 1] - self.x[i]), (b - self.y[j]) / (self.y[j + 1] - self.y[j]), self.f[k]
        return 10 ** ((1 - u) * ((1 - v) * f[i, j] + v * f[i, j + 1]) + u * ((1 - v) * f[i + 1, j] + v * f[i + 1, j + 1]))

    @staticmethod
    def jump(M):
        """Temperature and density ratio over the Knudsen layer (Knight 1979), gamma = 5/3."""
        g = 5 / 3  # math (monatomic)
        m = M * np.sqrt(g / 2)
        b = (g - 1) / (g + 1) * m / 2
        t = np.sqrt(1 + np.pi * b * b) - np.sqrt(np.pi) * b
        E = np.exp(m * m) * erfc(m)
        return t * t, ((m * m + 0.5) * E - m / np.sqrt(np.pi)) / t + 0.5 / t ** 2 * (1 - np.sqrt(np.pi) * m * E)

    def knight(self, Ts, p):
        """J in kg/m^2/s, total enthalpy h + u^2/2 and u^2/2 in J/kg, for arrays of the same shape."""
        Ts, p = np.broadcast_arrays(np.asarray(Ts, float), np.asarray(p, float))
        J, b, kin = np.zeros((3, *Ts.shape))
        ps = self.psat(Ts)
        on = p < ps
        x, T = (p / ps)[on], Ts[on]
        M = np.interp(-x, -self.pr, self.M)
        for _ in range(4):   # num (secant steps on a 1e-7 start)
            d = 1e-6         # num
            f = np.multiply(*self.jump(M)) - x
            M = np.clip(M - f * 2 * d / (np.multiply(*self.jump(M + d)) - np.multiply(*self.jump(M - d))), 0, 1)
        M = np.where(x <= self.pr[-1], 1.0, M)
        tr, rr = self.jump(M)
        Tv, rho = tr * T, rr * ps[on] / (self.R * T)
        u = M * np.sqrt(5 / 3 * self.R * Tv)  # math (monatomic)
        J[on], kin[on] = rho * u, 0.5 * u * u
        b[on] = self.table("e", rho, Tv) + self.table("p", rho, Tv) / rho + 0.5 * u * u
        return J, np.where(J > 0, b, 0.0), kin


def at_rings(r, x, v):
    """The gas's column means v at the ring centres: linear, even at the axis, extrapolated beyond the last centre."""
    y = np.interp(r, x, v)
    far = r > x[-1]
    y[far] = v[-1] + (r[far] - x[-1]) * (v[-1] - v[-2]) / (x[-1] - x[-2])
    return y


def pulse(ini):
    """Incident intensity of the gas run, W/m^2, from its pluto.ini: Gaussian in time and radius."""
    v = {k: float(re.search(rf"(?m)^{k}\s+(\S+)", ini)[1]) for k in ("E_PULSE", "FWHM", "T_PEAK", "D_BEAM")}
    w, s = v["D_BEAM"] / 2, v["FWHM"] / (2 * math.sqrt(2 * math.log(2)))  # math
    return lambda r, t: (v["E_PULSE"] / (s * math.sqrt(2 * math.pi)) * np.exp(-0.5 * ((t - v["T_PEAK"]) / s) ** 2) * 2 / (math.pi * w * w)
                         * np.exp(-2 * r * r / (w * w)))


def rebuild(w, vap, light):
    """K_kg, K_J, K_kin_J and L_J per interval and ring from the served packets and the segment records of w (score_e1.wire)."""
    col, ring, A = w["ov"]
    out = {k: np.zeros((w["N"], w["nr"])) for k in ("K_kg", "K_J", "K_kin_J", "L_J")}
    add = lambda v: np.bincount(ring, v.sum(0), w["nr"])  # noqa: E731
    for n in range(w["N"]):
        g = w["seg"](n)
        dt = g["duration"]
        dA = dt[:, None] * A
        J, b, kin = vap.knight(np.broadcast_to(w["pk"]["Ts"][n][ring], dA.shape), g["p"][:, col])
        dm = J * dA * (g["open"][:, col] != 0)
        t = w["m"]["t_from"][n] + np.cumsum(dt) - dt
        for k, x in (("K_kg", dm), ("K_J", dm * b), ("K_kin_J", dm * kin), ("L_J", dA * w["pk"]["A"][n][ring] * g["trans"][:, col] * light(w["x"][col], t[:, None]))):
            out[k][n] = add(x)
    return out


def lag_split(w, vap):
    """Knight mass (kg) and shifted energy (J) per ring at the served Ts, in three readings on the columns that stay open in the previous and the
    present interval: `centre` pressure of the ring in each segment, each overlap's own pressure in the same segment (`same`), and the
    previous interval's pressures (`old`). same - centre: space alone. old - same: delay alone. `mask`: old - same on all other columns."""
    col, ring, A = w["ov"]
    nr, N = w["nr"], w["N"]
    keys = [f"{k}_{u}" for k in ("centre", "same", "old", "mask") for u in ("kg", "J")]
    out = {k: np.zeros((N, nr)) for k in keys}

    def book(n, name, J, b, area_time, where=None, sign=1):
        for u, x in (("kg", J * area_time), ("J", J * (b - vap.s) * area_time)):
            out[f"{name}_{u}"][n] += sign * (np.bincount(where, x.sum(0), nr) if where is not None else x.sum(0))
    before = None
    for n in range(N):
        g, Ts = w["seg"](n), w["pk"]["Ts"][n]
        dt, on = g["duration"][:, None], g["open"] != 0
        now, T = w["now"][n], Ts[ring]
        if before is None:   # empty history: ambient pressure
            hist, weight, steady = np.full((1, len(w["x"])), vap.p0), np.ones((1, len(w["x"]))), on.all(0)
        else:
            had = before["open"] != 0
            weight = before["duration"][:, None] * np.where(had.any(0), had, True)
            hist, weight, steady = before["p"], weight / weight.sum(0), on.all(0) & had.all(0)
        S = steady[col]
        J, b, _ = vap.knight(np.broadcast_to(T, (len(g), len(T))), g["p"][:, col])
        book(n, "same", J, b, dt * A * S, ring)
        book(n, "mask", J, b, dt * A * (on[:, col] & ~S), ring, -1)
        J, b, _ = vap.knight(np.broadcast_to(Ts, (len(g), nr)), np.array([at_rings(w["r"], w["x"], p) for p in g["p"]]))
        book(n, "centre", J, b, dt * np.bincount(ring, A * S, nr))
        J, b, _ = vap.knight(np.broadcast_to(T, (len(hist), len(T))), hist[:, col])
        book(n, "old", J, b, w["dt"] * weight[:, col] * A * S, ring)
        book(n, "mask", J, b, w["dt"] * weight[:, col] * A * (now[col] & ~S), ring)
        before = g
    return out
