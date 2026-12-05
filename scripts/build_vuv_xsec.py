"""Build the frozen E5 cross-section table data/atomic/vuv/xsec.tsv (PREREG_v0 'E5').

    python scripts/build_vuv_xsec.py

Sources (downloaded 2026-12-05 with the user's approval, kept unmodified under data/atomic/vuv/src/, SHA-256 in
data/atomic/vuv/README.md):
  N2, O2, O : NCAR GLOW data/ephoto_x{n2,o2,o}.dat (master), 10 A bins of Fennelly & Torr (1992, ADNDT 51, 321);
              columns TotIon, TotAbs in Mb. Bin values are kept piecewise constant (two points per bin).
  N, N+, O+, Ar : Verner et al. (1996, ApJ 465, 487) and Verner & Yakovlev (1995, A&AS 109, 125), the fit
              parameters in phfit2.f (version 2, 1996-03-25). The DATA statements are parsed as text and the
              subroutine's formula is re-implemented below; the Fortran is not compiled or run. All shells summed.
              For atoms and ions photo-absorption = photo-ionisation (no bound-bound absorption).
Output: E_eV and sabs_<s>, sion_<s> [m^2] for s in N2 O2 N O Np Op Ar, on 12.0-62.0 eV.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
DIR = REPO / "data/atomic/vuv"
SRC = DIR / "src"
MB = 1e-22                     # m^2
HC_EV_A = 12398.419843320026   # eV * Angstrom
E_LO, E_HI = 12.0, 62.0


def read_glow(path):
    rows = []
    for ln in Path(path).read_text().splitlines()[4:]:
        v = ln.split()
        if len(v) >= 10:
            rows.append([float(v[0]), float(v[1]), float(v[-2]), float(v[-1])])
    return np.array(rows)       # lam_lo, lam_hi [A], TotIon, TotAbs [Mb]


def glow_points(path):
    """Two points per 10 A bin (at its edges, nudged inwards) -> piecewise-constant under interpolation."""
    a = read_glow(path)
    E, si, sa = [], [], []
    for lo, hi, ion, ab in a:
        for lam in (lo + 1e-3, hi - 1e-3):
            E.append(HC_EV_A / lam)
            si.append(ion)
            sa.append(ab)
    o = np.argsort(E)
    return np.array(E)[o], np.array(si)[o] * MB, np.array(sa)[o] * MB


# ---------------------------------------------------------------- Verner phfit2 (data parsed as text)
def parse_phfit2(path):
    txt = Path(path).read_text()
    # join Fortran continuation lines (column 6 non-blank)
    lines = txt.splitlines()
    stm, cur = [], ""
    for ln in lines:
        if ln[:1] in ("c", "C", "*") or not ln.strip():
            continue
        if len(ln) > 5 and ln[5] not in (" ", "0") and ln[:5].strip() == "":
            cur += ln[6:]
        else:
            if cur:
                stm.append(cur)
            cur = ln
    stm.append(cur)
    ph1, ph2 = {}, {}
    for s in stm:
        s = s.strip()
        m = re.match(r"DATA\s*\(PH1\(I,\s*(\d+),\s*(\d+),\s*(\d+)\),I=1,6\)\s*/(.*)/", s, re.I)
        if m:
            ph1[tuple(int(m.group(k)) for k in (1, 2, 3))] = [float(v) for v in m.group(4).replace(" ", "").split(",")]
            continue
        m = re.match(r"DATA\s*\(PH2\(I,\s*(\d+),\s*(\d+)\),I=1,7\)\s*/(.*)/", s, re.I)
        if m:
            ph2[(int(m.group(1)), int(m.group(2)))] = [float(v) for v in m.group(3).replace(" ", "").split(",")]
    ninn = re.search(r"DATA\s*\(NINN\(I\),I=1,30\)\s*/(.*?)/", " ".join(stm), re.I).group(1)
    ntot = re.search(r"DATA\s*\(NTOT\(I\),I=1,30\)\s*/(.*?)/", " ".join(stm), re.I).group(1)
    ninn = [int(v) for v in ninn.replace(" ", "").split(",")]
    ntot = [int(v) for v in ntot.replace(" ", "").split(",")]
    return ph1, ph2, ninn, ntot


L_SHELL = (0, 0, 1, 0, 1, 2, 0)


def phfit2(p, nz, ne, shell, e):
    """Partial cross section (Mb) of shell 'shell' (1..7) of ion (nz, ne) at photon energy e (eV): phfit2.f logic."""
    ph1, ph2, ninn, ntot = p
    if (nz, ne, shell) not in ph1:
        return 0.0
    nout = ntot[ne - 1]
    if nz == ne and nz > 18:
        nout = 7
    if nz == ne + 1 and nz in (20, 21, 22, 25, 26):
        nout = 7
    if shell > nout:
        return 0.0
    q1 = ph1[(nz, ne, shell)]
    if e < q1[0]:
        return 0.0
    nint = ninn[ne - 1]
    if nz in (15, 17, 19) or (nz > 20 and nz != 26):
        einn = 0.0
    else:
        einn = 1e30 if ne < 3 else ph1[(nz, ne, nint)][0]
    if nint < shell < nout and e < einn:
        return 0.0
    if shell <= nint or e >= einn:
        p1 = -q1[4]
        y = e / q1[1]
        q = -0.5 * p1 - L_SHELL[shell - 1] - 5.5
        a = q1[2] * ((y - 1.0) ** 2 + q1[5] ** 2)
        b = np.sqrt(y / q1[3]) + 1.0
        return a * y ** q * b ** p1
    q2 = ph2[(nz, ne)]
    p1 = -q2[3]
    q = -0.5 * p1 - 5.5
    x = e / q2[0] - q2[5]
    z = np.sqrt(x * x + q2[6] ** 2)
    a = q2[1] * ((x - 1.0) ** 2 + q2[4] ** 2)
    b = 1.0 + np.sqrt(z / q2[2])
    return a * z ** q * b ** p1


def verner_total(p, nz, ne, E):
    return np.array([sum(phfit2(p, nz, ne, sh, e) for sh in range(1, 8)) for e in E]) * MB


def main():
    E = np.unique(np.concatenate([np.geomspace(E_LO, E_HI, 2001)]))
    cols = {"E_eV": E}
    for s, f in (("N2", "ephoto_xn2.dat"), ("O2", "ephoto_xo2.dat"), ("O", "ephoto_xo.dat")):
        Eg, si, sa = glow_points(SRC / f)
        # piecewise constant: nearest GLOW point on the doubled grid; zero outside the table
        idx = np.clip(np.searchsorted(Eg, E), 1, len(Eg) - 1)
        left = Eg[idx - 1]
        pick = np.where(E - left < Eg[idx] - E, idx - 1, idx)
        inside = (E >= Eg.min()) & (E <= Eg.max())
        cols[f"sabs_{s}"] = np.where(inside, sa[pick], 0.0)
        cols[f"sion_{s}"] = np.where(inside, si[pick], 0.0)
    p = parse_phfit2(SRC / "phfit2.f")
    for s, nz, ne in (("N", 7, 7), ("Np", 7, 6), ("Op", 8, 7), ("Ar", 18, 18)):
        v = verner_total(p, nz, ne, E)
        cols[f"sabs_{s}"] = v
        cols[f"sion_{s}"] = v
    order = ["E_eV"] + [f"{k}_{s}" for s in ("N2", "O2", "N", "O", "Np", "Op", "Ar") for k in ("sabs", "sion")]
    with open(DIR / "xsec.tsv", "w") as fh:
        fh.write("# E5 frozen VUV cross sections [m^2]; built by scripts/build_vuv_xsec.py; sources in data/atomic/vuv/README.md\n")
        fh.write("\t".join(order) + "\n")
        for i in range(len(E)):
            fh.write("\t".join(f"{cols[k][i]:.6e}" for k in order) + "\n")
    # provenance
    lines = ["# data/atomic/vuv: frozen VUV photo-absorption / photo-ionisation cross sections for E5", "",
             "Downloaded 2026-12-05 (user approval in chat). Files under src/ are unmodified; they are read as data only.", "",
             "| file | source | SHA-256 |", "|---|---|---|"]
    srcs = {"ephoto_xn2.dat": "https://raw.githubusercontent.com/NCAR/GLOW/master/data/ephoto_xn2.dat (Fennelly & Torr 1992 bins)",
            "ephoto_xo2.dat": "https://raw.githubusercontent.com/NCAR/GLOW/master/data/ephoto_xo2.dat (Fennelly & Torr 1992 bins)",
            "ephoto_xo.dat": "https://raw.githubusercontent.com/NCAR/GLOW/master/data/ephoto_xo.dat (Fennelly & Torr 1992 bins)",
            "phfit2.f": "https://www.pa.uky.edu/~verner/dima/photo/phfit2.f (Verner et al. 1996; Verner & Yakovlev 1995)"}
    for f, u in srcs.items():
        lines.append(f"| src/{f} | {u} | `{hashlib.sha256((SRC / f).read_bytes()).hexdigest()}` |")
    lines.append(f"| xsec.tsv | built by scripts/build_vuv_xsec.py | `{hashlib.sha256((DIR / 'xsec.tsv').read_bytes()).hexdigest()}` |")
    lines += ["", "Use: N2, O2, O from GLOW (TotAbs for transport, TotIon for ionisation; N2 is pure absorption at 12.7-15.58 eV).",
              "N, N+, O+, Ar from the Verner fits (all shells; absorption = ionisation).",
              "Frozen before the first E5 run: no change after any E5 result (PREREG_v0 'E5')."]
    (DIR / "README.md").write_text("\n".join(lines) + "\n")
    # spot values
    for e in (12.3, 13.0, 14.0, 15.0, 16.0, 20.0, 25.0, 40.0):
        i = int(np.argmin(abs(E - e)))
        print(f"E={E[i]:6.2f} eV  " + "  ".join(f"{s}:{cols['sabs_' + s][i] / MB:6.2f}/{cols['sion_' + s][i] / MB:6.2f}"
                                             for s in ("N2", "O2", "N", "O", "Np", "Op", "Ar")) + "  [Mb abs/ion]")
    # cross-check: Verner O (8,8) against GLOW O
    vo = verner_total(p, 8, 8, np.array([16.0, 20.0, 25.0, 40.0])) / MB
    print("check Verner O I at 16/20/25/40 eV [Mb]:", np.round(vo, 2))


if __name__ == "__main__":
    main()
