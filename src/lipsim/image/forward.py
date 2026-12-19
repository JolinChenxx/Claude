"""Synthetic side-view emission images of an axisymmetric LTE plume (W5, PLAN v3 §3.2 / §8).

Per snapshot (fields on r–z cell centres):
  1. Interpolate tables (pop.bin, eos.bin) at (log10 ρ, log10 T, Y) per cell.
  2. In-band lines (NIST, all species/stages with A in [λ_min, λ_max]): n_u, n_l from n_z/Q_z, Boltzmann.
     Thin: j_l = hc/λ · A n_u / 4π. With self-absorption: Gaussian Doppler profile, κ_l(λ) from
     ∫κ dλ = λ⁴/(8πc) A (g_u/g_l) n_l (1 − e^{−hc/λkT}), source B_λ(T) (LTE), formal solution along each ray.
     Lines carrying 99% of the thin band emission (≤ MAX_RT_LINES) are transferred; the rest are added thin.
  3. Continuum: Kramers–Unsöld κ_c (same model as the 1064 nm absorption) with j_c = κ_c B_λ.
  4. Rays parallel to the image plane normal through concentric shells (exact chord lengths).
No line shift by flow and no Stark broadening in v0 (declared; v1 adds Voigt).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.interpolate import RegularGridInterpolator

from lipsim import params as P
from lipsim.eos.nist_io import read_lines
from lipsim.optics.props import LINE_SPECTRA, NIST, _K

K_B = P.get("k_B")
H = P.get("h")
C = P.get("c")
AMU = P.get("amu")
MASS_AMU = {"Cu": P.get("A_Cu"), **P.get("atomic_weights_air")}
MAX_RT_LINES = 24  # num
NF = 21            # num: frequency points per transferred line (±3.5 Doppler widths at T_REF_W)
T_REF_W = 3.0e4    # num: temperature defining the per-line frequency grid width


@dataclass
class BandLines:
    el: list
    z: np.ndarray
    wl: np.ndarray   # m
    A: np.ndarray
    El: np.ndarray   # eV
    Eu: np.ndarray
    gl: np.ndarray
    gu: np.ndarray
    mass: np.ndarray  # kg


def band_lines(lmin_nm: float, lmax_nm: float) -> BandLines:
    from lipsim.optics import props as _pp
    return _band_lines(lmin_nm, lmax_nm, _pp.LINE_SOURCE)


@lru_cache(maxsize=8)  # num (cache size)
def _band_lines(lmin_nm: float, lmax_nm: float, source: str) -> BandLines:
    from lipsim.optics import props as _pp
    rows = []
    for el, sps in _pp.line_spectra().items():
        for z, sp in enumerate(sps):
            L = _pp.spectrum_lines(el, sp) if source != "nist" else read_lines(NIST / f"{el}_{sp}_lines.tsv")
            sel = (L.wl_nm >= lmin_nm) & (L.wl_nm <= lmax_nm)
            for i in np.where(sel)[0]:
                rows.append((el, z, L.wl_nm[i] * 1e-9, L.A[i], L.Ei[i], L.Ek[i], L.gi[i], L.gk[i]))  # math (nm->m)
    el = [r[0] for r in rows]
    a = np.array([r[1:] for r in rows], float)
    return BandLines(el, a[:, 0].astype(int), a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5], a[:, 6],  # math (column indices)
                     np.array([MASS_AMU[e] * AMU for e in el]))


def planck_lambda(lam, T):
    return 2 * H * C ** 2 / lam ** 5 / np.expm1(H * C / (lam * K_B * T))  # math


class Tables:
    """Trilinear interpolation of log10 fields from LIPTAB01 tables on (log10 ρ, log10 T, Y)."""

    def __init__(self, table_dir, trace_linear=False):
        """trace_linear (P1 polish, PREREG 2026-12-06): interpolate log10 in (ρ, T) at the two bracketing Y nodes and
        LINEARLY in Y. A species absent at a Y node (Cu at Y = 0, air at Y = 1) then goes to zero in proportion to its
        abundance, instead of following the log of the 1e-300 placeholder (1e-140 m^-3 halfway to the first node)."""
        from lipsim.tables.build import read_bin
        ax, pop = read_bin(f"{table_dir}/pop.bin")
        _, eos = read_bin(f"{table_dir}/eos.bin")
        self.axes = (ax["log10_rho"], ax["log10_T"], ax["Y_cu"])
        self.trace_linear = bool(trace_linear)
        self.f = {}
        fields = {**pop, "ne": eos["ne"]}
        if "dchi_eV" in eos:
            fields["dchi_eV"] = eos["dchi_eV"]
        self.raw = {}
        for k, v in fields.items():
            self.f[k] = RegularGridInterpolator(self.axes, np.log10(np.maximum(v, 1e-300)),  # num (log floor)
                                                bounds_error=False, fill_value=None)
            if self.trace_linear:
                self.raw[k] = [RegularGridInterpolator(self.axes[:2], np.log10(np.maximum(v[:, :, j], 1e-300)),  # num (log floor)
                                                       bounds_error=False, fill_value=None) for j in range(v.shape[2])]

    def with_cap(self, cap_dir, t_dyn_s):
        """v2n ionization-lag bracket (PREREG 2026-11-29): where Cu III -> IV collisional ionization (Lotz, registry
        lotz_a_cu, IP_Cu_III, q = 9) cannot complete within t_dyn (n_e S t_dyn < 1, LTE n_e), use the populations of the
        charge-capped tables; elsewhere keep LTE."""
        self.cap = Tables(cap_dir)
        self.t_dyn = float(t_dyn_s)
        return self

    def _lagging(self, rho, T, Y):
        from scipy.special import exp1
        Tev = T * K_B / P.get("e")
        x = P.get("IP_Cu_III") / np.maximum(Tev, 1e-3)  # num (guard)
        S = 6.7e-13 * P.get("lotz_a_cu") * 1e18 * 9 / np.maximum(Tev, 1e-3) ** 1.5 * exp1(x) / x  # math (Lotz Maxwellian, CGS 6.7e-7 cm^3/s -> m^3/s; a in 1e-14 cm^2 eV^2; q = 9 3d electrons)
        return self._call(self.f, "ne", rho, T, Y) * S * self.t_dyn < 1.0

    def _call(self, f, name, rho, T, Y):
        pts = np.stack([np.log10(rho), np.log10(T), Y], -1)
        lo = [a[0] for a in self.axes]
        hi = [a[-1] for a in self.axes]
        pts = np.clip(pts, lo, hi)
        if not (self.trace_linear and f is self.f and name in self.raw):
            return 10.0 ** f[name](pts)
        ya = self.axes[2]
        y = pts[..., 2]
        j = np.clip(np.searchsorted(ya, y, side="right") - 1, 0, len(ya) - 2)
        w = (y - ya[j]) / (ya[j + 1] - ya[j])
        out = np.zeros(y.shape)
        p2 = pts[..., :2]
        for jj in np.unique(j):
            m = j == jj
            a = 10.0 ** self.raw[name][jj](p2[m])
            b = 10.0 ** self.raw[name][jj + 1](p2[m])
            a = np.where(a <= 1e-299, 0.0, a)  # num (placeholder of an absent species is zero)
            b = np.where(b <= 1e-299, 0.0, b)  # num
            out[m] = (1.0 - w[m]) * a + w[m] * b
        return out

    def ion_charges(self):
        return sorted(int(k[6:]) for k in self.f if k.startswith("nion_z"))  # num (len("nion_z"))

    def __call__(self, name, rho, T, Y):
        v = self._call(self.f, name, rho, T, Y)
        cap = getattr(self, "cap", None)
        if cap is None:
            return v
        c = cap._call(cap.f, name, rho, T, Y) if name in cap.f else np.zeros_like(v)
        return np.where(self._lagging(rho, T, Y), c, v)


def chord_matrix(r_edges: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Half-chord length ds[x, i] of the ray at impact parameter |x| inside shell i (r_edges[i]..r_edges[i+1])."""
    xa = np.abs(x)[:, None]
    ro = r_edges[None, 1:]
    ri = r_edges[None, :-1]
    so = np.sqrt(np.clip(ro ** 2 - xa ** 2, 0, None))
    si = np.sqrt(np.clip(ri ** 2 - xa ** 2, 0, None))
    return so - si


