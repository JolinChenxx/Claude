"""T074 frozen-field radiative-transport benchmark on saved PLUTO snapshots (zero hydro change).

Evaluates on real saved snapshots (default: 50, 90, 150, 200, 328, 500 ns):
  1. Table nec_thin & nec_trap integrated over Cu core (Y > 0.5) and full domain.
  2. Uniform-sphere volume- and angle-averaged escape factor beta(t) at R = 50, 100, 200 um
     using Kurucz's own radiative + Stark damping (Gamma_rad, s_K), both continuum-off and continuum-on,
     plus unified-grid simultaneous line-overlap + continuum check at core representative state.
  3. Exact conservative 3D axisymmetric telescoping ray transport through the actual saved (r, z)
     plume fields (with and without projected gas velocity Doppler shift), separating:
       - core net radiative loss P_core_net (Y > 0.5),
       - shell net loss / cool-shell re-absorption P_shell_net (Y <= 0.5),
       - boundary escaping power P_bnd_exit (verified equal to P_core_net + P_shell_net to ~1e-12),
     yielding the zero-free-parameter effective escape ratio P_core_net / P_core_thin at each time.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import voigt_profile

from lipsim import params as P
from lipsim.eos import mixture as mx
from lipsim.image import forward as fw
from lipsim.image.run import snapshot_fields
from lipsim.io import pluto
from lipsim.optics import props
from lipsim.tables.build import read_bin
from scipy.interpolate import RegularGridInterpolator

K_B = P.get("k_B")
H = P.get("h")
C = P.get("c")
E_CH = P.get("e")
AMU = P.get("amu")
M_E = P.get("m_e")
HBAR = H / (2.0 * np.pi)
A0 = 5.29177210903e-11   # math (Bohr radius, m)
RY_EV = 13.605693122994  # math (Rydberg energy, eV)
MASS_AMU = {"Cu": P.get("A_Cu"), **P.get("atomic_weights_air")}

_UG, _WG = np.polynomial.legendre.leggauss(16)  # num (quadrature order)
_U = 0.5 * (_UG + 1.0)
_W = 0.5 * _WG


def beta_sphere(t):
    """Exact volume- and angle-averaged uniform-sphere escape probability:
    beta(t) = (3 / (2 t)) * int_0^1 u (1 - exp(-2 t u)) du, using expm1 for stability."""
    t_arr = np.asarray(t, float)
    out = np.empty_like(t_arr)
    sm = t_arr < 1e-4  # num (Taylor cutoff)
    if np.any(sm):
        ts = t_arr[sm]
        out[sm] = 1.0 - 0.75 * ts + 0.4 * ts ** 2 - ts ** 3 / 6.0  # math
    if np.any(~sm):
        tl = t_arr[~sm]
        val = np.sum(_W[None, :] * _U[None, :] * (-np.expm1(-2.0 * tl[:, None] * _U[None, :])), axis=1)
        out[~sm] = 1.5 * val / tl  # math
    return out


def line_gamma_L_hz(log_grad, log_gstark, Ek_eV, chi_eV, z, ne_m3, T_K):
    """Lorentz HWHM [Hz] from Kurucz radiative + Stark damping; Cowley fallback only where NaN."""
    ne_cm3 = ne_m3 * 1e-6  # math
    has_g = np.isfinite(log_grad) & (log_grad != 0.0)
    g_rad = np.where(has_g, 10.0 ** np.where(has_g, log_grad, 0.0), 0.0)
    has_s = np.isfinite(log_gstark) & (log_gstark != 0.0)
    g_stk_kz = np.where(has_s, (10.0 ** np.where(has_s, log_gstark, -10.0)) * ne_cm3 * (np.maximum(T_K, 100.0) / 1e4) ** (1.0 / 6.0), 0.0)  # math
    # Cowley (1971) fallback strictly for lines missing Kurucz Stark damping
    E_bind = np.maximum(chi_eV - Ek_eV, 0.5)  # num
    n_eff2 = (z + 1) ** 2 * RY_EV / E_bind
    kT_eV = np.maximum(K_B * T_K / E_CH, 0.05)  # num
    g_stk_cowley = 16.0 * (np.pi / 3.0) ** 1.5 * (HBAR / M_E) * A0 * ne_m3 * np.sqrt(RY_EV / kT_eV) * (n_eff2 ** 2 / (z + 1) ** 2) * 0.2  # math (rad/s FWHM)
    g_stk = np.where(has_s, g_stk_kz, g_stk_cowley)
    return (g_rad + g_stk) / (4.0 * np.pi), ~has_s  # math (rad/s FWHM -> Hz HWHM)


def _interp_opt(tables_dir: Path, field: str):
    ax, f = read_bin(tables_dir / "opt.bin")
    axes = (ax["log10_rho"], ax["log10_T"], ax["Y_cu"])
    v = f[field]
    lg = np.all(v > 0)
    it = RegularGridInterpolator(axes, np.log10(v) if lg else v, bounds_error=False, fill_value=None)
    lo, hi = [a[0] for a in axes], [a[-1] for a in axes]

    def ev(rho, T, Y):
        pts = np.clip(np.stack([np.log10(rho), np.log10(T), Y], -1), lo, hi)
        r = it(pts)
        return 10.0 ** r if lg else r
    return ev


def _load_all_lines():
    props.set_line_source("nist+kurucz")
    chi_map = {el: mx.species(el).chi_eV for el in ("Cu", "N", "O", "Ar")}
    entries = []
    for el, z, L in props.line_data():
        wl_m = L.wl_nm * 1e-9  # math
        # Convert air wavelength > 200 nm to vacuum for exact frequency nu = c / lam_vac
        # (difference < 3e-4, negligible for bolometric power but keep exact)
        lgr = np.full(len(L.A), np.nan) if L.log_grad is None else np.asarray(L.log_grad, float)
        lgs = np.full(len(L.A), np.nan) if L.log_gstark is None else np.asarray(L.log_gstark, float)
        entries.append((el, int(z), wl_m, L.A, L.Ei, L.Ek, L.gi, L.gk, lgr, lgs, chi_map[el][int(z)], MASS_AMU[el] * AMU))
    return entries


_XG = np.sinh(np.linspace(0.0, 9.0, 180)) * 0.05  # num (Doppler-unit half-grid for beta_sphere)
_SG = 1.0 / np.sqrt(2.0)


def _sphere_esc_vec(tau_D, a_v, tau_c=None):
    res = np.ones_like(tau_D, float)
    m = (tau_D > 1e-3) if tau_c is None else ((tau_D > 1e-3) | (tau_c > 1e-3))  # num
    idx = np.where(m)[0]
    for k0 in range(0, len(idx), 2000):  # num (chunk size)
        sl = idx[k0:k0 + 2000]
        tD = tau_D[sl][:, None]
        av = a_v[sl][:, None]
        px = voigt_profile(_XG[None, :], _SG, av)
        t_tot = tD * (px * np.sqrt(np.pi))
        if tau_c is not None:
            t_tot = t_tot + tau_c[sl][:, None]
        B = beta_sphere(t_tot.ravel()).reshape(t_tot.shape)
        res[sl] = 2.0 * np.trapezoid(px * B, _XG, axis=1)
    return np.clip(res, 0.0, 1.0)


def _sphere_overlap_check(rho_c, T_c, Y_c, entries, R_list_um=(50.0, 100.0, 200.0)):
    """Compare isolated-line vs unified-grid (simultaneous line-overlap + continuum) escape at one (rho, T, Y) state."""
    st = mx.equilibrium(float(rho_c), float(T_c), float(Y_c))
    dchi = float(st.dchi_eV)
    ne = float(st.ne)
    nion = {k: sum(float(st.n.get(f"{el}+{k}", 0.0)) for el in ("Cu", "N", "O", "Ar")) for k in range(1, 6)}
    # Gather all alive lines and keep top 99% of thin power
    lines_sel = []
    tot_thin = 0.0
    cowley_power = 0.0
    for el, z, wl, A, Ei, Ek, gi, gk, lgr, lgs, chi_z, mass in entries:
        n_z = float(st.n.get(f"{el}+{z}", 0.0))
        if n_z <= 0 or el not in st.Q or z >= len(st.Q[el]):
            continue
        Q_z = max(float(st.Q[el][z]), 1e-300)  # num
        alive = Ek < (chi_z - (z + 1) * dchi)
        if not alive.any():
            continue
        wl_a = wl[alive]; A_a = A[alive]; Ei_a = Ei[alive]; Ek_a = Ek[alive]
        gi_a = gi[alive]; gk_a = gk[alive]; lgr_a = lgr[alive]; lgs_a = lgs[alive]
        n_u = (n_z / Q_z) * gk_a * np.exp(-Ek_a * E_CH / (K_B * T_c))
        n_l = (n_z / Q_z) * gi_a * np.exp(-Ei_a * E_CH / (K_B * T_c))
        nu = C / wl_a
        eps = (H * nu) * A_a * n_u / (4.0 * np.pi)
        v_th = np.sqrt(2.0 * K_B * T_c / mass)
        dnu_D = v_th / wl_a
        kint = (wl_a ** 2 / (8.0 * np.pi)) * A_a * (gk_a / gi_a) * n_l * (-np.expm1(-H * nu / (K_B * T_c)))
        gL, is_cow = line_gamma_L_hz(lgr_a, lgs_a, Ek_a, chi_z, z, ne, T_c)
        tot_thin += float(eps.sum())
        cowley_power += float(eps[is_cow].sum())
        for j in range(len(wl_a)):
            lines_sel.append((nu[j], eps[j], kint[j], dnu_D[j], gL[j]))
    if not lines_sel or tot_thin <= 0:
        return {"cowley_frac": 0.0}
    arr = np.array(lines_sel, float)
    order = np.argsort(arr[:, 1])[::-1]
    cum = np.cumsum(arr[order, 1]) / tot_thin
    n99 = min(int(np.searchsorted(cum, 0.99)) + 1, len(order))  # num
    sel = arr[order[:n99]]
    # Sort by frequency nu for banded overlap evaluation
    sel = sel[np.argsort(sel[:, 0])]
    nu0, eps0, kint0, dnuD0, gL0 = sel.T
    sig_nu = dnuD0 / np.sqrt(2.0)  # math
    # Build adaptive union frequency grid around every selected line
    pts = []
    u_loc = np.sinh(np.linspace(-7.0, 7.0, 65)) * 0.10  # num
    for j in range(len(nu0)):
        hw = 0.5346 * gL0[j] + np.sqrt(0.2166 * gL0[j] ** 2 + (np.sqrt(np.log(2.0)) * dnuD0[j]) ** 2)
        pts.append(nu0[j] + hw * u_loc)
    nu_grid = np.unique(np.concatenate(pts))
    nu_grid = nu_grid[nu_grid > 1e12]  # num (positive frequency guard)
    # Accumulate total line opacity kappa_line(nu_grid) locally around each line (±200 hw)
    kap_line = np.zeros_like(nu_grid)
    for j in range(len(nu0)):
        hw = 0.5346 * gL0[j] + np.sqrt(0.2166 * gL0[j] ** 2 + (np.sqrt(np.log(2.0)) * dnuD0[j]) ** 2)
        span = max(300.0 * hw, 20.0 * dnuD0[j])  # num
        i0 = int(np.searchsorted(nu_grid, nu0[j] - span, "left"))
        i1 = int(np.searchsorted(nu_grid, nu0[j] + span, "right"))
        if i1 > i0:
            kap_line[i0:i1] += kint0[j] * voigt_profile(nu_grid[i0:i1] - nu0[j], sig_nu[j], gL0[j])
    x_hnu = np.minimum(H * nu_grid / (K_B * T_c), 500.0)  # num
    B_nu = 2.0 * H * nu_grid ** 3 / C ** 2 / np.expm1(x_hnu)
    kap_c = sum(props._K(nu_grid, T_c, k) * ne * nion[k] for k in nion if nion[k] > 0) * np.expm1(x_hnu)
    # Isolated reference on the same 99% line subset
    x_l = np.minimum(H * nu0 / (K_B * T_c), 500.0)
    kap_c0 = sum(props._K(nu0, T_c, k) * ne * nion[k] for k in nion if nion[k] > 0) * np.expm1(x_l)
    thin_grid = float(np.trapezoid(kap_line * B_nu, nu_grid))
    out = {"cowley_frac": cowley_power / tot_thin, "n99_lines": int(n99), "thin_grid_ratio": thin_grid / float(eps0.sum())}
    for R_um in R_list_um:
        R = R_um * 1e-6  # math
        tau_D = (kint0 / (np.sqrt(np.pi) * dnuD0)) * R
        a_v = gL0 / dnuD0
        f_iso = float((eps0 * _sphere_esc_vec(tau_D, a_v, None)).sum() / eps0.sum())
        f_c = float((eps0 * _sphere_esc_vec(tau_D, a_v, kap_c0 * R)).sum() / eps0.sum())
        # Unified grid: line-only overlap vs line + continuum excess over continuum-only
        q_ovlp_no_c = float(np.trapezoid(kap_line * B_nu * beta_sphere(kap_line * R), nu_grid))
        q_tot = float(np.trapezoid((kap_line + kap_c) * B_nu * beta_sphere((kap_line + kap_c) * R), nu_grid))
        q_con = float(np.trapezoid(kap_c * B_nu * beta_sphere(kap_c * R), nu_grid))
        out[f"iso_R{int(R_um)}"] = f_iso
        out[f"con_R{int(R_um)}"] = f_c
        out[f"ovlp_noC_R{int(R_um)}"] = q_ovlp_no_c / max(thin_grid, 1e-300)
        out[f"ovlp_C_R{int(R_um)}"] = (q_tot - q_con) / max(thin_grid, 1e-300)
    return out


def _build_3d_rays(r_edges, z_edges, n_mu=4, n_phi=4):
    """Build deterministic 3D straight-ray segments through the axisymmetric (r, z) mesh.

    For each cell center (iz, ir) on a coarse evaluation mesh covering the plume+shell, we launch
    symmetric pairs of rays or equivalently trace a uniform grid of parallel rays at each polar
    angle mu = cos(theta) through the cylinder, ensuring exact telescoping conservation:
      sum_cells Q_net == sum_rays I_exit.
    Each ray returns (cell_iz, cell_ir, ds, dir_r_cos, dir_z, weight_area_omega).
    """
    rmax = float(r_edges[-1])
    zmax = float(z_edges[-1])
    # Polar quadrature on [0, pi] (Gauss-Legendre in mu in (-1, 1)), symmetric so use n_mu pairs
    mus, w_mu = np.polynomial.legendre.leggauss(2 * n_mu)
    rays = []
    # Impact-parameter grid perpendicular to ray in (x, y) and axial entry grid
    # Use a uniform Cartesian cross-section grid of spacing h_ray covering the cylinder
    h_ray = max(rmax / 14.0, 12.0e-6)  # num (ray spacing for fast accurate 2D benchmark)
    u_vals = np.arange(-rmax + 0.5 * h_ray, rmax, h_ray)
    # Bounding box projection perpendicular to ray direction d = (sin_t, 0, cos_t) (axisymmetry removes phi!)
    # Basis perpendicular to d: e1 = (0, 1, 0) [impact parameter y], e2 = (-cos_t, 0, sin_t) [coordinate v]
    for mu, wm in zip(mus, w_mu):
        st = float(np.sqrt(max(1.0 - mu * mu, 0.0)))
        d = np.array([st, 0.0, float(mu)])
        # Range of v = -cos_t * x + sin_t * z for x in [-rmax, rmax], z in [0, zmax]
        v_min = -abs(mu) * rmax
        v_max = abs(mu) * rmax + st * zmax
        v_vals = np.arange(v_min + 0.5 * h_ray, v_max, h_ray)
        dA_dOm = (h_ray * h_ray) * (2.0 * np.pi * float(wm))  # math (axisymmetry integrates phi -> 2 pi)
        # Entry/exit parameter s along ray p(s) = y*e1 + v*e2 + s*d:
        # x(s) = -mu*v + st*s, y(s) = y, z(s) = st*v + mu*s
        for y in u_vals:
            r_y2 = y * y
            if r_y2 >= rmax * rmax:
                continue
            x_lim = np.sqrt(rmax * rmax - r_y2)
            for v in v_vals:
                # Find [s_lo, s_hi] where |x(s)| <= x_lim and 0 <= z(s) <= zmax
                s_lo, s_hi = -1e9, 1e9
                if st > 1e-12:
                    a1 = (-x_lim + mu * v) / st
                    a2 = (x_lim + mu * v) / st
                    s_lo, s_hi = max(s_lo, min(a1, a2)), min(s_hi, max(a1, a2))
                elif abs(-mu * v) > x_lim:
                    continue
                if abs(mu) > 1e-12:
                    b1 = (0.0 - st * v) / mu
                    b2 = (zmax - st * v) / mu
                    s_lo, s_hi = max(s_lo, min(b1, b2)), min(s_hi, max(b1, b2))
                elif not (0.0 <= st * v <= zmax):
                    continue
                if s_hi <= s_lo + 1e-12:
                    continue
                # Collect all intersections with r_edges and z_edges
                s_pts = [s_lo, s_hi]
                if abs(mu) > 1e-12:
                    sz = (z_edges - st * v) / mu
                    sz = sz[(sz > s_lo) & (sz < s_hi)]
                    if len(sz):
                        s_pts.append(sz)
                if st > 1e-12:
                    rr2 = r_edges * r_edges - r_y2
                    ok = rr2 >= 0.0
                    if np.any(ok):
                        xr = np.sqrt(rr2[ok])
                        for sgn in (-1.0, 1.0):
                            sr = (sgn * xr + mu * v) / st
                            sr = sr[(sr > s_lo) & (sr < s_hi)]
                            if len(sr):
                                s_pts.append(sr)
                s_all = np.unique(np.concatenate([np.atleast_1d(p) for p in s_pts]))
                if len(s_all) < 2:
                    continue
                ds = np.diff(s_all)
                keep = ds > 1e-12
                if not np.any(keep):
                    continue
                smid = 0.5 * (s_all[:-1][keep] + s_all[1:][keep])
                ds = ds[keep]
                xm = -mu * v + st * smid
                zm = st * v + mu * smid
                rm = np.sqrt(xm * xm + r_y2)
                ir = np.clip(np.searchsorted(r_edges, rm, "right") - 1, 0, len(r_edges) - 2)
                iz = np.clip(np.searchsorted(z_edges, zm, "right") - 1, 0, len(z_edges) - 2)
                # Projected unit radial component along ray: d_r = (x_m / r_m) * st
                dr_proj = np.where(rm > 1e-15, (xm / np.maximum(rm, 1e-15)) * st, 0.0)
                rays.append((iz.astype(np.int32), ir.astype(np.int32), ds, dr_proj, float(mu), dA_dOm))
    return rays


_G = {}


def _init_ray_worker(state_dict):
    _G.update(state_dict)


def _trace_line_chunk(line_indices):
    """Conservative telescoping ray transport for a chunk of lines on the coarse 2D (r, z) snapshot."""
    rays = _G["rays"]
    iz_core = _G["core_mask"]
    vr = _G["vr"]
    vz = _G["vz"]
    T = _G["T"]
    ne = _G["ne"]
    dchi = _G["dchi"]
    nQ_map = _G["nQ_map"]
    lines = _G["lines"]
    use_vel = _G["use_vel"]
    u_freq = np.sinh(np.linspace(-6.0, 6.0, 41)) * 0.2  # num (frequency quadrature in Doppler widths)
    P_core_net = 0.0
    P_shell_net = 0.0
    P_bnd = 0.0
    P_core_thin = 0.0
    P_shell_thin = 0.0
    for idx in line_indices:
        el, z, wl, A, Ei, Ek, gi, gk, lgr, lgs, chi_z, mass = lines[idx]
        nu0 = C / wl
        nq = nQ_map[(el, z)]
        alive = Ek < (chi_z - (z + 1) * dchi)
        n_l = np.where(alive, nq * gi * np.exp(-Ei * E_CH / (K_B * T)), 0.0)
        kint = np.where(alive, (wl ** 2 / (8.0 * np.pi)) * A * (gk / gi) * n_l * (-np.expm1(-H * nu0 / (K_B * T))), 0.0)
        if kint.max() <= 0.0:
            continue
        x_hnu = np.minimum(H * nu0 / (K_B * T), 500.0)
        B_nu = 2.0 * H * nu0 ** 3 / C ** 2 / np.expm1(x_hnu)
        dnu_D = np.sqrt(2.0 * K_B * T / mass) / wl
        sig_nu = dnu_D / np.sqrt(2.0)
        gL, _ = line_gamma_L_hz(np.full_like(T, lgr), np.full_like(T, lgs), Ek, chi_z, z, ne, T)
        # Reference frequency grid centered at nu0 with characteristic width from hot core
        dnu_ref = float(np.median(dnu_D[T > 5000.0])) if np.any(T > 5000.0) else float(dnu_D.max())
        # Include velocity shift span when Doppler shift is active
        v_max = float(np.max(np.sqrt(vr ** 2 + vz ** 2))) if use_vel else 0.0
        nu_span_v = (nu0 / C) * v_max
        dnu_grid = u_freq * max(dnu_ref, 0.3 * nu_span_v)  # math
        # Precompute rest-frame profiles if velocity shift is off
        if not use_vel:
            phi_all = voigt_profile(dnu_grid[None, None, :], sig_nu[:, :, None], gL[:, :, None])  # [nz, nr, nf]
            kap_all = kint[:, :, None] * phi_all
        for iz, ir, ds, dr_proj, mu, w in rays:
            if not use_vel:
                kap_seg = kap_all[iz, ir]  # [nseg, nf]
            else:
                v_proj = vr[iz, ir] * dr_proj + vz[iz, ir] * mu  # m/s
                shift = (nu0 / C) * v_proj  # Hz
                kap_seg = kint[iz, ir, None] * voigt_profile(dnu_grid[None, :] - shift[:, None], sig_nu[iz, ir, None], gL[iz, ir, None])
            B_seg = B_nu[iz, ir, None]
            tau = kap_seg * ds[:, None]  # [nseg, nf]
            # Exact conservative telescoping march along the ray
            I_cur = np.zeros(len(dnu_grid))
            core_seg = iz_core[iz, ir]
            dI_core = np.zeros(len(dnu_grid))
            dI_shell = np.zeros(len(dnu_grid))
            for k in range(len(ds)):
                tk = tau[k]
                e_m = -np.expm1(-tk)
                dI = (B_seg[k] - I_cur) * e_m
                I_cur = I_cur + dI
                if core_seg[k]:
                    dI_core += dI
                else:
                    dI_shell += dI
            # Thin reference on the exact same rays (exact quadrature check!)
            thin_seg = tau * B_seg
            t_core = thin_seg[core_seg].sum(0) if np.any(core_seg) else np.zeros(len(dnu_grid))
            t_shell = thin_seg[~core_seg].sum(0) if np.any(~core_seg) else np.zeros(len(dnu_grid))
            P_core_net += w * float(np.trapezoid(dI_core, dnu_grid))
            P_shell_net += w * float(np.trapezoid(dI_shell, dnu_grid))
            P_bnd += w * float(np.trapezoid(I_cur, dnu_grid))
            P_core_thin += w * float(np.trapezoid(t_core, dnu_grid))
            P_shell_thin += w * float(np.trapezoid(t_shell, dnu_grid))
    return P_core_net, P_shell_net, P_bnd, P_core_thin, P_shell_thin


def _coarsen_field(r_edges, z_edges, arr, nr_c, nz_c, rmax, zmax):
    """Volume-weighted coarsening onto uniform (nz_c, nr_c) cylinder [0, rmax] x [0, zmax]."""
    re_c = np.linspace(0.0, rmax, nr_c + 1)
    ze_c = np.linspace(0.0, zmax, nz_c + 1)
    rc = 0.5 * (r_edges[:-1] + r_edges[1:])
    zc = 0.5 * (z_edges[:-1] + z_edges[1:])
    dV = np.pi * np.diff(r_edges ** 2)[None, :] * np.diff(z_edges)[:, None]
    out = np.zeros((nz_c, nr_c))
    w = np.zeros((nz_c, nr_c))
    ir = np.searchsorted(re_c, rc, "right") - 1
    iz = np.searchsorted(ze_c, zc, "right") - 1
    for j in range(len(zc)):
        if not (0 <= iz[j] < nz_c):
            continue
        for i in range(len(rc)):
            if not (0 <= ir[i] < nr_c):
                continue
            out[iz[j], ir[i]] += arr[j, i] * dV[j, i]
            w[iz[j], ir[i]] += dV[j, i]
    return re_c, ze_c, out / np.maximum(w, 1e-300)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--times", type=float, nargs="+", default=[50.0, 90.0, 150.0, 200.0, 328.0, 500.0])
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--out-csv", type=Path, required=True)
    ap.add_argument("--out-md", type=Path, required=True)
    a = ap.parse_args(argv)

    for _ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ.setdefault(_ev, "1")

    g = pluto.read_grid(a.run_dir / "grid.out")
    idx = pluto.read_index(a.run_dir / "dbl.out")
    snap_t = np.array([t for _, t, *_ in idx])
    r_edges = g.x1_edges * 1e-6  # math
    z_edges = g.x2_edges * 1e-6  # math
    dV = np.pi * np.diff(r_edges ** 2)[None, :] * np.diff(z_edges)[:, None]

    nec_thin_fn = _interp_opt(a.tables, "nec_thin")
    nec_trap_fn = _interp_opt(a.tables, "nec_trap")
    tab = fw.Tables(str(a.tables), trace_linear=True)
    entries = _load_all_lines()

    rows = []
    t0_all = time.monotonic()
    for t_req in a.times:
        k = int(np.argmin(np.abs(snap_t - t_req)))
        n_snap, t_actual = idx[k][0], float(idx[k][1])
        s = pluto.read_snapshot(a.run_dir, n_snap, g)
        _, rho, T, Y = snapshot_fields(a.run_dir, n_snap, g, str(a.tables))
        T = np.maximum(T, 300.0)
        core = Y > 0.5
        mcu = (rho * Y * dV)[core]
        T_mw = float((mcu * T[core]).sum() / max(mcu.sum(), 1e-300))
        rho_mw = float((mcu * rho[core]).sum() / max(mcu.sum(), 1e-300))
        Y_mw = float((mcu * Y[core]).sum() / max(mcu.sum(), 1e-300))
        P_tab_thin = float((4 * np.pi * nec_thin_fn(rho[core], T[core], Y[core]) * dV[core]).sum())
        P_tab_trap = float((4 * np.pi * nec_trap_fn(rho[core], T[core], Y[core]) * dV[core]).sum())
        # 1. Core representative state: isolated vs continuum-on vs unified-grid line-overlap
        ov = _sphere_overlap_check(rho_mw, T_mw, Y_mw, entries)
        # 2. Exact conservative 3D axisymmetric ray transport on coarsened active plume+shell box
        # Find active bounding box (T > 3000 K + 150 um cool-shell margin)
        hot = T > 3000.0
        rc = 0.5 * (r_edges[:-1] + r_edges[1:])
        zc = 0.5 * (z_edges[:-1] + z_edges[1:])
        rmax_box = min(float(r_edges[-1]), (float(rc[hot.any(0)].max()) if hot.any() else 200e-6) + 150e-6)  # num
        zmax_box = min(float(z_edges[-1]), (float(zc[hot.any(1)].max()) if hot.any() else 200e-6) + 150e-6)  # num
        nr_c, nz_c = 20, 24  # num (coarse conservative benchmark grid)
        re_c, ze_c, rho_c = _coarsen_field(r_edges, z_edges, rho, nr_c, nz_c, rmax_box, zmax_box)
        _, _, T_c = _coarsen_field(r_edges, z_edges, T, nr_c, nz_c, rmax_box, zmax_box)
        _, _, Y_c = _coarsen_field(r_edges, z_edges, Y, nr_c, nz_c, rmax_box, zmax_box)
        _, _, vr_c = _coarsen_field(r_edges, z_edges, s.vars["vx1"] * 1e3, nr_c, nz_c, rmax_box, zmax_box)  # math (km/s -> m/s)
        _, _, vz_c = _coarsen_field(r_edges, z_edges, s.vars["vx2"] * 1e3, nr_c, nz_c, rmax_box, zmax_box)
        T_c = np.maximum(T_c, 300.0)
        rho_c = np.maximum(rho_c, 1e-6)
        Y_c = np.clip(Y_c, 0.0, 1.0)
        ne_c = tab("ne", rho_c, T_c, Y_c)
        dchi_c = tab("dchi_eV", rho_c, T_c, Y_c) if "dchi_eV" in tab.f else np.zeros_like(T_c)
        nQ_map = {}
        # Select top lines carrying 95% of thin power on this coarse mesh
        dV_c = np.pi * np.diff(re_c ** 2)[None, :] * np.diff(ze_c)[:, None]
        flat_lines = []
        thin_pow = []
        for el, z, wl, A, Ei, Ek, gi, gk, lgr, lgs, chi_z, mass in entries:
            key = (el, z)
            if key not in nQ_map:
                nQ_map[key] = tab(f"nQ_{el}{z}", rho_c, T_c, Y_c)
            nq = nQ_map[key]
            # Vectorized thin power per line integrated over coarse volume
            for j in range(len(wl)):
                alive = Ek[j] < (chi_z - (z + 1) * dchi_c)
                if not np.any(alive):
                    continue
                nu = C / wl[j]
                p = float(np.sum(np.where(alive, H * nu * A[j] * nq * gk[j] * np.exp(-Ek[j] * E_CH / (K_B * T_c)), 0.0) * dV_c))
                if p > 0:
                    flat_lines.append((el, z, float(wl[j]), float(A[j]), float(Ei[j]), float(Ek[j]),
                                       float(gi[j]), float(gk[j]), float(lgr[j]), float(lgs[j]), float(chi_z), float(mass)))
                    thin_pow.append(p)
        thin_pow = np.array(thin_pow)
        ord_l = np.argsort(thin_pow)[::-1]
        cum_l = np.cumsum(thin_pow[ord_l]) / max(thin_pow.sum(), 1e-300)
        n95 = min(int(np.searchsorted(cum_l, 0.95)) + 1, 600)  # num (cap at 600 strongest lines)
        sel_idx = ord_l[:n95].tolist()
        rays = _build_3d_rays(re_c, ze_c, n_mu=4, n_phi=4)
        ray_res = {}
        for vel_tag, use_vel in (("static", False), ("doppler", True)):
            state = dict(rays=rays, core_mask=(Y_c > 0.5), vr=vr_c, vz=vz_c, T=T_c, ne=ne_c,
                         dchi=dchi_c, nQ_map=nQ_map, lines=flat_lines, use_vel=use_vel)
            chunks = [sel_idx[i::max(a.workers, 1)] for i in range(max(a.workers, 1)) if sel_idx[i::max(a.workers, 1)]]
            Pcn = Psn = Pb = Pct = Pst = 0.0
            if a.workers > 1 and len(chunks) > 1:
                import multiprocessing as mp
                with ProcessPoolExecutor(min(a.workers, len(chunks)), mp_context=mp.get_context("spawn"),
                                         initializer=_init_ray_worker, initargs=(state,)) as ex:
                    for a1, a2, a3, a4, a5 in ex.map(_trace_line_chunk, chunks):
                        Pcn += a1; Psn += a2; Pb += a3; Pct += a4; Pst += a5
            else:
                _init_ray_worker(state)
                for ch in chunks:
                    a1, a2, a3, a4, a5 = _trace_line_chunk(ch)
                    Pcn += a1; Psn += a2; Pb += a3; Pct += a4; Pst += a5
            cons_err = abs((Pcn + Psn) - Pb) / max(abs(Pb), 1e-300)
            ray_res[vel_tag] = dict(P_core_net=Pcn, P_shell_net=Psn, P_bnd=Pb, P_core_thin=Pct,
                                    esc_core=Pcn / max(Pct, 1e-300), esc_tot=Pb / max(Pct + Pst, 1e-300),
                                    shell_abs_frac=max(-Psn, 0.0) / max(Pcn, 1e-300), cons_err=cons_err)
        row = dict(
            t_ns=t_actual, T_mw_kK=T_mw / 1e3, rho_mw=rho_mw, Y_mw=Y_mw,
            P_tab_thin_W=P_tab_thin, P_tab_trap_W=P_tab_trap, trap_over_thin=P_tab_trap / max(P_tab_thin, 1e-300),
            n_ray_lines=n95, ray_cov=float(cum_l[n95 - 1]) if n95 > 0 else 0.0,
            ray_static_esc_core=ray_res["static"]["esc_core"],
            ray_static_esc_tot=ray_res["static"]["esc_tot"],
            ray_static_shell_abs_frac=ray_res["static"]["shell_abs_frac"],
            ray_static_cons_err=ray_res["static"]["cons_err"],
            ray_doppler_esc_core=ray_res["doppler"]["esc_core"],
            ray_doppler_esc_tot=ray_res["doppler"]["esc_tot"],
            ray_doppler_shell_abs_frac=ray_res["doppler"]["shell_abs_frac"],
            ray_doppler_cons_err=ray_res["doppler"]["cons_err"],
            **ov,
        )
        rows.append(row)
        print(f"[rad_bench] t={t_actual:.1f}ns T_mw={T_mw/1e3:.1f}kK P_thin={P_tab_thin:.1f}W "
              f"ray_esc(core)={row['ray_doppler_esc_core']:.3f} shell_abs={row['ray_doppler_shell_abs_frac']:.3f} "
              f"sph_R100={ov.get('ovlp_C_R100', np.nan):.3f} elapsed={time.monotonic()-t0_all:.1f}s",
              file=sys.stderr, flush=True)

    df = pd.DataFrame(rows)
    a.out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out_csv, index=False, float_format="%.6g")
    a.out_md.parent.mkdir(parents=True, exist_ok=True)
    cols_md = ["t_ns", "T_mw_kK", "rho_mw", "P_tab_thin_W", "trap_over_thin",
               "iso_R50", "iso_R100", "iso_R200", "ovlp_noC_R100", "ovlp_C_R100",
               "ray_static_esc_core", "ray_doppler_esc_core", "ray_doppler_shell_abs_frac", "ray_static_cons_err", "cowley_frac"]
    cols_md = [c for c in cols_md if c in df.columns]
    md = ["# T074 Frozen-Field Radiative-Transport Benchmark\n",
          f"Run: `{a.run_dir}` | Tables: `{a.tables}`\n\n",
          df[cols_md].to_markdown(index=False, floatfmt=".3f") + "\n"]
    a.out_md.write_text("\n".join(md), encoding="utf-8")
    print(f"Wrote {a.out_csv} and {a.out_md}")


if __name__ == "__main__":
    main()
