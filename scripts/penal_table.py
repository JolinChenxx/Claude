"""lip_tables/penal.bin for pluto/lip/lip_penal.c from above-face VOF liquid (docs/PENAL_COUPLING.md).

python scripts/penal_table.py VOF_DIR --grid grid.out --crater crater.txt --out penal.bin [--stride 1] [--eta 2.5e-4]

Input per frame, first that exists:
  liqcells_NNNN.bin  all liquid leaf cells above the face, connected and detached (crown.c with CROWN_POOLGEOM=3):
                     int32 n, n x float32 {z, r, Delta, f, u_z, u_r} (um, m/s). The only input fit for a production table.
  facets_NNNN.dat + pieces_NNNN.dat   geometry check only: closed regions from the PLIC segments, one mean velocity
                     per piece (no velocity field inside the crown).
Frames must be uniform in time and start at the first above-face liquid or earlier. Exit code 1 if volume (against
crown.log V_up) or momentum (against the input) is off by more than 2 % in a frame with V_up > 10 um^3."""
import argparse, struct, sys
from pathlib import Path
import numpy as np

H = 0.125                                                       # um, L12 leaf

def read_grid(path):
    out, L = [], [l for l in open(path) if not l.startswith("#")]; i = 0
    for _ in range(2):
        n = int(L[i]); q = np.array([l.split() for l in L[i + 1:i + 1 + n]], float); i += n + 1
        out.append(np.append(q[:, 1], q[-1, 2]))
    return out                                                  # r and z edges

def overlap(lo, hi, edge):
    """sparse overlap lengths of intervals with grid cells: (interval, cell, a, b)"""
    i0 = np.searchsorted(edge, lo, "right") - 1; i1 = np.searchsorted(edge, hi, "left"); n = np.maximum(i1 - i0, 0)
    k = np.repeat(np.arange(len(lo)), n); c = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + i0[k]
    ok = (c >= 0) & (c < len(edge) - 1); k, c = k[ok], c[ok]
    return k, c, np.maximum(lo[k], edge[c]), np.minimum(hi[k], edge[c + 1])

def deposit(c, D, rE, zE):
    """r-weighted overlap of cells {z r Delta f uz ur} cut at z_V = 0 and shifted by D -> volume, V u_z, V u_r on [nz, nr]"""
    z, r, d, f = c[:, :4].T; S = np.zeros((3, (len(zE) - 1) * (len(rE) - 1)))
    lo, hi = np.maximum(z - d / 2, 0), z + d / 2
    kz, jz, a, b = overlap(lo + D, hi + D, zE); order = np.argsort(kz, kind="stable"); kz, jz, lz = kz[order], jz[order], (b - a)[order]
    kr, ir, a, b = overlap(np.maximum(r - d / 2, 0), r + d / 2, rE); ar = np.pi * (b * b - a * a)
    nz = np.bincount(kz, minlength=len(z)); st = np.cumsum(nz) - nz; n = nz[kr]
    q = np.repeat(np.arange(len(kr)), n); p = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + st[kr[q]]
    v = f[kr[q]] * lz[p] * ar[q]; cell = jz[p] * (len(rE) - 1) + ir[q]
    for m, w in enumerate((1., c[kr[q], 4], c[kr[q], 5])): S[m] = np.bincount(cell, v * w, S.shape[1])
    return S

def side_area(z, r, n, a):
    """fraction of the unit-H square centred at (z, r) with n.x < a (n unit normal)"""
    nz, nr = np.abs(n[0]) * H, np.abs(n[1]) * H; s = a - n[0] * z - n[1] * r + .5 * (nz + nr); m1, m2 = min(nz, nr), max(nz, nr)
    if m1 < 1e-9 * H: return np.clip(s / m2, 0, 1)
    g = lambda x: np.clip(x, 0, None) ** 2
    return np.clip((g(s) - g(s - m1) - g(s - m2) + g(s - m1 - m2)) / (2 * m1 * m2), 0, 1)