def _formal(kap: np.ndarray, S: np.ndarray, ds: np.ndarray) -> np.ndarray:
    """Emergent intensity along rays crossing the shells twice (far half then near half).
    kap, S: [nr, nf]; ds: [nx, nr]. Returns [nx, nf]."""
    tau = ds[:, :, None] * kap[None]                     # [nx, nr, nf]
    # One forward prefix sum gives all three path depths: shells inside segment i,
    # the total half-chord, and shells outside segment i. The old form used a second
    # reverse cumsum and allocated an unused 3-D array; those costs repeat per row/chunk.
    prefix = np.cumsum(tau, axis=1)
    cum_in = prefix - tau                              # sum_{j<i}
    tot_half = prefix[:, -1:]                          # sum over all shells (one half)
    # sum_{j>i} as a shifted reverse cumulative sum (astra 1209-A: tot_half - prefix cancels catastrophically after a
    # very opaque inner shell and can erase the foreground depth of an outer emitting shell)
    rev = np.cumsum(tau[:, ::-1], axis=1)[:, ::-1]     # sum_{j>=i}
    beyond_near = np.concatenate([rev[:, 1:], np.zeros_like(rev[:, :1])], axis=1)
    contrib = S[None] * (-np.expm1(-tau))
    I_near = (contrib * np.exp(-beyond_near)).sum(1)
    I_far = (contrib * np.exp(-(tot_half + cum_in))).sum(1)
    return I_near + I_far


