"""Optical properties of the LTE Cu–air mixture (W2, PLAN v3 §3.2).

alpha_1064(state)  : laser absorption coefficient [1/m] = e–ion free–free + photoionisation of excited
                     levels (Kramers–Unsöld) + e–neutral free–free (Drude-type with quantum factor),
                     all with stimulated-emission correction; no multiplicative tuning factors.
nec(state, limit)  : net emission coefficient [W/m^3/sr]; limit 'thin' (all NIST lines with A + continuum)
                     or 'trap' (resonance lines removed). Q_rad = 4π·NEC.
pop_table(state)   : n_z / Q_z per element and stage (m^-3), from which imaging computes any level
                     population n_u = (n_z/Q_z) g_u exp(−E_u/kT) exactly.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.special import voigt_profile

from lipsim import params as P
from lipsim.eos import mixture as mx
from lipsim.eos.nist_io import read_lines

K_B = P.get("k_B")
H = P.get("h")
C = P.get("c")
E_CH = P.get("e")
M_E = P.get("m_e")
EPS0 = P.get("eps0")
AMU = P.get("amu")
EV = E_CH
HBAR = H / (2.0 * np.pi)
A0 = 5.29177210903e-11   # math (Bohr radius, m)
RY_EV = 13.605693122994  # math (Rydberg energy, eV)
MASS_AMU = {"Cu": P.get("A_Cu"), **P.get("atomic_weights_air")}
NIST = Path(__file__).resolve().parents[3] / "data" / "atomic" / "nist"
import os

_UG_BETA, _WG_BETA = np.polynomial.legendre.leggauss(16)  # num (polar quadrature order)
_U_BETA = 0.5 * (_UG_BETA + 1.0)
_W_BETA = 0.5 * _WG_BETA
_INV_SQRT2 = 1.0 / np.sqrt(2.0)
_SQRT_PI = np.sqrt(np.pi)
_LN2 = np.log(2.0)

LINE_SPECTRA = {"Cu": ["I", "II"], "N": ["I", "II"], "O": ["I", "II"], "Ar": ["I", "II"]}
# P1 polish Stage C (PREREG 2026-12-06, review_1206 N1): "nist" (default, v1d/v1e tables) or "nist+kurucz" (NIST lines
# plus Kurucz .pos lines for Cu I-III, adding the Cu III spectrum). Spawned table workers see it through LIPSIM_LINES.
LINE_SOURCE = os.environ.get("LIPSIM_LINES", "nist")


def set_line_source(src: str):
    global LINE_SOURCE
    if src not in ("nist", "nist+kurucz"):
        raise ValueError(src)
    LINE_SOURCE = src
    os.environ["LIPSIM_LINES"] = src
    line_data.cache_clear()
    _line_esc_data.cache_clear()
    spectrum_lines.cache_clear()


def line_spectra() -> dict:
    if LINE_SOURCE == "nist+kurucz":
        return {**LINE_SPECTRA, "Cu": ["I", "II", "III"]}
    return LINE_SPECTRA


@lru_cache(maxsize=32)  # num (cache size)
def spectrum_lines(el: str, sp: str):
    """Line list of one spectrum under the current LINE_SOURCE."""
    from lipsim.eos import kurucz_io as kz
    ni = read_lines(NIST / f"{el}_{sp}_lines.tsv", f"{el} {sp}")
    z = ROMAN.index(sp)
    if LINE_SOURCE == "nist+kurucz" and (el, z) in kz.CODES:
        return kz.merge(ni, kz.read_gf(kz.KURUCZ / "src" / f"gf{kz.CODES[(el, z)]}.pos", f"{el} {sp}"))
    return ni
POP_STAGES = {"Cu": [0, 1, 2], "N": [0, 1], "O": [0, 1], "Ar": [0, 1]}
ROMAN = ["I", "II", "III"]


def _K(nu, T, Z):
    """Kramers coefficient (m^5): κ'_ff = K n_e n_i (no stimulated emission), SI form of Zel'dovich–Raizer."""
    e2 = E_CH ** 2 / (4 * np.pi * EPS0)  # math
    return (4.0 / 3.0) * np.sqrt(2 * np.pi / (3 * M_E * K_B * T)) * Z ** 2 * e2 ** 3 / (H * C * M_E * nu ** 3) * P.get("gaunt_ff")  # math


def alpha_at(state: mx.State, wavelength: float) -> dict:
    T = state.T
    nu = C / wavelength
    x = H * nu / (K_B * T)
    ne = state.ne
    k_ei = 0.0
    for key, n in state.n.items():
        if "+" in key:
            z = int(key.split("+")[1])
            if z > 0:
                k_ei += _K(nu, T, z) * ne * n * np.expm1(x)  # ff+bf (Unsöld), incl. stimulated emission
    # e–neutral: Drude form with momentum-transfer collision frequency, quantum factor (1-e^-x)/x
    v_th = np.sqrt(8 * K_B * T / (np.pi * M_E))  # math
    n_cu0 = state.n.get("Cu+0", 0.0)
    n_air0 = sum(v for k, v in state.n.items() if k in ("N+0", "O+0", "Ar+0", "N2", "O2", "NO"))
    nu_en = v_th * (n_cu0 * P.get("sigma_en_Cu") + n_air0 * P.get("sigma_en_air"))
    omega = 2 * np.pi * nu  # math
    k_en = ne * E_CH ** 2 * nu_en / (EPS0 * M_E * C * omega ** 2) * (-np.expm1(-x)) / x
    return {"ei": k_ei, "en": k_en, "total": k_ei + k_en}


@lru_cache(maxsize=1)
def line_data():
    out = []
    for el, sps in line_spectra().items():
        for z, sp in enumerate(sps):
            out.append((el, z, spectrum_lines(el, sp)))
    return out


def nec_continuum(state: mx.State) -> float:
    """Optically thin bolometric continuum NEC [W/m^3/sr]: Kramers ff + hydrogenic fb (reg:fb_over_ff)."""
    kT = K_B * state.T
    e2 = E_CH ** 2 / (4 * np.pi * EPS0)  # math
    pff_coef = 32 * np.pi / 3 * np.sqrt(2 * np.pi / (3 * M_E)) * e2 ** 3 / (M_E * C ** 3 * H) * np.sqrt(kT) * P.get("gaunt_ff")  # math
    tot = 0.0
    for key, n in state.n.items():
        if "+" in key and n > 0:
            el, z = key.split("+")
            z = int(z)
            if z == 0:
                continue
            p_ff = pff_coef * z ** 2 * state.ne * n
            chi = mx.species(el).chi_eV[z - 1] * EV if z - 1 < len(mx.species(el).chi_eV) else 0.0
            tot += p_ff * (1.0 + chi / kT) / (4 * np.pi)  # reg:fb_over_ff
    return float(tot)


def nec(state: mx.State, limit: str = "thin") -> float:
    """Net emission coefficient W/m^3/sr (lines + continuum)."""
    T = state.T
    kT = K_B * T
    tot = 0.0
    for el, z, L in line_data():
        nz = state.n.get(f"{el}+{z}", 0.0)
        if nz <= 0 or state.Q is None or el not in state.Q:
            continue
        Qz = state.Q[el][z]
        sel = np.ones(len(L.A), bool)
        if limit == "trap":
            sel &= L.Ei > 0.0  # reg:nec_trap_rule (lower level = ground level -> resonance line removed)
        # only upper levels below the lowered ionisation limit exist
        lim = mx.species(el).chi_eV[z] - (z + 1) * state.dchi_eV
        sel &= L.Ek < lim
        nu = C / (L.wl_nm[sel] * 1e-9)  # math (nm -> m)
        tot += np.sum(H * nu * L.A[sel] * nz * L.gk[sel] * np.exp(-L.Ek[sel] * EV / kT) / Qz) / (4 * np.pi)  # math
    tot += nec_continuum(state)
    return float(tot)


def beta_sphere(t):
    """Exact volume- and angle-averaged uniform-sphere escape probability:
    beta(t) = (3 / (2 t)) * int_0^1 u (1 - exp(-2 t u)) du, using expm1 for numerical stability."""
    t_arr = np.asarray(t, float)
    scalar = t_arr.ndim == 0
    t_1d = np.atleast_1d(t_arr).ravel()
    out = np.empty_like(t_1d)
    sm = t_1d < 1e-4  # num (Taylor cutoff)
    if np.any(sm):
        ts = t_1d[sm]
        out[sm] = 1.0 - 0.75 * ts + 0.4 * ts ** 2 - ts ** 3 / 6.0  # math (Taylor expansion of beta(t))
    if np.any(~sm):
        tl = t_1d[~sm]
        val = np.sum(_W_BETA[None, :] * _U_BETA[None, :] * (-np.expm1(-2.0 * tl[:, None] * _U_BETA[None, :])), axis=1)
        out[~sm] = 1.5 * val / tl  # math
    if scalar:
        return float(out[0])
    return out.reshape(t_arr.shape)


def line_gamma_L_hz(log_grad, log_gstark, Ek_eV, chi_eV, z: int, ne_m3, T_K):
    """Lorentz HWHM [Hz] from Kurucz radiative + Stark damping where finite and non-zero;
    Cowley (1971) Stark fallback strictly for missing or zero Stark entries (air + 15 Cu II entries)."""
    ne_cm3 = ne_m3 * 1e-6  # math (m^-3 -> cm^-3)
    has_g = np.isfinite(log_grad) & (log_grad != 0.0)
    g_rad = np.where(has_g, 10.0 ** np.where(has_g, log_grad, 0.0), 0.0)
    has_s = np.isfinite(log_gstark) & (log_gstark != 0.0)
    T_eff = np.maximum(T_K, 100.0)  # num (floor for Stark T^(1/6))
    g_stk_kz = np.where(has_s, (10.0 ** np.where(has_s, log_gstark, -10.0)) * ne_cm3 * (T_eff / 1e4) ** (1.0 / 6.0), 0.0)  # math (Kurucz T^(1/6) Stark scaling)
    E_bind = np.maximum(chi_eV - Ek_eV, 0.5)  # num (binding energy floor, eV)
    n_eff2 = (z + 1) ** 2 * RY_EV / E_bind
    kT_eV = np.maximum(K_B * T_K / E_CH, 0.05)  # num (kT floor, eV)
    g_stk_cowley = 16.0 * (np.pi / 3.0) ** 1.5 * (HBAR / M_E) * A0 * ne_m3 * np.sqrt(RY_EV / kT_eV) * (n_eff2 ** 2 / (z + 1) ** 2) * 0.2  # math (Cowley 1971 rad/s FWHM)
    g_stk = np.where(has_s, g_stk_kz, g_stk_cowley)
    return (g_rad + g_stk) / (4.0 * np.pi), ~has_s  # math (rad/s FWHM -> Hz HWHM)


@lru_cache(maxsize=16)  # num (quadrature grid cache)
def _voigt_u_grid(n_grid: int = 240, s_max: float = 21.0) -> tuple[np.ndarray, np.ndarray]:  # num (default wing-converged grid)
    """Non-uniform half-grid and trapezoid weights in units of Voigt HWHM (spans to > 1e7 HWHM)."""
    u = 0.02 * np.sinh(np.linspace(0.0, s_max, n_grid))  # num (sinh quadrature grid)
    du = np.diff(u)
    w = np.empty_like(u)
    w[0] = 0.5 * du[0]
    w[-1] = 0.5 * du[-1]
    w[1:-1] = 0.5 * (du[:-1] + du[1:])
    return u, w


def sphere_escape_factor(tau_D, a_v, tau_c=None, n_grid: int = 240, s_max: float = 21.0) -> np.ndarray:  # num (default quadrature)
    """Profile-averaged uniform-sphere escape probability int phi(x) beta(tau_D sqrt(pi) phi(x) + tau_c) dx
    evaluated on a Voigt-HWHM-scaled, wing-converged quadrature grid (2 int_0^inf phi dx >= 0.9999)."""
    tD_all = np.asarray(tau_D, float)
    av_all = np.asarray(a_v, float)
    tc_all = None if tau_c is None else np.asarray(tau_c, float)
    res = np.ones_like(tD_all, float)
    if tc_all is not None:
        thin_line = (tD_all <= 1e-5) & (tc_all > 1e-5)  # num (optically thin line with continuum opacity)
        if np.any(thin_line):
            res[thin_line] = beta_sphere(tc_all[thin_line])
    thick = tD_all > 1e-5  # num (threshold for profile quadrature)
    idx = np.where(thick)[0]
    if idx.size == 0:
        return res
    u_grid, w_trap = _voigt_u_grid(n_grid, s_max)
    for k0 in range(0, len(idx), 1024):  # num (chunk size)
        sl = idx[k0:k0 + 1024]  # num (chunk size)
        tD = tD_all[sl]
        av = av_all[sl]
        # Olivero-Longbothum Voigt HWHM in Doppler units
        hw = 0.5346 * av + np.sqrt(0.2166 * av ** 2 + _LN2)  # math (Voigt HWHM approximation)
        x_tau1 = np.sqrt(np.maximum(tD * av, 0.0) / _SQRT_PI)
        scale = np.maximum(hw, x_tau1 / 5000.0)  # num (guarantee x_max >> x_tau1)
        x = scale[:, None] * u_grid[None, :]
        px = voigt_profile(x, _INV_SQRT2, av[:, None])
        pw = 2.0 * px * w_trap[None, :] * scale[:, None]  # math (even-function quadrature weights)
        pw = pw / np.sum(pw, axis=1, keepdims=True)
        t_tot = (tD[:, None] * _SQRT_PI) * px
        if tc_all is not None:
            t_tot = t_tot + tc_all[sl][:, None]
        B = beta_sphere(t_tot)
        res[sl] = np.sum(pw * B, axis=1)
    return np.clip(res, 0.0, 1.0)


def _interp2_log(ltD: np.ndarray, lav: np.ndarray, grid: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Fast vectorized bilinear interpolation on uniform (ltD, lav) axes (monotonicity-preserving)."""
    dx = ltD[1] - ltD[0]
    dy = lav[1] - lav[0]
    fx = (x - ltD[0]) / dx
    fy = (y - lav[0]) / dy
    ix = np.clip(np.floor(fx).astype(np.intp), 0, len(ltD) - 2)
    iy = np.clip(np.floor(fy).astype(np.intp), 0, len(lav) - 2)
    tx = np.clip(fx - ix, 0.0, 1.0)
    ty = np.clip(fy - iy, 0.0, 1.0)
    v00 = grid[ix, iy]
    v10 = grid[ix + 1, iy]
    v01 = grid[ix, iy + 1]
    v11 = grid[ix + 1, iy + 1]
    return (1.0 - tx) * ((1.0 - ty) * v00 + ty * v01) + tx * ((1.0 - ty) * v10 + ty * v11)


