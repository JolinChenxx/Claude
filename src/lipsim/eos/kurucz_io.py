"""Reader for Kurucz line lists in gf format (P1 polish Stage C, PREREG 2026-12-06; data/atomic/kurucz/).

Format (Kurucz, http://kurucz.harvard.edu/linelists.html, fixed columns):
  wl[nm] F11.4 | log gf F7.3 | code F6.2 | E1[cm-1] F12.3 | J1 F5.1 | label A10 | E2[cm-1] F12.3 | J2 F5.1 | label ...
Wavelengths are vacuum below 200 nm and air above (the NIST convention used by nist_io). Only the `.pos` files are used:
transitions between observed levels. Energies are converted to eV with hc = 1.23984198e-4 eV cm; the Einstein A of
the upper level from gf: A_ul = 8 π² e² / (m_e c λ²) · gf / g_u (SI), λ the vacuum wavelength from the level energies.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from lipsim import params as P
from lipsim.eos.nist_io import Lines

HC_EV_CM = 1.23984198e-4  # math (h c in eV cm)
KURUCZ = Path(__file__).resolve().parents[3] / "data" / "atomic" / "kurucz"
CODES = {("Cu", 0): "2900", ("Cu", 1): "2901", ("Cu", 2): "2902"}


def _n_air(lam_vac_nm):
    """Refractive index of standard air (Edlén 1966 / Morton 2000 form), σ in µm^-1."""
    s2 = (1e3 / lam_vac_nm) ** 2  # math (nm -> µm^-1)
    return 1.0 + 8.34254e-5 + 2.406147e-2 / (130.0 - s2) + 1.5998e-4 / (38.9 - s2)  # math


def read_gf(path: Path, spectrum: str = "") -> Lines:
    e, me, c, eps0 = P.get("e"), P.get("m_e"), P.get("c"), P.get("eps0")
    rows = []
    for line in Path(path).read_text(encoding="ascii", errors="replace").splitlines():
        if len(line) < 80:  # num (Kurucz gf fixed-format record length)
            continue
        try:
            loggf = float(line[11:18])  # num (Kurucz gf fixed-format columns)
            E1, J1 = abs(float(line[24:36])), float(line[36:41])  # num (Kurucz gf fixed-format columns)
            E2, J2 = abs(float(line[52:64])), float(line[64:69])  # num (Kurucz gf fixed-format columns)
        except ValueError:
            continue
        (El, Jl), (Eu, Ju) = sorted([(E1, J1), (E2, J2)])
        if Eu <= El:
            continue
        try:
            lgrad = float(line[80:86]) if len(line) >= 86 else np.nan  # num (Kurucz log10 Gamma_rad)
            lgstk = float(line[86:92]) if len(line) >= 92 else np.nan  # num (Kurucz log10 Gamma_Stark)
        except ValueError:
            lgrad, lgstk = np.nan, np.nan
        rows.append((El, Jl, Eu, Ju, loggf, lgrad, lgstk))
    a = np.array(rows, float)
    El, Jl, Eu, Ju, loggf, lgrad, lgstk = a.T
    gl, gu = 2 * Jl + 1, 2 * Ju + 1
    lam_vac = 1e7 / (Eu - El)  # math (cm^-1 -> nm)
    lam_m = lam_vac * 1e-9  # math
    # A_ul = 2π e² ν² / (ε0 m_e c³) · gf/g_u  (SI; = 8π² e²/(m_e c λ²) gf/g_u in Gaussian units)
    A = 2 * np.pi * e ** 2 / (eps0 * me * c * lam_m ** 2) * 10.0 ** loggf / gu  # math
    air = lam_vac > 200.0  # math (NIST/Kurucz convention)
    wl = np.where(air, lam_vac / _n_air(lam_vac), lam_vac)
    return Lines(spectrum, wl, air, A, El * HC_EV_CM, Eu * HC_EV_CM, gl, gu, len(a), lgrad, lgstk)


def merge(nist: Lines, kz: Lines, tol_eV: float = 3e-3) -> Lines:  # num (level identification tolerance)
    """NIST lines (A from NIST, preserving Kurucz damping on matched transitions) plus every unmatched Kurucz line."""
    n_nist = len(nist.A)
    nist_grad = np.full(n_nist, np.nan) if nist.log_grad is None else np.array(nist.log_grad, float, copy=True)
    nist_gstk = np.full(n_nist, np.nan) if nist.log_gstark is None else np.array(nist.log_gstark, float, copy=True)
    kz_grad = np.full(len(kz.A), np.nan) if kz.log_grad is None else np.asarray(kz.log_grad, float)
    kz_gstk = np.full(len(kz.A), np.nan) if kz.log_gstark is None else np.asarray(kz.log_gstark, float)
    if n_nist:
        key = np.stack([nist.Ei, nist.Ek], 1)
        keep = []
        for k in range(len(kz.A)):
            d = np.abs(key - [kz.Ei[k], kz.Ek[k]]).max(1)
            m = (d < tol_eV) & (nist.gi == kz.gi[k]) & (nist.gk == kz.gk[k])
            if m.any():
                j = int(np.where(m)[0][np.argmin(d[m])])
                if np.isnan(nist_grad[j]):
                    nist_grad[j] = kz_grad[k]
                if np.isnan(nist_gstk[j]):
                    nist_gstk[j] = kz_gstk[k]
                keep.append(False)
            else:
                keep.append(True)
        keep = np.array(keep, bool)
    else:
        keep = np.ones(len(kz.A), bool)
    cat = lambda a, b: np.concatenate([a, b[keep]])  # noqa: E731
    return Lines(nist.spectrum, cat(nist.wl_nm, kz.wl_nm), cat(nist.in_air, kz.in_air), cat(nist.A, kz.A),
                 cat(nist.Ei, kz.Ei), cat(nist.Ek, kz.Ek), cat(nist.gi, kz.gi), cat(nist.gk, kz.gk),
                 nist.n_total + int(keep.sum()), cat(nist_grad, kz_grad), cat(nist_gstk, kz_gstk))