NF_V = 161         # num: frequency points for Stark-broadened (Voigt) lines
WING_HWHM = 25.0   # num: Voigt grid half-span in Lorentz HWHM (wings beyond hold < 3% of the area)


STARK_MATCH = "strict"   # astra 1210-G: "strict" = Cu I only, |dλ| <= 5 pm (exactly the 3 registry transitions);
                         # "legacy" = nearest registry wavelength within 0.05 nm for any species (pre-1210-G images)


def stark_fwhm_m(lam0: float, ne: np.ndarray, el: str | None = None, z: int | None = None) -> np.ndarray:
    """Lorentzian Stark FWHM [m] for the registry Cu I lines (linear in ne), zeros for all other lines."""
    st = P.get("stark_cu1_lines")
    wl = np.asarray(st["wl_nm"]) * 1e-9  # math (nm -> m)
    k = int(np.argmin(np.abs(wl - lam0)))
    if STARK_MATCH == "strict":
        if el != "Cu" or z is None or int(z) != 0 or abs(wl[k] - lam0) > 0.005e-9:  # num (transition identity)
            return np.zeros_like(ne)
    elif abs(wl[k] - lam0) > 0.05e-9:  # num (legacy line identification tolerance)
        return np.zeros_like(ne)
    return st["w_fwhm_pm"][k] * 1e-12 * ne / st["ne_ref_m3"]  # math (pm -> m)


SINH_DU = 0.15     # num: step in u of the per-line grid lam0 + a sinh(u) (v3); centre spacing 0.15 a = 0.3 HWHM_min
RT_MIN = 1e-4      # num: lines below this fraction of the row's thin band power are dropped (v3; bounded, negligible)
REL_CUT = 1e-6     # num: cells below this fraction of the row maximum (emissivity and opacity) do not set HWHM_min