def _interp3_log(ltD: np.ndarray, lav: np.ndarray, ltc: np.ndarray, grid: np.ndarray,
                 x: np.ndarray, y: np.ndarray, z: np.ndarray) -> np.ndarray:
    """Fast vectorized trilinear interpolation on uniform (ltD, lav, ltc) axes (monotonicity-preserving)."""
    fx = (x - ltD[0]) / (ltD[1] - ltD[0])
    fy = (y - lav[0]) / (lav[1] - lav[0])
    fz = (z - ltc[0]) / (ltc[1] - ltc[0])
    ix = np.clip(np.floor(fx).astype(np.intp), 0, len(ltD) - 2)
    iy = np.clip(np.floor(fy).astype(np.intp), 0, len(lav) - 2)
    iz = np.clip(np.floor(fz).astype(np.intp), 0, len(ltc) - 2)
    tx = np.clip(fx - ix, 0.0, 1.0)
    ty = np.clip(fy - iy, 0.0, 1.0)
    tz = np.clip(fz - iz, 0.0, 1.0)
    c00 = grid[ix, iy, iz] * (1.0 - tz) + grid[ix, iy, iz + 1] * tz
    c10 = grid[ix + 1, iy, iz] * (1.0 - tz) + grid[ix + 1, iy, iz + 1] * tz
    c01 = grid[ix, iy + 1, iz] * (1.0 - tz) + grid[ix, iy + 1, iz + 1] * tz
    c11 = grid[ix + 1, iy + 1, iz] * (1.0 - tz) + grid[ix + 1, iy + 1, iz + 1] * tz
    return (1.0 - tx) * ((1.0 - ty) * c00 + ty * c01) + tx * ((1.0 - ty) * c10 + ty * c11)