def from_facets(path, pieces):
    from scipy import ndimage as nd
    x = np.array([l.split() for l in open(path) if l.strip()], float).reshape(-1, 4); s = x[np.hypot(x[:, 0] - x[:, 2], x[:, 1] - x[:, 3]) > 1e-4]
    if not len(s): return np.zeros((0, 6)), 0
    z0 = np.floor(s[:, ::2].min()) - 2; nz = int((np.ceil(s[:, ::2].max()) + 2 - z0) / H); nr = int((np.ceil(s[:, 1::2].max()) + 2) / H)
    cut = np.zeros((nz, nr), bool); part = []
    for a in s:
        mz, mr = .5 * (a[0] + a[2]), .5 * (a[1] + a[3])
        for h in H * 2. ** np.arange(7):                        # leaf size: both ends on the border of the aligned cell
            cz, cr = (np.floor(mz / h) + .5) * h, (np.floor(mr / h) + .5) * h
            if all(abs(max(abs(a[q] - cz), abs(a[q + 1] - cr)) - h / 2) < 2e-3 * H + 2e-5 * abs(a[q]) for q in (0, 2)): break
        else: h = H; cz, cr = (np.floor(mz / h) + .5) * h, (np.floor(mr / h) + .5) * h
        t = np.array([a[2] - a[0], a[3] - a[1]]); n = np.array([-t[1], t[0]]) / np.hypot(*t); b = n @ (mz, mr)
        i, j = round((cz - h / 2 - z0) / H), round((cr - h / 2) / H); m = round(h / H)
        I, J = np.mgrid[max(i, 0):min(i + m, nz), max(j, 0):min(j + m, nr)]
        cut[I, J] = True; part.append((I.ravel(), J.ravel(), n, b, side_area(z0 + (I.ravel() + .5) * H, (J.ravel() + .5) * H, n, b), cz, cr, h))
    # the flat face z = 0 is aligned with the cells and has no facets: label the two sides separately
    k0 = round(-z0 / H); lab, nl = nd.label(~cut[:k0]); up, n2 = nd.label(~cut[k0:]); lab = np.vstack([lab, np.where(up, up + nl, 0)]); nl += n2
    val = np.full(nl + 1, np.nan); val[lab[-1, -1]] = 0; val[lab[0, 0]] = 1   # far gas; frozen or liquid Cu below
    todo, F, unresolved = part, np.zeros((nz, nr)), 0
    near = []
    for I, J, n, b, A, cz, cr, h in part:                      # full cells around the leaf, by side
        i0, i1, j0, j1 = max(I.min() - 1, 0), min(I.max() + 2, nz), max(J.min() - 1, 0), min(J.max() + 2, nr)
        P, Q = np.mgrid[i0:i1, j0:j1]; l = lab[P, Q]; d = n[0] * (z0 + (P + .5) * H) + n[1] * (Q + .5) * H - b
        near.append((l[(l > 0) & (d < -.3 * H)], l[(l > 0) & (d > .3 * H)]))
    for _ in range(50):                                         # liquid and gas alternate across every facet
        vote = np.zeros(nl + 1); m = 0
        for lo, hi in near:
            sc = np.nansum(val[lo] - .5) - np.nansum(val[hi] - .5)
            if sc: np.add.at(vote, lo, np.sign(sc)); np.add.at(vote, hi, -np.sign(sc))
        new = np.isnan(val) & (vote != 0); val[new] = vote[new] > 0
        if not new.any(): break
    F[~cut] = np.nan_to_num(val)[lab[~cut]]
    for (I, J, n, b, A, *_), (lo, hi) in zip(part, near):
        sc = np.nansum(val[lo] - .5) - np.nansum(val[hi] - .5)
        if sc == 0: unresolved += 1; continue
        F[I, J] = A if sc > 0 else 1 - A
    i, j = np.nonzero(F > 0); c = np.stack([z0 + (i + .5) * H, (j + .5) * H, np.full(len(i), H), F[i, j], 0 * i, 0 * i], 1).astype(float)
    L, k = nd.label(F > 1e-3); L = L[i, j]; P = np.atleast_2d(np.loadtxt(pieces)) if pieces.exists() else np.zeros((0, 8))
    for q in range(1, k + 1):
        m = L == q; v = (c[m, 3] * c[m, 1]).sum()
        if len(P): c[m, 4:6] = P[np.argmin(np.hypot(P[:, 2] - (c[m, 0] * c[m, 3] * c[m, 1]).sum() / v, P[:, 3] - (c[m, 1] ** 2 * c[m, 3]).sum() / v) if q != L[np.argmin(c[:, 0])] else -P[:, 7]), 4:6]
    return c[c[:, 0] + H / 2 > 0], unresolved

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("vof", type=Path); ap.add_argument("--grid", required=True); ap.add_argument("--crater", required=True)
    ap.add_argument("--out", type=Path, required=True); ap.add_argument("--stride", type=int, default=1); ap.add_argument("--eta", type=float, default=2.5e-4, help="ns")
    a = ap.parse_args(); rE, zE = read_grid(a.grid); nr, nz = len(rE) - 1, len(zE) - 1
    cr = np.loadtxt(a.crater, comments="#", ndmin=2); D = lambda t: np.interp(t, cr[:, 0], cr[:, 1])
    log = np.loadtxt(a.vof / "crown.log", skiprows=1); cells = True
    fl = sorted(a.vof.glob("liqcells_*.bin")) or sorted(a.vof.glob("facets_*.dat")); cells = fl[0].suffix == ".bin"; fl = fl[::a.stride]
    if not cells: print("GEOMETRY CHECK ONLY: facets carry no velocity field; do not use this table in a production run")
    t = np.array([int(f.stem[-4:]) for f in fl], float); dt = t[1] - t[0]
    if np.ptp(np.diff(t)): raise SystemExit("frames are not uniform in time")
    V = 2 * np.pi * (rE[1:] ** 2 - rE[:-1] ** 2) / 2 * np.diff(zE)[:, None]; bad = 0; off = []
    with open(a.out, "wb") as fp:
        fp.write(b"PENAL001" + struct.pack("<3i3d", len(t), nr, nz, t[0], dt, a.eta))
        for e in (rE, zE): fp.write((.5 * (e[1:] + e[:-1])).astype("<f8").tobytes())
        at = fp.tell(); fp.write(b"\0" * 8 * len(t)); print("t_ns V_table V_log rel | Pz_table rel | alpha_max clipped unresolved")
        for f, q in zip(fl, t):
            un = 0
            if cells: c = np.frombuffer(f.read_bytes()[4:], "<f4").reshape(-1, 6).astype(float)
            else: c, un = from_facets(f, a.vof / f"pieces_{int(q):04d}.dat")
            S = deposit(c, D(q), rE, zE) if len(c) else np.zeros((3, nr * nz)); al = S[0] / V.ravel(); clip = np.clip(al - 1, 0, None) @ V.ravel()
            w = np.divide(S[1:], S[0], out=np.zeros((2, nr * nz)), where=S[0] > 0); al = np.minimum(al, 1)
            keep = np.flatnonzero(al > 1e-6); off.append(fp.tell()); rec = np.zeros(len(keep), [("c", "<i4"), ("a", "<f4"), ("z", "<f4"), ("r", "<f4")])
            rec["c"], rec["a"], rec["r"] = keep, al[keep], (al * w[1])[keep]; rec["z"] = (al * (w[0] + 1e3 * (D(q + .5) - D(q - .5))))[keep]
            fp.write(struct.pack("<i", len(keep))); fp.write(rec.tobytes())
            Vl = np.interp(q, log[:, 0], log[:, 1]); Vt = (rec["a"] * V.ravel()[keep]).sum()
            g = np.maximum(c[:, 1] - c[:, 2] / 2, 0), c[:, 1] + c[:, 2] / 2; dz = np.maximum(c[:, 0] + c[:, 2] / 2 - np.maximum(c[:, 0] - c[:, 2] / 2, 0), 0)
            Pin = (np.pi * (g[1] ** 2 - g[0] ** 2) * dz * c[:, 3] * c[:, 4]).sum(); Pt = ((rec["z"] - rec["a"] * 1e3 * (D(q + .5) - D(q - .5))) * V.ravel()[keep]).sum()
            ev, ep = abs(Vt / Vl - 1) if Vl else 0, abs(Pt / Pin - 1) if Pin else 0; bad += Vl > 10 and (ev > .02 or ep > .02)
            print(f"{q:5.0f} {Vt:9.2f} {Vl:9.2f} {ev:8.4f} | {Pt:11.4g} {ep:8.1e} | {al.max():.3f} {clip:.2g} {un}")
        fp.seek(at); fp.write(np.array(off, "<i8").tobytes())
    print("FAIL" if bad else "PASS", f"{bad} frames beyond 2 %"); return int(bad > 0)

if __name__ == "__main__": sys.exit(main())