def voigt_hwhm(sig, gam):
    """Voigt HWHM from the Gaussian σ and Lorentz HWHM γ (Olivero & Longbothum 1977, 0.02% accuracy)."""
    fG = 2 * np.sqrt(2 * np.log(2)) * sig  # math
    fL = 2 * gam
    return 0.5 * (0.5346 * fL + np.sqrt(0.2166 * fL ** 2 + fG ** 2))  # math


def line_grid(lam0, lmin, lmax, hw_min, du=None):
    """v3 wavelength nodes for one line, restricted to the filter band [lmin, lmax]: lam0 + a sinh(u), u uniform,
    a = 2 HWHM_min (centre spacing 0.3 HWHM of the narrowest relevant profile), endpoints exactly at the band edges.
    Resolves every cell's profile near line centre and reaches the band edges in O(log) points."""
    du = SINH_DU if du is None else du
    a = 2.0 * max(hw_min, 1e-16)  # num (guard)
    ul = np.arcsinh(max(lam0 - lmin, 0.0) / a)
    uh = np.arcsinh(max(lmax - lam0, 0.0) / a)
    nl, nh = max(int(np.ceil(ul / du)), 1), max(int(np.ceil(uh / du)), 1)
    u = np.concatenate([np.linspace(-ul, 0.0, nl + 1), np.linspace(0.0, uh, nh + 1)[1:]])
    g = lam0 + a * np.sinh(u)
    g[0], g[-1] = max(lmin, min(g[0], lam0)), min(lmax, max(g[-1], lam0))
    return g


