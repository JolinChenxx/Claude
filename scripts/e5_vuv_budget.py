"""E5 (PREREG_v0 'E5', declared 2026-12-04, ed22594b): offline VUV photon and ionisation budget on hydro snapshots.

Diagnostic only; nothing here enters a run. Parts (PREREG numbering):
  (i)   photon budget: Monte-Carlo packets, photon energy 12.07-60 eV on fine bins, straight flights through the
        axisymmetric (r, z) analysis grid, continuous absorption (track-length deposition), no scattering, no re-emission.
        Sources: 'ub'  every Cu cell (Y >= 0.5) face that touches air radiates pi B_nu(T_cell) into its hemisphere;
                       Cu cells are opaque (a packet that re-enters Cu is absorbed by Cu).
                 'lte' j_nu = kappa_nu B_nu in Cu cells, kappa_nu = Kramers ff+bf (Unsoeld), the same expression as
                       optics.props / image.forward, with stimulated emission; Cu self-absorption along each flight.
        Air (Y < 0.5) absorbs with sum_s n_s sigma_abs,s(nu); s = N2, O2, N, O, N+, O+, Ar from the frozen table --xsec.
        Cu vapour inside air cells is not counted as an absorber (overstates the VUV reaching air: conservative).
  (ii)  excess electrons per air cell: dDn/dt = S_ph - Dn (2 a3 ne^2 + nu_att) - a_DR f_mol Dn^2, integrated over the
        snapshot sequence (cells are Eulerian, no advection; Dn = 0 at the first snapshot and in Cu cells),
        a3 = 8.75e-39 Te[eV]^-4.5 m^6/s, a_DR = 2e-13 (300 K/Te)^0.5 m^3/s on the molecular-ion share f_mol of the
        photo-ions, nu_att = 2e-42 n_O2 (n_N2 + n_O2) only where T < 1 eV.
        K_eff = 1 + Dn/ne, extra 1064 nm absorption alpha(ne + Dn) - alpha(ne) with the optics.props expression
        (e-ion Kramers with the extra singly charged ions, e-neutral Drude with unchanged neutrals: conservative;
        the Unsoeld bf factor e^x - 1 for the extra electrons only where T >= 1 eV, ff (1 - e^-x) below),
        K_eff reported only where the LTE ne >= 1e20 m^-3,
        tau_extra = column integral over air cells per beam column r <= w (D_beam_high/2). Gate value: max over columns.
        z_abs': the snapshot's own absorbed laser power (uservar qlas) is used to reconstruct the column intensity
        (I_top = q/alpha + absorbed above, at the column's peak cell); the column is re-propagated with alpha and with
        alpha + alpha_extra; z_abs' - z_abs_rec is the static lift.
  (iii) VUV heating map (absorbed photon power, ionisation energy not subtracted: upper bound) and, over 40-100 ns,
        the energy re-deposited in air within 100 um of Cu against the thermal-energy proxy 1.5 (n_heavy + ne) kT V.
  (iv)  --bandsplit: band-b power and height percentiles of Cu lines / air lines / continuum / all, side view with
        self-absorption, each part transferred on its own (not additive), at the requested solver times.

Usage
    python scripts/e5_vuv_budget.py <run_dir> --tables <dir> --xsec data/atomic/vuv/xsec.tsv --out <dir>
            [--tmin 20 --tmax 145] [--sources ub,lte] [--packets 200000] [--dx-um 2.5] [--rmax-um 500 --zmax-um 1000]
            [--alpha3-scale 1.0] [--seed 1]
    python scripts/e5_vuv_budget.py <run_dir> --tables <dir> --bandsplit 108,178 --out <dir>
    python scripts/e5_vuv_budget.py --selftest

Approximations (declared here, also in the card): fields are sampled at analysis-cell centres from the native PLUTO
cells (nearest cell); the target face is the plane z = 0 (crater depth <= 5 um is ignored) and absorbs what reaches it;
emission above 60 eV is not followed; molecules: N2 = (N_tot - N - N+)/2, O2 = (O_tot - O - O+)/2, NO ignored.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

EV = 1.602176634e-19
H = 6.62607015e-34
C = 2.99792458e8
K_B = 1.380649e-23
M_E = 9.1093837015e-31
EPS0 = 8.8541878128e-12
LAMBDA_LAS = 1064e-9
SPECIES = ("N2", "O2", "N", "O", "Np", "Op", "Ar")
MOLECULES = ("N2", "O2")
E_MIN, E_MAX = 12.07, 60.0                      # eV, PREREG grid (O2 threshold) and declared cut
EDGES_FIXED = (12.07, 12.65, 13.62, 14.53, 15.58, 15.76, 18.0, 22.0, 29.60, 35.12, 40.0)  # thresholds kept as bin edges

# PREREG E5 fixed rates (no change after the first result)
A3_COEF = 8.75e-39       # m^6/s * Te[eV]^4.5
ADR_COEF = 2.0e-13       # m^3/s at 300 K
K_ATT = 2.0e-42          # m^6/s
T_ATT_EV = 1.0


# ----------------------------------------------------------------------------------------------- cross sections
class XSec:
    """Frozen table: whitespace columns E_eV, then sabs_<s>, sion_<s> [m^2] for s in SPECIES. Interpolated log-linearly
    in sigma onto the bin centres; zero outside the tabulated range of each column (no extrapolation)."""

    def __init__(self, edges_eV, table: dict):
        self.edges = np.asarray(edges_eV, float)
        self.Ec = np.sqrt(self.edges[1:] * self.edges[:-1])
        self.dE = np.diff(self.edges)
        E = np.asarray(table["E_eV"], float)
        self.sabs, self.sion = {}, {}
        for s in SPECIES:
            for kind, dst in (("sabs", self.sabs), ("sion", self.sion)):
                y = np.asarray(table.get(f"{kind}_{s}", np.zeros_like(E)), float)
                dst[s] = _interp_pos(self.Ec, E, y)
            self.sion[s] = np.minimum(self.sion[s], self.sabs[s])

    @classmethod
    def read(cls, path, nbins=400):  # num: ~5 A bins at 16 eV, finer than the 10 A GLOW bins
        lines = [ln for ln in Path(path).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
        head = lines[0].split()
        data = np.array([[float(v) for v in ln.split()] for ln in lines[1:]])
        table = {h: data[:, i] for i, h in enumerate(head)}
        return cls(make_edges(nbins), table)


def _interp_pos(x, xp, yp):
    o = np.argsort(xp)
    xp, yp = xp[o], yp[o]
    out = np.zeros_like(x)
    pos = yp > 0
    if pos.sum() < 2:
        return out
    inside = (x >= xp[pos].min()) & (x <= xp[pos].max())
    out[inside] = np.exp(np.interp(x[inside], xp[pos], np.log(yp[pos])))
    return out


def make_edges(nbins=120):
    e = np.geomspace(E_MIN, E_MAX, nbins + 1)
    e = np.unique(np.concatenate([e, EDGES_FIXED]))
    return e[(e >= E_MIN) & (e <= E_MAX)]


def planck_nu(nu, T):
    """B_nu [W m^-2 Hz^-1 sr^-1]; T may be an array (broadcast)."""
    x = np.minimum(H * nu / (K_B * np.maximum(T, 1.0)), 700.0)  # num (overflow guard)
    return 2 * H * nu ** 3 / C ** 2 / np.expm1(x)


def kramers_K(nu, T, z):
    """Same as optics.props._K with gaunt 1 (registry gaunt_ff = 1.0)."""
    e2 = EV ** 2 / (4 * np.pi * EPS0)
    return (4.0 / 3.0) * np.sqrt(2 * np.pi / (3 * M_E * K_B * T)) * z ** 2 * e2 ** 3 / (H * C * M_E * nu ** 3)


# ----------------------------------------------------------------------------------------------- composition
class Comp:
    """Fields on the uniform analysis grid [NZ, NR]: T [K], ne, nion {k: n_z=k}, n[s] for SPECIES, n_cu0, cu (bool),
    qlas [W/m^3] (may be zeros)."""

    def __init__(self, dx, T, ne, nion, n, n_cu0, cu, qlas=None):
        self.dx, self.T, self.ne, self.nion, self.n, self.n_cu0, self.cu = dx, T, ne, nion, n, n_cu0, cu
        self.qlas = np.zeros_like(T) if qlas is None else qlas
        NZ, NR = T.shape
        re = np.arange(NR + 1) * dx
        self.rc = 0.5 * (re[1:] + re[:-1])
        self.zc = (np.arange(NZ) + 0.5) * dx
        self.V = (np.pi * np.diff(re ** 2) * dx)[None, :] * np.ones((NZ, 1))


def comp_from_tables(tab, rho, T, Y, qlas, dx):
    from lipsim.eos import mixture as mx
    fa = mx.air_element_fractions()
    m_air_atom = sum(fa[e] * mx.MASS_AMU[e] for e in fa) * mx.AMU
    n_air_atoms = rho * (1.0 - Y) / m_air_atom
    g = lambda k: tab(k, rho, T, Y)  # noqa: E731
    ne = g("ne")
    nion = {k: g(f"nion_z{k}") for k in tab.ion_charges()}
    nN0, nN1, nO0, nO1 = g("n_N0"), g("n_N1"), g("n_O0"), g("n_O1")
    n = {"N": nN0, "O": nO0, "Np": nN1, "Op": nO1, "Ar": g("n_Ar0"),
         "N2": np.maximum(fa["N"] * n_air_atoms - nN0 - nN1, 0.0) / 2,
         "O2": np.maximum(fa["O"] * n_air_atoms - nO0 - nO1, 0.0) / 2}
    return Comp(dx, T, ne, nion, n, g("n_Cu0"), Y >= 0.5, qlas)


# ----------------------------------------------------------------------------------------------- opacities
def air_opacity(comp: Comp, xs: XSec):
    """k_air [nb, NZ, NR] (m^-1), ionising share R, molecular share of ionisations f_mol (same shape)."""
    nb = len(xs.Ec)
    k = np.zeros((nb,) + comp.T.shape)
    ki = np.zeros_like(k)
    km = np.zeros_like(k)
    for s in SPECIES:
        k += xs.sabs[s][:, None, None] * comp.n[s][None]
        ki += xs.sion[s][:, None, None] * comp.n[s][None]
        if s in MOLECULES:
            km += xs.sion[s][:, None, None] * comp.n[s][None]
    R = np.where(k > 0, ki / np.where(k > 0, k, 1.0), 0.0)
    fm = np.where(ki > 0, km / np.where(ki > 0, ki, 1.0), 0.0)
    return k, R, fm


def cu_kappa(comp: Comp, xs: XSec):
    """LTE continuum kappa_nu of the Cu cells [nb, NZ, NR] (zero outside Cu)."""
    nu = xs.Ec * EV / H
    T = np.maximum(comp.T, 300.0)
    out = np.zeros((len(nu),) + T.shape)
    for b, v in enumerate(nu):
        s = sum(kramers_K(v, T, z) * nk for z, nk in comp.nion.items())
        out[b] = s * comp.ne * np.expm1(np.minimum(H * v / (K_B * T), 700.0))
    return np.where(comp.cu[None], out, 0.0)


# ----------------------------------------------------------------------------------------------- sources
def ub_sources(comp: Comp, xs: XSec):
    """Faces of Cu cells adjacent to air. Returns dict of arrays: kind (0 +z, 1 -z, 2 +r, 3 -r), iz, ir, rate[nf, nb]."""
    cu, dx = comp.cu, comp.dx
    NZ, NR = cu.shape
    air = ~cu
    re = np.arange(NR + 1) * dx
    faces = []
    up = cu[:-1] & air[1:]
    for iz, ir in zip(*np.nonzero(up)):
        faces.append((0, iz, ir, np.pi * (re[ir + 1] ** 2 - re[ir] ** 2)))
    dn = cu[1:] & air[:-1]
    for iz, ir in zip(*np.nonzero(dn)):
        faces.append((1, iz + 1, ir, np.pi * (re[ir + 1] ** 2 - re[ir] ** 2)))
    out = cu[:, :-1] & air[:, 1:]
    for iz, ir in zip(*np.nonzero(out)):
        faces.append((2, iz, ir, 2 * np.pi * re[ir + 1] * dx))
    inn = cu[:, 1:] & air[:, :-1]
    for iz, ir in zip(*np.nonzero(inn)):
        faces.append((3, iz, ir + 1, 2 * np.pi * re[ir + 1] * dx))
    if not faces:
        return None
    f = np.array(faces)
    kind, iz, ir, A = f[:, 0].astype(int), f[:, 1].astype(int), f[:, 2].astype(int), f[:, 3]
    nu = xs.Ec * EV / H
    dnu = xs.dE * EV / H
    T = comp.T[iz, ir]
    rate = np.pi * planck_nu(nu[None], T[:, None]) * dnu[None] / (H * nu[None]) * A[:, None]  # photons/s
    return {"kind": kind, "iz": iz, "ir": ir, "rate": rate}


def lte_sources(comp: Comp, xs: XSec, kcu):
    iz, ir = np.nonzero(comp.cu)
    nu = xs.Ec * EV / H
    dnu = xs.dE * EV / H
    T = comp.T[iz, ir]
    j = kcu[:, iz, ir].T * planck_nu(nu[None], T[:, None])                       # W m^-3 Hz^-1 sr^-1
    rate = 4 * np.pi * j * dnu[None] / (H * nu[None]) * comp.V[iz, ir][:, None]  # photons/s
    return {"iz": iz, "ir": ir, "rate": rate}


def _iso(rng, n):
    mu = rng.uniform(-1, 1, n)
    ph = rng.uniform(0, 2 * np.pi, n)
    s = np.sqrt(1 - mu ** 2)
    return s * np.cos(ph), s * np.sin(ph), mu


def _lambert(rng, n):
    """Direction about +e3: returns (a, b, c) with c = cos(theta) Lambertian."""
    c = np.sqrt(rng.uniform(0, 1, n))
    ph = rng.uniform(0, 2 * np.pi, n)
    s = np.sqrt(1 - c ** 2)
    return s * np.cos(ph), s * np.sin(ph), c


def launch(src, mode, comp: Comp, npk, rng):
    """Sample npk packets. Returns x, y, z, ux, uy, uz, bin, w (photons/s per packet), total rate."""
    rate = src["rate"]
    tot = rate.sum()
    p = (rate / tot).ravel()
    idx = rng.choice(p.size, size=npk, p=p)
    ie, b = np.divmod(idx, rate.shape[1])
    dx = comp.dx
    iz, ir = src["iz"][ie], src["ir"][ie]
    eps = 1e-6 * dx
    if mode == "lte":
        r = np.sqrt(rng.uniform((ir * dx) ** 2, ((ir + 1) * dx) ** 2))
        z = (iz + rng.uniform(0, 1, npk)) * dx
        ux, uy, uz = _iso(rng, npk)
        x = r
    else:
        kind = src["kind"][ie]
        a, bb, c = _lambert(rng, npk)
        x = np.empty(npk)
        z = np.empty(npk)
        ux, uy, uz = np.empty(npk), np.empty(npk), np.empty(npk)
        m = kind <= 1                                   # z faces
        r = np.sqrt(rng.uniform((ir * dx) ** 2, ((ir + 1) * dx) ** 2))
        x[m] = r[m]
        sgn = np.where(kind == 0, 1.0, -1.0)
        z[m] = (iz[m] + (kind[m] == 0)) * dx + sgn[m] * eps
        ux[m], uy[m], uz[m] = a[m], bb[m], sgn[m] * c[m]
        m = kind >= 2                                   # r faces
        sgn = np.where(kind == 2, 1.0, -1.0)
        rf = (ir + (kind == 2)) * dx
        x[m] = rf[m] + sgn[m] * eps
        z[m] = (iz[m] + rng.uniform(0, 1, m.sum())) * dx
        ux[m], uy[m], uz[m] = sgn[m] * c[m], a[m], bb[m]
    y = np.zeros(npk)
    w = np.full(npk, tot / npk)
    return x, y, z, ux, uy, uz, b, w, tot


# ----------------------------------------------------------------------------------------------- transport
def transport(comp: Comp, xs: XSec, mode, npk, rng, kair, Rion, fmol, kcu=None, wcut=1e-6, max_steps=100000):
    """Monte-Carlo flights. Returns tallies (photons/s and W per cell) and the closure terms."""
    NZ, NR = comp.T.shape
    dx = comp.dx
    ncell = NZ * NR
    src = ub_sources(comp, xs) if mode == "ub" else lte_sources(comp, xs, kcu)
    zero = {"N_emit": 0.0, "N_air": 0.0, "N_cu": 0.0, "N_face": 0.0, "N_esc": 0.0}
    tal = {k: np.zeros(ncell) for k in ("abs", "ion", "ion_mol", "heat")}
    if src is None or src["rate"].sum() <= 0:
        return tal, zero
    x, y, z, ux, uy, uz, b, w, tot = launch(src, mode, comp, npk, rng)
    w0 = tot / npk
    hnu = xs.Ec * EV
    acc = dict(zero, N_emit=tot)
    cu_flat = comp.cu.ravel()
    kair_f = kair.reshape(len(xs.Ec), -1)
    R_f = Rion.reshape(len(xs.Ec), -1)
    fm_f = fmol.reshape(len(xs.Ec), -1)
    kcu_f = None if kcu is None else kcu.reshape(len(xs.Ec), -1)
    nudge = 1e-6 * dx
    for _ in range(max_steps):
        if x.size == 0:
            break
        r = np.hypot(x, y)
        ir = np.floor(r / dx).astype(int)
        iz = np.floor(z / dx).astype(int)
        face = z < 0
        esc = (ir >= NR) | (iz >= NZ)
        acc["N_face"] += w[face].sum()
        acc["N_esc"] += w[esc & ~face].sum()
        alive = ~(face | esc)
        x, y, z, ux, uy, uz, b, w, r, ir, iz = (v[alive] for v in (x, y, z, ux, uy, uz, b, w, r, ir, iz))
        if x.size == 0:
            break
        c = iz * NR + ir
        incu = cu_flat[c]
        if mode == "ub":
            acc["N_cu"] += w[incu].sum()
            keep = ~incu
            x, y, z, ux, uy, uz, b, w, r, ir, iz, c, incu = (v[keep] for v in (x, y, z, ux, uy, uz, b, w, r, ir, iz, c, incu))
            if x.size == 0:
                break
        # distance to the cell boundary
        a = ux ** 2 + uy ** 2
        bq = x * ux + y * uy
        with np.errstate(divide="ignore", invalid="ignore"):
            Ro = (ir + 1) * dx
            s_out = np.where(a > 1e-30, (-bq + np.sqrt(np.maximum(bq ** 2 - a * (r ** 2 - Ro ** 2), 0.0))) / a, np.inf)
            Ri = ir * dx
            disc = bq ** 2 - a * (r ** 2 - Ri ** 2)
            s_in = np.where((ir > 0) & (bq < 0) & (disc > 0) & (a > 1e-30), (-bq - np.sqrt(np.maximum(disc, 0.0))) / a, np.inf)
            s_z = np.where(uz > 0, ((iz + 1) * dx - z) / uz, np.where(uz < 0, (iz * dx - z) / uz, np.inf))
        s = np.minimum(np.minimum(s_out, s_in), s_z)
        s = np.maximum(s, 0.0)
        if mode == "lte":
            k = np.where(incu, kcu_f[b, c], kair_f[b, c])
        else:
            k = kair_f[b, c]
        f = -np.expm1(-k * s)
        dep = w * f
        w = w - dep
        low = w < wcut * w0                              # retire: the rest is deposited in the current cell
        dep = dep + np.where(low, w, 0.0)
        w = np.where(low, 0.0, w)
        da = np.where(incu, 0.0, dep)
        acc["N_cu"] += dep[incu].sum()
        acc["N_air"] += da.sum()
        tal["abs"] += np.bincount(c, da, ncell)
        di = da * R_f[b, c]
        tal["ion"] += np.bincount(c, di, ncell)
        tal["ion_mol"] += np.bincount(c, di * fm_f[b, c], ncell)
        tal["heat"] += np.bincount(c, da * hnu[b], ncell)
        step = s + nudge
        x, y, z = x + step * ux, y + step * uy, z + step * uz
        keep = ~low
        x, y, z, ux, uy, uz, b, w = (v[keep] for v in (x, y, z, ux, uy, uz, b, w))
    else:
        raise RuntimeError("transport did not finish")
    for k in tal:
        tal[k] = tal[k].reshape(NZ, NR)
    return tal, acc


# ----------------------------------------------------------------------------------------------- electrons
def electron_step(dn, S, comp: Comp, fmol_ion, dt, a3_scale=1.0):
    Tev = np.maximum(comp.T * K_B / EV, 0.01)
    L1 = 2 * a3_scale * A3_COEF * Tev ** -4.5 * comp.ne ** 2
    L1 = L1 + np.where(Tev < T_ATT_EV, K_ATT * comp.n["O2"] * (comp.n["N2"] + comp.n["O2"]), 0.0)
    L2 = ADR_COEF * np.sqrt(300.0 / np.maximum(comp.T, 300.0)) * fmol_ion
    with np.errstate(divide="ignore", invalid="ignore"):
        quad = (-L1 + np.sqrt(L1 ** 2 + 4 * L2 * S)) / (2 * L2)
        lin = S / L1
    ss = np.where(L2 * S > 1e-12 * L1 ** 2, quad, lin)
    ss = np.where((L1 <= 0) & (L2 <= 0), np.nan, ss)
    Leff = L1 + 2 * L2 * np.nan_to_num(ss)
    new = np.where(Leff > 0, np.nan_to_num(ss) + (dn - np.nan_to_num(ss)) * np.exp(-Leff * dt), dn + S * dt)
    return np.where(comp.cu, 0.0, np.maximum(new, 0.0))


def alpha1064(comp: Comp, dne=None, dion1=None):
    """Laser absorption coefficient (m^-1) with the optics.props expression; optional extra electrons and z=1 ions."""
    from lipsim import params as P
    nu = C / LAMBDA_LAS
    T = np.maximum(comp.T, 300.0)
    x = H * nu / (K_B * T)
    ne = comp.ne + (0 if dne is None else dne)
    # LTE (solver) factor e^x - 1 = Kramers ff + Unsoeld bf from LTE-excited levels, with stimulated emission.
    # Where T < 1 eV the extra electrons are photo-electrons in cold gas: no LTE excited levels, ff only (1 - e^-x).
    # Declared 2026-12-05 before any E5 result on real snapshots (synthetic smoke test showed e^45 at 300 K).
    fac = np.where(T * K_B / EV >= 1.0, np.expm1(np.minimum(x, 700.0)), -np.expm1(-x))
    fac_lte = np.expm1(np.minimum(x, 700.0))
    k_ei = 0.0
    for zq, nk in comp.nion.items():
        add = dion1 if (zq == 1 and dion1 is not None) else 0.0
        k_ei = k_ei + kramers_K(nu, T, zq) * (comp.ne * nk * fac_lte + (ne * (nk + add) - comp.ne * nk) * fac)
    v_th = np.sqrt(8 * K_B * T / (np.pi * M_E))
    n_air0 = sum(comp.n[s] for s in ("N", "O", "Ar", "N2", "O2"))
    nu_en = v_th * (comp.n_cu0 * P.get("sigma_en_Cu") + n_air0 * P.get("sigma_en_air"))
    om = 2 * np.pi * nu
    k_en = ne * EV ** 2 * nu_en / (EPS0 * M_E * C * om ** 2) * (-np.expm1(-x)) / x
    return k_ei + k_en


def beam_columns(comp: Comp, w_um):
    return np.nonzero(comp.rc <= w_um * 1e-6)[0]


def tau_extra(comp: Comp, a_extra, w_um):
    cols = beam_columns(comp, w_um)
    air = ~comp.cu
    tau = (np.where(air, a_extra, 0.0) * comp.dx).sum(axis=0)
    wgt = np.exp(-2 * (comp.rc / (w_um * 1e-6)) ** 2) * comp.rc
    return {"tau_axis": float(tau[0]), "tau_max_col": float(tau[cols].max()),
            "tau_beam": float((tau[cols] * wgt[cols]).sum() / wgt[cols].sum())}


def zabs_lift(comp: Comp, a0, a_extra):
    """Reconstruct the downward beam per column from qlas and re-propagate it. Heights in um."""
    q = comp.qlas
    dx = comp.dx
    colsum = q.sum(axis=0)
    cols = np.nonzero(colsum > 1e-6 * colsum.max())[0] if colsum.max() > 0 else []
    if len(cols) == 0:
        return {"z_abs_qlas": np.nan, "z_abs_rec": np.nan, "z_abs_new": np.nan}
    NZ = q.shape[0]
    zc = comp.zc
    Ptot = q * comp.V
    z_q = float((Ptot.sum(axis=1) * zc).sum() / Ptot.sum())
    out_rec = np.zeros_like(q)
    out_new = np.zeros_like(q)
    for j in cols:
        qc = q[:, j]
        above = np.concatenate([np.cumsum(qc[::-1])[::-1][1:], [0.0]]) * dx   # absorbed above each cell (W/m^2)
        ipk = int(np.argmax(qc))
        a = a0[ipk, j]
        if a <= 0:
            continue
        Itop = qc[ipk] / a + above[ipk]
        for alpha, dst in ((a0[:, j], out_rec), (a0[:, j] + a_extra[:, j], out_new)):
            I = Itop
            for i in range(NZ - 1, -1, -1):
                f = -np.expm1(-alpha[i] * dx)
                dst[i, j] = I * f / dx
                I = I * (1 - f)
    def zbar(qq):
        P_ = (qq * comp.V)[:, cols].sum(axis=1)
        return float((P_ * zc).sum() / P_.sum()) * 1e6 if P_.sum() > 0 else np.nan
    return {"z_abs_qlas": z_q * 1e6, "z_abs_rec": zbar(out_rec), "z_abs_new": zbar(out_new)}


# ----------------------------------------------------------------------------------------------- snapshot driver
def analysis_fields(run_dir, n, g, dx_um, rmax_um, zmax_um):
    from lipsim.image.run import snapshot_fields
    from lipsim.io import pluto
    s = pluto.read_snapshot(run_dir, n, g)
    t, rho, T, Y = snapshot_fields(run_dir, n, g)
    q = s.vars.get("qlas")
    NR, NZ = int(round(rmax_um / dx_um)), int(round(zmax_um / dx_um))
    rc = (np.arange(NR) + 0.5) * dx_um
    zc = (np.arange(NZ) + 0.5) * dx_um
    jr = np.clip(np.searchsorted(g.x1_edges, rc) - 1, 0, len(g.x1_edges) - 2)
    jz = np.clip(np.searchsorted(g.x2_edges, zc) - 1, 0, len(g.x2_edges) - 2)
    pick = lambda f: f[np.ix_(jz, jr)]  # noqa: E731
    return t, pick(rho), np.maximum(pick(T), 1.0), np.clip(pick(Y), 0, 1), (pick(q) if q is not None else None)


_W = {}


def _init_worker(xsec, tables, run_dir):
    from lipsim.image.forward import Tables
    from lipsim.io import pluto
    _W["xs"] = XSec.read(xsec)
    _W["tab"] = Tables(str(tables))
    _W["g"] = pluto.read_grid(Path(run_dir) / "grid.out")
    _W["run_dir"] = Path(run_dir)


def _phase1(args):
    """Per snapshot, independent of the others: fields, composition, opacities, MC transport for each source."""
    n, t_ns, dx_um, rmax_um, zmax_um, srcs, packets, seed = args
    xs, tab = _W["xs"], _W["tab"]
    _, rho, T, Y, q = analysis_fields(_W["run_dir"], n, _W["g"], dx_um, rmax_um, zmax_um)
    comp = comp_from_tables(tab, rho, T, Y, q, dx_um * 1e-6)
    kair, Rion, fmol = air_opacity(comp, xs)
    kcu = cu_kappa(comp, xs) if "lte" in srcs else None
    rng = np.random.default_rng([seed, n])
    out = {}
    for m in srcs:
        out[m] = transport(comp, xs, m, packets, rng, kair, Rion, fmol, kcu)
    return n, t_ns, comp, out


def run(a):
    from concurrent.futures import ProcessPoolExecutor
    from lipsim.io import pluto
    from lipsim import params as P
    w_um = 0.5 * P.get("D_beam_high") * 1e6
    a.out.mkdir(parents=True, exist_ok=True)
    snaps = [(n, t) for n, t, _, _ in pluto.read_index(a.run_dir / "dbl.out") if a.tmin - 1e-6 <= t <= a.tmax + 1e-6]
    srcs = a.sources.split(",")
    jobs = [(n, t, a.dx_um, a.rmax_um, a.zmax_um, srcs, a.packets, a.seed) for n, t in snaps]
    if a.workers > 1:
        with ProcessPoolExecutor(max_workers=a.workers, initializer=_init_worker,
                                 initargs=(str(a.xsec), str(a.tables), str(a.run_dir))) as ex:
            res = list(ex.map(_phase1, jobs))
    else:
        _init_worker(str(a.xsec), str(a.tables), str(a.run_dir))
        res = [_phase1(j) for j in jobs]
    res.sort(key=lambda r: r[1])
    rows = {m: [] for m in srcs}
    dn = {m: None for m in srcs}
    maps = {m: {k: [] for k in ("S_ion", "dn", "heat")} for m in srcs}
    t_prev = None
    for n, t_ns, comp, out in res:          # phase 2: sequential in time (electron balance)
        a0 = alpha1064(comp)
        dt = 0.0 if t_prev is None else (t_ns - t_prev) * 1e-9
        for m in srcs:
            tal, acc = out[m]
            S = tal["ion"] / comp.V
            fm = np.where(tal["ion"] > 0, tal["ion_mol"] / np.where(tal["ion"] > 0, tal["ion"], 1), 0.0)
            if dn[m] is None:
                dn[m] = np.zeros_like(S)
            else:
                dn[m] = electron_step(dn[m], S, comp, fm, dt, a.alpha3_scale)
            a1 = alpha1064(comp, dn[m], dn[m])
            ax = np.maximum(a1 - a0, 0.0)
            tau = tau_extra(comp, ax, w_um)
            zl = zabs_lift(comp, a0, ax)
            K = np.where(comp.ne >= 1e20, 1 + dn[m] / np.maximum(comp.ne, 1.0), 1.0)   # K only where LTE ne is meaningful
            near = near_cu(comp, 100e-6)
            heat = tal["heat"]
            row = {"t_ns": t_ns, **acc, "closure": (acc["N_air"] + acc["N_cu"] + acc["N_face"] + acc["N_esc"]) / acc["N_emit"]
                   if acc["N_emit"] > 0 else np.nan, **tau, **zl,
                   "dz_abs_um": zl["z_abs_new"] - zl["z_abs_rec"],
                   "Keff_max_beam": float(np.where(~comp.cu, K, 1)[:, beam_columns(comp, w_um)].max()),
                   "Keff_max_near100": float(np.where(near, K, 1).max()),
                   "dn_max": float(dn[m].max()), "P_heat_W": float(heat.sum()),
                   "P_heat_near100_W": float(heat[near].sum()),
                   "E_th_near100_J": float((1.5 * (sum(comp.n.values()) + comp.ne) * K_B * comp.T * comp.V)[near].sum())}
            rows[m].append(row)
            maps[m]["S_ion"].append(S.astype(np.float32))
            maps[m]["dn"].append(dn[m].astype(np.float32))
            maps[m]["heat"].append((heat / comp.V).astype(np.float32))
            print(f"{m} t={t_ns:7.2f} closure={row['closure']:.6f} tau_max={tau['tau_max_col']:.3e} "
                  f"dz_abs={row['dz_abs_um']:.2f} Keff_near={row['Keff_max_near100']:.4f}", flush=True)
        t_prev = t_ns
    import pandas as pd
    summary = {"declared": "PREREG_v0 E5 (ed22594b)", "run_dir": str(a.run_dir), "packets": a.packets, "dx_um": a.dx_um, "alpha3_scale": a.alpha3_scale,
               "seed": a.seed, "beam_w_um": w_um}
    for m in srcs:
        d = pd.DataFrame(rows[m])
        d.to_csv(a.out / f"e5_{m}.csv", index=False, float_format="%.6g")
        np.savez_compressed(a.out / f"e5_{m}_maps.npz", t_ns=d["t_ns"].to_numpy(), dx_um=a.dx_um,
                            **{k: np.array(v) for k, v in maps[m].items()})
        win = d[(d["t_ns"] >= 40 - 1e-6) & (d["t_ns"] <= 100 + 1e-6)]
        tw = win["t_ns"].to_numpy() * 1e-9
        E_heat = float(np.trapezoid(win["P_heat_near100_W"], tw)) if len(win) > 1 else np.nan
        summary[m] = {"tau_max_40_100": float(win["tau_max_col"].max()), "dz_abs_max_40_100_um": float(win["dz_abs_um"].max()),
                      "Keff_max_near100_40_100": float(win["Keff_max_near100"].max()),
                      "closure_worst": float((d["closure"] - 1).abs().max()),
                      "E_heat_near100_40_100_J": E_heat, "E_th_near100_at_100ns_J": float(win["E_th_near100_J"].iloc[-1]) if len(win) else np.nan}
    summary["gate"] = gate(summary, srcs)
    (a.out / "e5_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


def gate(summary, srcs):
    tau_ub = summary.get("ub", {}).get("tau_max_40_100", np.nan)
    tau_all = max(summary[m]["tau_max_40_100"] for m in srcs)
    dz = max(summary[m]["dz_abs_max_40_100_um"] for m in srcs)
    if tau_all >= 0.2 or dz >= 20.0:
        return "OPEN: declare T066 and show it to the user before it runs"
    if "ub" in srcs and tau_ub < 0.05:
        return "EXCLUDED at physical magnitude"
    return "INCONCLUSIVE: report to the user, nothing runs"


def near_cu(comp: Comp, dist_m):
    from scipy.ndimage import distance_transform_edt
    if not comp.cu.any():
        return np.zeros_like(comp.cu)
    d = distance_transform_edt(~comp.cu) * comp.dx
    return (~comp.cu) & (d <= dist_m)


# ----------------------------------------------------------------------------------------------- (iv) band split
class _Masked:
    def __init__(self, base, keep):
        self.base, self.keep = base, set(keep)

    def ion_charges(self):
        return self.base.ion_charges()

    def __call__(self, name, rho, T, Y):
        if name.startswith("nQ_") and name[3:].rstrip("0123456789") not in self.keep:
            return np.zeros_like(np.asarray(T, float))
        return self.base(name, rho, T, Y)


def bandsplit(a):
    import yaml
    from lipsim import params as P
    from lipsim.image import forward
    from lipsim.image.run import snapshot_fields
    from lipsim.io import pluto
    sc = P.resolve(yaml.safe_load((REPO / "configs/imaging/v2.yaml").read_text()))
    cb, hw = sc["filters"]["b"]
    tab = forward.Tables(str(a.tables))
    g = pluto.read_grid(a.run_dir / "grid.out")
    nr = max(int(np.searchsorted(g.x1_edges, 600.0, "right")) - 1, 1)
    re = g.x1_edges[:nr + 1] * 1e-6
    zc = 0.5 * (g.x2_edges[1:] + g.x2_edges[:-1])
    dz = np.diff(g.x2_edges)
    x = np.linspace(-re[-1], re[-1], 60)
    idx = pluto.read_index(a.run_dir / "dbl.out")
    rows = []
    for tq in (float(v) for v in a.bandsplit.split(",")):
        n, t = min(((n, t) for n, t, _, _ in idx), key=lambda p: abs(p[1] - tq))
        _, rho, T, Y = snapshot_fields(a.run_dir, n, g)
        rho, T, Y = rho[:, :nr], np.maximum(T[:, :nr], 1.0), np.clip(Y[:, :nr], 0, 1)
        for part, tb, comp_ in (("all", tab, "all"), ("continuum", tab, "continuum"),
                                ("Cu_lines", _Masked(tab, {"Cu"}), "lines"), ("air_lines", _Masked(tab, {"N", "O", "Ar"}), "lines")):
            img = forward.band_image(re, zc * 1e-6, rho, T, Y, tb, (cb, hw), x, self_absorption=True, components=comp_)
            wz = img.sum(axis=1) * (x[1] - x[0]) * dz
            cz = np.cumsum(wz)
            pc = {f"z{int(q * 100)}_um": float(np.interp(q * cz[-1], cz, zc)) if cz[-1] > 0 else np.nan for q in (0.1, 0.5, 0.9)}
            rows.append({"t_req_ns": tq, "t_ns": t, "part": part, "P_b": float(wz.sum()), **pc})
    import pandas as pd
    d = pd.DataFrame(rows)
    for tq in d["t_req_ns"].unique():
        m = d["t_req_ns"] == tq
        d.loc[m, "frac_of_all"] = d.loc[m, "P_b"] / float(d.loc[m & (d["part"] == "all"), "P_b"].iloc[0])
    a.out.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.out / "e5_bandsplit.csv", index=False, float_format="%.5g")
    print(d.to_string(index=False))


# ----------------------------------------------------------------------------------------------- self test
def selftest():
    from scipy.special import expn
    rng = np.random.default_rng(7)
    ok = True
    # 1) Lambertian plane source under a uniform absorbing slab: absorbed per area in [z1, z2] = pi I 2 [E3(k z1) - E3(k z2)]
    dx = 2.5e-6
    NZ, NR = 60, 400
    T = np.full((NZ, NR), 300.0)
    T[:2] = 2.5 * EV / K_B
    cu = np.zeros((NZ, NR), bool)
    cu[:2] = True
    nN2 = 2.0e25
    n = {s: np.zeros((NZ, NR)) for s in SPECIES}
    n["N2"][:] = nN2
    ne = np.full((NZ, NR), 1e10)
    comp = Comp(dx, T, ne, {1: np.zeros((NZ, NR))}, n, np.zeros((NZ, NR)), cu)
    E = np.array([10.0, 100.0])
    sig = 2.0e-21                                     # k = 4e4 m^-1, 1/k = 25 um
    xs = XSec(make_edges(40), {"E_eV": E, "sabs_N2": np.full(2, sig), "sion_N2": np.full(2, sig / 2)})
    kair, Rion, fmol = air_opacity(comp, xs)
    tal, acc = transport(comp, xs, "ub", 400000, rng, kair, Rion, fmol)
    clo = (acc["N_air"] + acc["N_cu"] + acc["N_face"] + acc["N_esc"]) / acc["N_emit"]
    print(f"[1] closure {clo:.9f}")
    ok &= abs(clo - 1) < 1e-9
    k = nN2 * sig
    rcol = comp.rc < 0.5 * NR * dx                   # central half, away from the radial edge
    z0 = 2 * dx
    Aarea = (comp.V[0] / dx)[rcol].sum()
    absz = tal["abs"][:, rcol].sum(axis=1) / Aarea    # photons/s/m^2 per row
    emit_area = acc["N_emit"] / (np.pi * (NR * dx) ** 2)
    for z1, z2 in ((0, 10e-6), (10e-6, 50e-6), (50e-6, 100e-6)):
        rows_ = (comp.zc - z0 >= z1) & (comp.zc - z0 < z2)
        mc = absz[rows_].sum()
        an = emit_area * 2 * (expn(3, k * z1) - expn(3, k * z2))
        print(f"[1] slab {z1 * 1e6:5.0f}-{z2 * 1e6:5.0f} um  MC/analytic = {mc / an:.4f}")
        ok &= abs(mc / an - 1) < 0.03
    ion_frac = tal["ion"].sum() / tal["abs"].sum()
    print(f"[1] ionising share {ion_frac:.4f} (expected 0.5)")
    ok &= abs(ion_frac - 0.5) < 1e-9
    # 2) transparent air: everything escapes or returns to the face/Cu, nothing absorbed in air
    xs0 = XSec(make_edges(10), {"E_eV": E})
    k0, R0, f0 = air_opacity(comp, xs0)
    tal0, acc0 = transport(comp, xs0, "ub", 100000, rng, k0, R0, f0)
    print(f"[2] transparent: N_air/N_emit = {acc0['N_air'] / acc0['N_emit']:.2e}")
    ok &= acc0["N_air"] == 0
    # 3) UB emitted rate = pi * int B/hnu dnu * area
    src = ub_sources(comp, xs0)
    area = np.pi * (NR * dx) ** 2
    nu = xs0.Ec * EV / H
    an = (np.pi * planck_nu(nu, 2.5 * EV / K_B) * xs0.dE * EV / H / (H * nu)).sum() * area
    print(f"[3] UB rate / analytic = {src['rate'].sum() / an:.6f}")
    ok &= abs(src["rate"].sum() / an - 1) < 1e-9
    # 4) LTE source from an optically thick Cu block emits ~ UB through its surface (Kirchhoff), closure exact
    comp.nion = {1: np.where(cu, 1e25, 0.0)}
    comp.ne = np.where(cu, 1e25, 1e10)
    kcu = cu_kappa(comp, xs)
    tal4, acc4 = transport(comp, xs, "lte", 400000, rng, kair, Rion, fmol, kcu=kcu)
    clo4 = (acc4["N_air"] + acc4["N_cu"] + acc4["N_face"] + acc4["N_esc"]) / acc4["N_emit"]
    print(f"[4] LTE closure {clo4:.9f}; LTE/UB air absorption = {acc4['N_air'] / acc['N_air']:.3f} (<= 1; this 5 um block is optically thin in the VUV)")
    ok &= abs(clo4 - 1) < 1e-9 and acc4["N_air"] / acc["N_air"] < 1.1
    # 5) electron balance against the analytic linear solution
    S = np.full((NZ, NR), 1e30)
    comp.ne = np.full((NZ, NR), 1e24)
    comp.T = np.full((NZ, NR), 2.0 * EV / K_B)
    dn = electron_step(np.zeros((NZ, NR)), S, comp, np.zeros((NZ, NR)), 1e-9)
    L = 2 * A3_COEF * 2.0 ** -4.5 * 1e48
    an5 = 1e30 / L * (1 - np.exp(-L * 1e-9))
    print(f"[5] dn(1 ns) = {dn[10, 10]:.4e}, analytic S/L (1 - exp(-L t)) = {an5:.4e}")
    ok &= abs(dn[10, 10] / an5 - 1) < 1e-6
    # 6) tau_extra = 0 without extra electrons, positive with
    comp.nion = {1: np.full((NZ, NR), 1e24)}
    a0 = alpha1064(comp)
    t0 = tau_extra(comp, np.maximum(alpha1064(comp, 0 * dn, 0 * dn) - a0, 0), 11.0)
    t1 = tau_extra(comp, np.maximum(alpha1064(comp, dn, dn) - a0, 0), 11.0)
    print(f"[6] tau_extra zero-case {t0['tau_max_col']:.2e}, with dn {t1['tau_max_col']:.3e}")
    ok &= t0["tau_max_col"] == 0 and t1["tau_max_col"] > 0
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path, nargs="?")
    ap.add_argument("--tables", type=Path)
    ap.add_argument("--xsec", type=Path, default=REPO / "data/atomic/vuv/xsec.tsv")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--tmin", type=float, default=20.0)
    ap.add_argument("--tmax", type=float, default=145.0)
    ap.add_argument("--sources", default="ub,lte")
    ap.add_argument("--packets", type=int, default=200000)
    ap.add_argument("--dx-um", type=float, default=2.5)
    ap.add_argument("--rmax-um", type=float, default=500.0)
    ap.add_argument("--zmax-um", type=float, default=1000.0)
    ap.add_argument("--alpha3-scale", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=1, help="processes for the per-snapshot transport (phase 1)")
    ap.add_argument("--bandsplit", default=None, help="comma-separated solver times (ns): part (iv) only")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.bandsplit:
        bandsplit(a)
    else:
        run(a)


if __name__ == "__main__":
    main()