def build_escape_tables() -> dict:
    """Precompute exact wing-converged 2D E0(tau_D, a_v) and 3D E3(tau_D, a_v, tau_c) log-tables."""
    u, w_trap = _voigt_u_grid(280, 21.0)  # num (high-accuracy wing-converged quadrature)
    ltD2 = np.linspace(-5.0, 10.0, 151)  # num (0.1 dex)
    lav2 = np.linspace(-5.0, 6.0, 111)   # num (0.1 dex)
    tD2 = 10.0 ** ltD2
    av2 = 10.0 ** lav2
    E0 = np.empty((len(ltD2), len(lav2)), float)
    for j, av in enumerate(av2):
        hw = 0.5346 * av + np.sqrt(0.2166 * av ** 2 + _LN2)  # math
        x = hw * u
        px = voigt_profile(x, _INV_SQRT2, av)
        pw = 2.0 * px * w_trap * hw  # math
        pw /= np.sum(pw)
        E0[:, j] = beta_sphere((tD2[:, None] * _SQRT_PI) * px[None, :]) @ pw
    ltD3 = np.linspace(-5.0, 10.0, 76)   # num (0.2 dex)
    lav3 = np.linspace(-5.0, 6.0, 56)    # num (0.2 dex)
    ltc3 = np.linspace(-5.0, 5.0, 51)    # num (0.2 dex)
    tD3 = 10.0 ** ltD3
    av3 = 10.0 ** lav3
    tc3 = 10.0 ** ltc3
    E3 = np.empty((len(ltD3), len(lav3), len(ltc3)), float)
    for j, av in enumerate(av3):
        hw = 0.5346 * av + np.sqrt(0.2166 * av ** 2 + _LN2)  # math
        x = hw * u
        px = voigt_profile(x, _INV_SQRT2, av)
        pw = 2.0 * px * w_trap * hw  # math
        pw /= np.sum(pw)
        base = (tD3[:, None] * _SQRT_PI) * px[None, :]
        for k, tc in enumerate(tc3):
            E3[:, j, k] = beta_sphere(base + tc) @ pw
    return {
        "ltD2": ltD2, "lav2": lav2, "logE0": np.log(np.maximum(E0, 1e-300)),  # num
        "ltD3": ltD3, "lav3": lav3, "ltc3": ltc3, "logE3": np.log(np.maximum(E3, 1e-300)),  # num
    }