def band_image(r_edges, z_c, rho, T, Y, tables: Tables, filt, x, self_absorption=True, stark=False, components="all",
               lower_ub=None, spectral="v2"):
    """Band-integrated radiance [W/m^2/sr] on (z_c rows) × (x columns) for one snapshot.
    rho, T, Y: [nz, nr] on shells r_edges; filt = (centre_nm, halfwidth_nm), rectangular transmission.
    components: "all" (default), or "continuum" / "lines" for a diagnostic split. Each part is transferred on
    its own, so lines are not absorbed by the continuum and vice versa; the split is not additive under self-absorption.
    lower_ub: None (default, LTE) or an iterable of (element, charge), e.g. [("Cu", 0)]. E6 Phase A bound
    (PREREG 2026-12-05): for those spectra's lines with E_l > 0 the lower-level population is set to its T -> inf
    statistical-weight limit n_l = g_l n/Q (upper level LTE); kappa and the source function follow from n_l, n_u, and
    these lines are always transferred exactly. Diagnostic bound only."""
    if components not in ("all", "continuum", "lines"):
        raise ValueError(components)
    if spectral not in ("v2", "v3"):
        raise ValueError(spectral)
    if spectral == "v3":
        return _band_image_v3(r_edges, rho, T, Y, tables, filt, x, self_absorption, stark, components, lower_ub)
    lmin, lmax = (filt[0] - filt[1]), (filt[0] + filt[1])
    bl = band_lines(float(lmin), float(lmax))
    ub_set = set() if lower_ub is None else {(str(e), int(z)) for e, z in lower_ub}
    ub_lines = [i for i in range(len(bl.wl)) if (bl.el[i], int(bl.z[i])) in ub_set and bl.El[i] > 0]
    ds = chord_matrix(r_edges, x)                        # [nx, nr]
    lam_c = filt[0] * 1e-9                               # math (nm -> m)
    width = 2 * filt[1] * 1e-9                           # math
    nz, nr = T.shape
    img = np.zeros((nz, len(x)))
    nQ = {}
    for el, z in sorted(set(zip(bl.el, bl.z.tolist()))):
        nQ[(el, int(z))] = tables(f"nQ_{el}{int(z)}", rho, T, Y)
    ne = tables("ne", rho, T, Y)
    zs = tables.ion_charges()                            # every nion_z<k> in the tables (old tables: 1..3)
    nion = {k: tables(f"nion_z{k}", rho, T, Y) for k in zs}
    kT = K_B * T
    # continuum at band centre (slowly varying across ≤ 40 nm)
    nu_c = C / lam_c
    kc = sum(_K(nu_c, T, k) * ne * nion[k] for k in zs) * np.expm1(H * nu_c / kT)   # [nz, nr]
    Bc = planck_lambda(lam_c, T)
    # thin line emissivities
    jl = np.zeros((len(bl.wl),) + T.shape)
    for i in range(len(bl.wl)):
        nq = nQ[(bl.el[i], bl.z[i])]
        jl[i] = H * C / bl.wl[i] * bl.A[i] * nq * bl.gu[i] * np.exp(-bl.Eu[i] * P.get("e") / kT) / (4 * np.pi)  # math
    for iz in range(nz):
        # continuum (absorbing), integrated over the band width
        I_c = _formal(kc[iz][:, None], Bc[iz][:, None], ds)[:, 0] * width
        if not self_absorption:
            I_c = 2 * (ds * (kc[iz] * Bc[iz])[None]).sum(1) * width
        # lines
        thin_cols = 2 * ds @ jl[:, iz, :].T              # [nx, nlines]
        tot = thin_cols.sum(0)
        if self_absorption and tot.sum() > 0:
            order = np.argsort(tot)[::-1]
            cum = np.cumsum(tot[order]) / tot.sum()
            k = min(int(np.searchsorted(cum, 0.99)) + 1, MAX_RT_LINES)  # num (fraction of thin band emission transferred exactly)
            rt = order[:k]
            if ub_lines:
                rt = np.concatenate([rt, [i for i in ub_lines if i not in set(rt.tolist())]]).astype(int)
            I_l = thin_cols.sum(1) - thin_cols[:, rt].sum(1)
            for i in rt:
                lam0 = bl.wl[i]
                dl_ref = lam0 * np.sqrt(8 * K_B * T_REF_W * np.log(2) / (bl.mass[i] * C ** 2))  # math
                Ti = T[iz]
                sig = lam0 * np.sqrt(K_B * Ti / (bl.mass[i] * C ** 2))                    # Gaussian σ_λ
                gam = 0.5 * stark_fwhm_m(lam0, ne[iz], bl.el[i], int(bl.z[i])) if stark else np.zeros_like(Ti)  # math (Lorentz HWHM)
                if gam.max() > 0.1 * sig.min():  # num (Voigt needed)
                    from scipy.special import voigt_profile
                    half = 3.5 * dl_ref / (2 * np.sqrt(2 * np.log(2))) + WING_HWHM * gam.max()  # math
                    lg = lam0 + np.linspace(-1.0, 1.0, NF_V) * half  # math
                    phi = voigt_profile(lg[None] - lam0, sig[:, None], gam[:, None])
                else:
                    lg = lam0 + np.linspace(-3.5, 3.5, NF) * dl_ref / (2 * np.sqrt(2 * np.log(2)))  # math
                    phi = np.exp(-0.5 * ((lg[None] - lam0) / sig[:, None]) ** 2) / (np.sqrt(2 * np.pi) * sig[:, None])  # math
                nq = nQ[(bl.el[i], bl.z[i])][iz]
                if i in ub_lines:
                    # E6 Phase A bound: n_l = g_l n/Q; n_u LTE; n_l g_u / (n_u g_l) = exp(E_u / kT)
                    n_l = nq * bl.gl[i]
                    xu = np.minimum(bl.Eu[i] * P.get("e") / kT[iz], 700.0)  # num (overflow guard)
                    kint = lam0 ** 4 / (8 * np.pi * C) * bl.A[i] * bl.gu[i] / bl.gl[i] * n_l * (-np.expm1(-xu))  # math
                    S = (2 * H * C ** 2 / lam0 ** 5 / np.expm1(xu))[:, None] * np.ones_like(phi)  # math
                else:
                    n_l = nq * bl.gl[i] * np.exp(-bl.El[i] * P.get("e") / kT[iz])
                    kint = lam0 ** 4 / (8 * np.pi * C) * bl.A[i] * bl.gu[i] / bl.gl[i] * n_l * (-np.expm1(-H * C / (lam0 * kT[iz])))  # math
                    S = planck_lambda(lam0, Ti)[:, None] * np.ones_like(phi)
                kap = kint[:, None] * phi
                Iv = _formal(kap, S, ds)                  # [nx, nf] per unit wavelength
                I_l += np.trapezoid(Iv, lg, axis=1)
        else:
            I_l = thin_cols.sum(1)
        img[iz] = (I_c if components != "lines" else 0.0) + (I_l if components != "continuum" else 0.0)
    return img