_ESC_TABLES_CACHE: dict | None = None


def get_escape_tables() -> dict:
    global _ESC_TABLES_CACHE
    if _ESC_TABLES_CACHE is None:
        _ESC_TABLES_CACHE = build_escape_tables()
    return _ESC_TABLES_CACHE


def set_escape_tables(tables: dict):
    global _ESC_TABLES_CACHE
    _ESC_TABLES_CACHE = tables


def sphere_escape_factor_fast(tau_D, a_v, tau_c=None, tables: dict | None = None) -> np.ndarray:
    """Fast monotonicity-preserving lookup of sphere_escape_factor (< 2e-3 max error across 15 decades),
    automatically falling back to direct quadrature for any out-of-range point."""
    tD = np.asarray(tau_D, float)
    av = np.asarray(a_v, float)
    tc = None if tau_c is None else np.asarray(tau_c, float)
    tab = get_escape_tables() if tables is None else tables
    res = np.ones_like(tD, float)

    if tc is not None:
        thin_l = (tD <= 1e-5) & (tc > 1e-5)  # num
        if np.any(thin_l):
            res[thin_l] = beta_sphere(tc[thin_l])
    thick = tD > 1e-5  # num
    if not np.any(thick):
        return res

    # Split thick lines into continuum-negligible (2D table), continuum-active (3D table), and out-of-bounds (direct).
    # Below a_v = 1e-5 the Voigt profile is indistinguishable from pure Doppler (< 1e-4); clamp lower bound.
    av_lo = np.maximum(av, 1e-5)  # num (pure-Doppler floor)
    if tc is None:
        in2 = thick & (tD <= 1e10) & (av_lo <= 1e6)  # num (2D table bounds)
        in3 = np.zeros_like(thick)
    else:
        has_c = tc > 1e-5  # num
        in2 = thick & (~has_c) & (tD <= 1e10) & (av_lo <= 1e6)  # num
        in3 = thick & has_c & (tD <= 1e10) & (av_lo <= 1e6) & (tc <= 1e5)  # num (3D table bounds)
    oob = thick & (~in2) & (~in3)

    if np.any(in2):
        res[in2] = np.exp(_interp2_log(tab["ltD2"], tab["lav2"], tab["logE0"],
                                       np.log10(tD[in2]), np.log10(av_lo[in2])))
    if np.any(in3):
        res[in3] = np.exp(_interp3_log(tab["ltD3"], tab["lav3"], tab["ltc3"], tab["logE3"],
                                       np.log10(tD[in3]), np.log10(av_lo[in3]), np.log10(tc[in3])))
    if np.any(oob):
        res[oob] = sphere_escape_factor(tD[oob], av[oob], None if tc is None else tc[oob])
    return np.clip(res, 0.0, 1.0)