BF_PARENT = False  # probe switch (imaging config numerics.bf_parent); default keeps v3 bit-identical
FCHUNK = 48        # num: wavelength nodes per formal-solution chunk (memory bound only)


def _formal_chunked(kap, S, ds):
    out = np.empty((ds.shape[0], kap.shape[1]))
    for k0 in range(0, kap.shape[1], FCHUNK):
        out[:, k0:k0 + FCHUNK] = _formal(kap[:, k0:k0 + FCHUNK], S[:, k0:k0 + FCHUNK], ds)
    return out


def _band_image_v3(r_edges, rho, T, Y, tables, filt, x, self_absorption, stark, components, lower_ub):
    """P1 polish spectral treatment (PREREG 2026-12-06, review_1206). Differences from v2:
    (1) per-line wavelength nodes lam0 + a sinh(u) that resolve the narrowest relevant Voigt profile in the row and end
        exactly at the filter edges, so line power outside the rectangular filter is not counted (v2: uniform grid set
        by the row's broadest Stark profile, ±25 HWHM, integrated beyond the band);
    (2) every exactly transferred line is transferred together with the continuum (κ = κ_c + κ_l, LTE source B_λ),
        and only the excess over the continuum-only intensity is added, so lines and continuum absorb each other;
    (3) levels at or above the lowered ionisation limit (E_u ≥ χ_z − (z+1)Δχ, the hydro NEC rule) neither emit nor
        absorb;
    (4) every profile is a Voigt (Gaussian when there is no Stark width).
    (5) every line above RT_MIN of the row's thin band power is transferred exactly; weaker lines are dropped (v2 added
        lines beyond 99% of the thin power thin, which diverges in optically thick rows)."""
    from scipy.special import voigt_profile
    from lipsim.eos import mixture as mx
    lmin, lmax = (filt[0] - filt[1]) * 1e-9, (filt[0] + filt[1]) * 1e-9  # math (nm -> m)
    bl = band_lines(float(filt[0] - filt[1]), float(filt[0] + filt[1]))
    ub_set = set() if lower_ub is None else {(str(e), int(z)) for e, z in lower_ub}
    ub_lines = [i for i in range(len(bl.wl)) if (bl.el[i], int(bl.z[i])) in ub_set and bl.El[i] > 0]
    ub_set_idx = set(ub_lines)
    # Exact axisymmetry: chords depend only on |x|; deduplicate symmetric rays (2x speedup, bit-identical)
    xu, x_inv = np.unique(np.abs(x), return_inverse=True)
    ds = chord_matrix(r_edges, xu)
    lam_c = filt[0] * 1e-9  # math
    width = lmax - lmin
    nz, nr = T.shape
    nxu = len(xu)
    img_u = np.zeros((nz, nxu))
    nQ = {(el, int(z)): tables(f"nQ_{el}{int(z)}", rho, T, Y) for el, z in sorted(set(zip(bl.el, bl.z.tolist())))}
    ne = tables("ne", rho, T, Y)
    dchi = tables("dchi_eV", rho, T, Y) if "dchi_eV" in tables.f else np.zeros_like(T)
    nion = {k: tables(f"nion_z{k}", rho, T, Y) for k in tables.ion_charges()}
    kT = K_B * T
    e = P.get("e")
    nu_c = C / lam_c
    xc = H * nu_c / kT
    if not BF_PARENT:
        kc = sum(_K(nu_c, T, k) * ne * nion[k] for k in nion) * np.expm1(xc)
    else:
        # probe (review_1209 option 2): hydrogenic Kramers-Unsoeld bound-free part weighted by the parent-ion ground
        # fraction g0/Q_z where the tables carry n/Q (Cu II, Cu III, N II, O II, Ar II); other ions keep factor 1
        ff = -np.expm1(-xc)
        bf = np.expm1(xc) - ff
        g0 = {("Cu", 1): 1.0, ("Cu", 2): 6.0, ("N", 1): 1.0, ("O", 1): 4.0, ("Ar", 1): 4.0}  # math (NIST ground J -> 2J+1)
        kc = 0.0
        for k in nion:
            nk = np.maximum(nion[k], 1e-300)  # num (guard)
            covered, weighted = 0.0, 0.0
            for (el, z), g in g0.items():
                if z != k or f"nQ_{el}{z}" not in tables.f:
                    continue
                n_el = tables(f"n_{el}{z}", rho, T, Y)
                covered = covered + n_el
                weighted = weighted + g * tables(f"nQ_{el}{z}", rho, T, Y)
            fac = np.clip((weighted + np.maximum(nk - covered, 0.0)) / nk, 0.0, 1.0)
            kc = kc + _K(nu_c, T, k) * ne * nion[k] * (ff + fac * bf)
    Bc = planck_lambda(lam_c, T)
    jl = np.zeros((len(bl.wl),) + T.shape)
    alive = np.zeros((len(bl.wl),) + T.shape, bool)
    chi = {el: mx.species(el).chi_eV for el in set(bl.el)}
    for i in range(len(bl.wl)):
        lim = chi[bl.el[i]][int(bl.z[i])] - (int(bl.z[i]) + 1) * dchi
        alive[i] = bl.Eu[i] < lim
        nq = nQ[(bl.el[i], int(bl.z[i]))]
        jl[i] = np.where(alive[i], H * C / bl.wl[i] * bl.A[i] * nq * bl.gu[i] * np.exp(-bl.Eu[i] * e / kT) / (4 * np.pi), 0.0)  # math
    r_dom = float(r_edges[-1])
    for iz in range(nz):
        kc_row = kc[iz]
        if self_absorption:
            act_c = np.where(kc_row * r_dom > 1e-12)[0]  # num (negligible optical depth floor)
            if len(act_c):
                jc = int(act_c[-1]) + 1
                nc = int(np.searchsorted(xu, r_edges[jc], side="left"))
                I_c = np.zeros(nxu)
                if nc > 0:
                    I_c[:nc] = _formal(kc_row[:jc, None], Bc[iz, :jc, None], ds[:nc, :jc])[:, 0] * width
            else:
                I_c = 2 * (ds * (kc_row * Bc[iz])[None]).sum(1) * width
        else:
            I_c = 2 * (ds * (kc_row * Bc[iz])[None]).sum(1) * width
        thin_cols = 2 * ds @ jl[:, iz, :].T
        tot = thin_cols.sum(0)
        if not (self_absorption and tot.sum() > 0):
            I_l = thin_cols.sum(1)
        else:
            # every line with emission or opacity in this row is transferred exactly (v2 added the residual lines
            # thin, which diverges in optically thick rows)
            rt = np.array([i for i in range(len(bl.wl)) if tot[i] >= RT_MIN * tot.sum() or i in ub_set_idx], int)
            I_l = np.zeros(nxu)
            Ti = T[iz]
            kc_act = (kc_row * r_dom) > 1e-12  # num
            for i in rt:
                lam0 = bl.wl[i]
                if not (lmin <= lam0 <= lmax):
                    continue
                sig = lam0 * np.sqrt(K_B * Ti / (bl.mass[i] * C ** 2))
                gam = 0.5 * stark_fwhm_m(lam0, ne[iz], bl.el[i], int(bl.z[i])) if stark else np.zeros_like(Ti)  # math
                nq = nQ[(bl.el[i], int(bl.z[i]))][iz]
                if i in ub_set_idx:
                    n_l = nq * bl.gl[i]
                    xu_e = np.minimum(bl.Eu[i] * e / kT[iz], 700.0)  # num
                    kint = lam0 ** 4 / (8 * np.pi * C) * bl.A[i] * bl.gu[i] / bl.gl[i] * n_l * (-np.expm1(-xu_e))  # math
                    S_l = 2 * H * C ** 2 / lam0 ** 5 / np.expm1(xu_e)  # math
                else:
                    n_l = nq * bl.gl[i] * np.exp(-bl.El[i] * e / kT[iz])
                    kint = lam0 ** 4 / (8 * np.pi * C) * bl.A[i] * bl.gu[i] / bl.gl[i] * n_l * (-np.expm1(-H * C / (lam0 * kT[iz])))  # math
                    S_l = planck_lambda(lam0, Ti)
                kint = np.where(alive[i, iz], kint, 0.0)
                if kint.max() <= 0.0:
                    continue
                hw = voigt_hwhm(sig, gam)
                # Trim to outermost radial shell with non-negligible opacity or emission (exact outside)
                jl_row = jl[i, iz]
                jl_max = jl_row.max()
                tau_l_est = kint * r_dom / np.maximum(2.0 * hw, 1e-30)  # num (peak line optical depth bound)
                act = kc_act | (tau_l_est > 1e-12) | (jl_row > 1e-15 * jl_max if jl_max > 0 else False)  # num
                if not act.any():
                    continue
                j_last = int(np.where(act)[0][-1]) + 1
                n_ray = int(np.searchsorted(xu, r_edges[j_last], side="left"))
                if n_ray <= 0:
                    continue
                # Fast exact optically-thin shortcut when total optical depth < 1e-8 and wings sit inside filter band
                tau_bound = float((kc_row[:j_last] + kint[:j_last] / np.maximum(2.0 * hw[:j_last], 1e-30)).max() * (2.0 * r_edges[j_last]))  # num
                hw_max = float(hw[:j_last].max())
                if (i not in ub_set_idx) and tau_bound < 1e-8 and min(lam0 - lmin, lmax - lam0) > 1e3 * hw_max:  # num
                    I_l[:n_ray] += thin_cols[:n_ray, i]
                    continue
                rel = (jl_row[:j_last] >= REL_CUT * jl_max) | (kint[:j_last] >= REL_CUT * kint[:j_last].max())
                lg = line_grid(lam0, lmin, lmax, hw[:j_last][rel].min())
                phi = voigt_profile(lg[None] - lam0, sig[:j_last, None], gam[:j_last, None])
                Bl = planck_lambda(lam0, Ti[:j_last])
                kl = kint[:j_last, None] * phi
                kc_s = kc_row[:j_last, None]
                kap = kc_s + kl
                Seff = np.where(kap > 0, (kc_s * Bl[:, None] + kl * S_l[:j_last, None]) / np.where(kap > 0, kap, 1.0), 0.0)
                ds_s = ds[:n_ray, :j_last]
                I_tot = _formal_chunked(kap, Seff, ds_s)
                I_cont = _formal(kc_s, Bl[:, None], ds_s)[:, 0]
                I_l[:n_ray] += np.trapezoid(I_tot - I_cont[:, None], lg, axis=1)
        img_u[iz] = (I_c if components != "lines" else 0.0) + (I_l if components != "continuum" else 0.0)
    return img_u[:, x_inv]