@lru_cache(maxsize=1)
def _line_esc_data():
    """Cached per-species arrays for fast self-absorbed NEC evaluation."""
    chi_map = {el: mx.species(el).chi_eV for el in ("Cu", "N", "O", "Ar")}
    out = []
    for el, z, L in line_data():
        wl_m = np.asarray(L.wl_nm, float) * 1e-9  # math (nm -> m)
        nu = C / wl_m
        lgr = np.full(len(L.A), np.nan) if L.log_grad is None else np.asarray(L.log_grad, float)
        lgs = np.full(len(L.A), np.nan) if L.log_gstark is None else np.asarray(L.log_gstark, float)
        out.append((el, int(z), wl_m, nu, np.asarray(L.A, float), np.asarray(L.Ei, float),
                    np.asarray(L.Ek, float), np.asarray(L.gi, float), np.asarray(L.gk, float),
                    lgr, lgs, float(chi_map[el][int(z)]), float(MASS_AMU[el] * AMU)))
    return out


def nec_esc_multi(state: mx.State, R_list_m, include_cont_opacity: bool = True,
                  use_table: bool = True, n_grid: int = 240, s_max: float = 21.0) -> tuple[np.ndarray, float, float]:  # num (default quadrature)
    """Self-absorbed NEC [W/m^3/sr] for one or more closure radii R_list_m [m] in a single pass.

    Applies profile-averaged uniform-sphere escape probability to every surviving line (including
    line-center continuum opacity when include_cont_opacity=True), and adds thin bolometric
    ff+fb continuum (PREREG_v0 P2-rad Stage 1 approximation).
    Returns (nec_tot_array, thin_lines_sr, cont_thin_sr).
    """
    R_arr = np.asarray(R_list_m, float)
    nR = len(R_arr)
    T = float(state.T)
    kT = K_B * T
    ne = float(state.ne)
    dchi = float(state.dchi_eV)
    # Precompute sum_z z^2 n_z for Kramers-Unsold continuum opacity at line center
    z2_ni = 0.0
    if include_cont_opacity and ne > 0.0:
        for key, n in state.n.items():
            if "+" in key and n > 0.0:
                z = int(key.split("+")[1])
                if z > 0:
                    z2_ni += (z ** 2) * n
    if include_cont_opacity and z2_ni > 0.0 and ne > 0.0:
        e2 = E_CH ** 2 / (4.0 * np.pi * EPS0)  # math
        k_c_pref = (4.0 / 3.0) * np.sqrt(2.0 * np.pi / (3.0 * M_E * kT)) * (e2 ** 3) / (H * C * M_E) * P.get("gaunt_ff") * ne * z2_ni  # math
    else:
        k_c_pref = 0.0

    lines_esc = np.zeros(nR, float)
    thin_lines = 0.0
    R_max = float(np.max(R_arr)) if nR > 0 else 0.0
    esc_tab = get_escape_tables() if (use_table and R_max > 0.0) else None

    for el, z, wl_m, nu, A, Ei, Ek, gi, gk, lgr, lgs, chi_z, mass in _line_esc_data():
        nz = float(state.n.get(f"{el}+{z}", 0.0))
        if nz <= 0.0 or state.Q is None or el not in state.Q:
            continue
        Qz = float(state.Q[el][z])
        lim = chi_z - (z + 1) * dchi
        alive = Ek < lim
        if not np.any(alive):
            continue
        wl_a = wl_m[alive]; nu_a = nu[alive]; A_a = A[alive]
        Ei_a = Ei[alive]; Ek_a = Ek[alive]; gi_a = gi[alive]; gk_a = gk[alive]
        lgr_a = lgr[alive]; lgs_a = lgs[alive]

        n_u = (nz / Qz) * gk_a * np.exp(-Ek_a * EV / kT)
        eps_sr = (H * nu_a) * A_a * n_u / (4.0 * np.pi)  # math (W/m^3/sr)
        eps_sum = float(np.sum(eps_sr))
        thin_lines += eps_sum
        if eps_sum <= 0.0:
            continue
        if R_max <= 0.0:
            lines_esc += eps_sum
            continue

        n_l = (nz / Qz) * gi_a * np.exp(-Ei_a * EV / kT)
        x_hnu = H * nu_a / kT
        kint = (wl_a ** 2 / (8.0 * np.pi)) * A_a * (gk_a / gi_a) * n_l * (-np.expm1(-x_hnu))  # math (integrated line opacity)
        dnu_D = np.sqrt(2.0 * kT / mass) / wl_a
        kap_D = kint / (_SQRT_PI * dnu_D)
        kap_c0 = k_c_pref * (nu_a ** -3) * np.expm1(np.minimum(x_hnu, 500.0)) if k_c_pref > 0.0 else None  # num (overflow guard)

        need_q = (kap_D * R_max) > 1e-5  # num (threshold for self-absorption)
        if np.any(~need_q):
            e_thin = eps_sr[~need_q]
            if kap_c0 is None:
                lines_esc += float(np.sum(e_thin))
            else:
                kc_thin = kap_c0[~need_q]
                for ir, R in enumerate(R_arr):
                    if R <= 0.0:
                        lines_esc[ir] += float(np.sum(e_thin))
                    else:
                        tc = kc_thin * R
                        esc = np.where(tc > 1e-5, beta_sphere(tc), 1.0)  # num
                        lines_esc[ir] += float(np.sum(e_thin * esc))

        idx = np.where(need_q)[0]
        if idx.size > 0:
            gL, _ = line_gamma_L_hz(lgr_a[idx], lgs_a[idx], Ek_a[idx], chi_z, z, ne, T)
            av_all = gL / dnu_D[idx]
            kapD_q = kap_D[idx]
            eps_q = eps_sr[idx]
            kc_q = None if kap_c0 is None else kap_c0[idx]
            if use_table:
                for ir, R in enumerate(R_arr):
                    if R <= 0.0:
                        lines_esc[ir] += float(np.sum(eps_q))
                    else:
                        esc = sphere_escape_factor_fast(kapD_q * R, av_all, None if kc_q is None else kc_q * R, tables=esc_tab)
                        lines_esc[ir] += float(np.sum(eps_q * esc))
            else:
                for ir, R in enumerate(R_arr):
                    if R <= 0.0:
                        lines_esc[ir] += float(np.sum(eps_q))
                    else:
                        esc = sphere_escape_factor(kapD_q * R, av_all, None if kc_q is None else kc_q * R,
                                                   n_grid=n_grid, s_max=s_max)
                        lines_esc[ir] += float(np.sum(eps_q * esc))

    cont_sr = nec_continuum(state)
    return lines_esc + cont_sr, float(thin_lines), float(cont_sr)


def nec_esc(state: mx.State, R_p_m: float, include_cont_opacity: bool = True,
            use_table: bool = True, n_grid: int = 240, s_max: float = 21.0) -> float:  # num (default quadrature)
    """Self-absorbed NEC [W/m^3/sr] at one closure length R_p_m [m] (lines escaped + thin continuum)."""
    vals, _, _ = nec_esc_multi(state, [R_p_m], include_cont_opacity=include_cont_opacity,
                               use_table=use_table, n_grid=n_grid, s_max=s_max)
    return float(vals[0])


def pop_fields(state: mx.State) -> dict:
    out = {}
    for el, zs in POP_STAGES.items():
        for z in zs:
            nz = state.n.get(f"{el}+{z}", 0.0)
            q = state.Q[el][z] if (state.Q is not None and el in state.Q) else 1.0
            out[f"nQ_{el}{z}"] = nz / q
            out[f"n_{el}{z}"] = nz
    # all ions by charge (continuum emission/absorption needs Σ z² n_z, Σ n_z(z≥1) and the recombination energy)
    # v2.1 imaging (PREREG 2026-11-26 'continuum charge states'): every ion charge the EOS carries, not only z <= 3
    zsum = {z: 0.0 for z in range(1, max(mx.STAGES.values()) + 1)}
    for key, n in state.n.items():
        if "+" in key:
            z = int(key.split("+")[1])
            if z in zsum:
                zsum[z] += n
    for z, v in zsum.items():
        out[f"nion_z{z}"] = v
    return out
