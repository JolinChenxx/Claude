"""S-v1a wall table: rasterise the VOF pool-connected liquid above the original face onto the it15 PLUTO grid.

    python scripts/poolgeom_wall.py --geom DIR --grid results/T078/it15_setup/grid.out \
        --crater results/T078/it15_setup/lip_tables/crater.txt --t0 0 --t1 800 [--stride 1] --out wall_X.bin [--check crown.log]

PREREG S-v1a amendment A: wall_moving = control ring/crater solid (left to PLUTO, unchanged) U VOF pool-connected
liquid with z_V > 0. Frame: z_P = z_V + D_P(t), where D_P(t) is the control's crater.txt depth. This script writes
only the VOF part.

Preferred input (CROWN_POOLGEOM=2): poolcells_NNNN.bin, rasterised conservatively by sub-square overlap; a cell
is wall when its liquid fraction is >= 0.5, and its wall velocity is the volume-weighted liquid velocity.
Fallback (segments only, diagnostic): a cell is VOF wall when at least half of its NSUB x NSUB sub-points are inside the liquid. Inside
means an odd number of pool-interface crossings on the upward ray in z at fixed r (even-odd rule). The pool liquid
above the face is closed below by the face plane, so unordered segments suffice and overhangs are kept.
Wall velocity: (uz, ur) of the nearest interface-segment midpoint, in m/s.

Output (little endian):
  int32  n_t, nr, nz
  double t0_ns, dt_ns
  then per frame: uint8 mask[nz][nr], float32 wz[nz][nr], float32 wr[nz][nr]
The window holds the first nr radial and nz axial PLUTO cells, starting at cell 0 in both directions.
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path

import numpy as np

NSUB = 4


def read_grid(path):
    lines = [l for l in Path(path).read_text().splitlines() if l.strip() and not l.startswith("#")]
    out, k = [], 0
    for _ in range(2):
        n = int(lines[k].split()[0]); k += 1
        e = np.array([[float(x) for x in lines[k + q].split()[1:3]] for q in range(n)]); k += n
        out.append(e)
    return out  # [r edges (n,2), z edges (n,2)] in um


def crater_depth(path):
    a = np.loadtxt(path)
    return lambda t: float(np.interp(t, a[:, 0], a[:, 1]))


def load_frame(geom, tns):
    f = Path(geom) / f"poolgeom_{tns:04d}.dat"
    a = np.loadtxt(f, comments="#", ndmin=2)
    return a if a.size else np.zeros((0, 6))


def load_cells(geom, tns):
    f = Path(geom) / f"poolcells_{tns:04d}.bin"
    b = f.read_bytes()
    n = np.frombuffer(b[:4], "<i4")[0]
    return np.frombuffer(b[4:4 + 24 * n], "<f4").reshape(n, 6).astype(float)


def raster_cells(c, D, rE, zE, hsub=0.125):
    """Conservative overlap raster of the pool-connected liquid cells above the face (PREFERRED; CROWN_POOLGEOM=2).
    Each VOF cell is split into k x k sub-squares (k = ceil(Delta/hsub)) carrying f * 2 pi r dA. Each sub-square
    with z_V > 0 is deposited into the PLUTO cell that holds its centre. Returns the liquid fraction, the
    volume-weighted wall velocity and the deposited volume."""
    nr, nz = len(rE), len(zE)
    vol = np.zeros((nz, nr)); mz = np.zeros((nz, nr)); mr = np.zeros((nz, nr))
    if len(c) == 0:
        return vol, mz.astype(np.float32), mr.astype(np.float32), 0.0
    redge = np.r_[rE[:, 0], rE[-1, 1]]; zedge = np.r_[zE[:, 0], zE[-1, 1]]
    for k in np.unique(np.ceil(c[:, 2] / hsub - 1e-9).astype(int)):
        sel = np.ceil(c[:, 2] / hsub - 1e-9).astype(int) == k
        cc = c[sel]; d = cc[:, 2] / k
        off = (np.arange(k) + 0.5) / k - 0.5
        zs = (cc[:, 0, None, None] + off[:, None] * cc[:, 2, None, None]).repeat(k, 2)
        rs = (cc[:, 1, None, None] + off[None, :] * cc[:, 2, None, None]).repeat(k, 1)
        w = (cc[:, 3] * 2 * np.pi * d * d)[:, None, None] * np.abs(rs)
        uz = np.broadcast_to(cc[:, 4, None, None], zs.shape); ur = np.broadcast_to(cc[:, 5, None, None], zs.shape)
        zs, rs, w, uz, ur = (a.ravel() for a in (zs, rs, w, uz, ur))
        ok = (zs > 0) & (w > 0)
        zP = zs[ok] + D
        i = np.searchsorted(redge, rs[ok], side="right") - 1; j = np.searchsorted(zedge, zP, side="right") - 1
        inn = (i >= 0) & (i < nr) & (j >= 0) & (j < nz)
        np.add.at(vol, (j[inn], i[inn]), w[ok][inn]); np.add.at(mz, (j[inn], i[inn]), (w[ok] * uz[ok])[inn])
        np.add.at(mr, (j[inn], i[inn]), (w[ok] * ur[ok])[inn])
    dV = (np.pi * (rE[:, 1] ** 2 - rE[:, 0] ** 2))[None, :] * (zE[:, 1] - zE[:, 0])[:, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        wz = np.where(vol > 0, mz / vol, 0.0); wr = np.where(vol > 0, mr / vol, 0.0)
    return vol / dV, wz.astype(np.float32), wr.astype(np.float32), float(vol.sum())


def raster(seg, D, rE, zE):
    """mask, wz, wr on the window cells (nz, nr)."""
    nr, nz = len(rE), len(zE)
    mask = np.zeros((nz, nr), np.uint8); wz = np.zeros((nz, nr), np.float32); wr = np.zeros((nz, nr), np.float32)
    if len(seg) == 0:
        return mask, wz, wr
    z1, r1, z2, r2 = seg[:, 0] + D, seg[:, 1], seg[:, 2] + D, seg[:, 3]          # into the PLUTO frame
    rlo, rhi = np.minimum(r1, r2), np.maximum(r1, r2)
    zmid, rmid = 0.5 * (z1 + z2), 0.5 * (r1 + r2)
    rmax = rhi.max(); zmax = max(z1.max(), z2.max())
    frac = (np.arange(NSUB) + 0.5) / NSUB
    for i in range(nr):
        if rE[i, 0] > rmax:
            break
        for rs in rE[i, 0] + frac * (rE[i, 1] - rE[i, 0]):
            sel = (rlo <= rs) & (rs < rhi) & (rhi > rlo)
            if not sel.any():
                continue
            zi = z1[sel] + (rs - r1[sel]) * (z2[sel] - z1[sel]) / (r2[sel] - r1[sel])
            zi.sort()
            for j in range(nz):
                if zE[j, 0] > zmax:
                    break
                if zE[j, 1] <= D:          # below the original face: the control geometry, not ours
                    continue
                zs = zE[j, 0] + frac * (zE[j, 1] - zE[j, 0])
                zs = zs[zs > D]
                cnt = len(zi) - np.searchsorted(zi, zs, side="right")   # crossings above each sub-point
                mask[j, i] += int(np.sum(cnt % 2 == 1))
    hit = 2 * mask.astype(int) >= NSUB * NSUB
    jj, ii = np.nonzero(hit)
    if len(jj):
        rc = 0.5 * (rE[ii, 0] + rE[ii, 1]); zc = 0.5 * (zE[jj, 0] + zE[jj, 1])
        for q in range(len(jj)):
            k = np.argmin((zmid - zc[q]) ** 2 + (rmid - rc[q]) ** 2)
            wz[jj[q], ii[q]] = seg[k, 4]; wr[jj[q], ii[q]] = seg[k, 5]
    return hit.astype(np.uint8), wz, wr


def preflight(prev, cur, dV):
    """Adjacent-frame check (S-v1a amendment B / astra 1217-B B3): covered/uncovered cells and volume, the largest
    changed component (cells, extent in z and r), and uncovered components with no adjacent persistent gas cell."""
    from scipy import ndimage
    cov = (cur == 1) & (prev == 0); unc = (cur == 0) & (prev == 1)
    out = dict(n_cover=int(cov.sum()), n_uncover=int(unc.sum()), V_cover=float((dV * cov).sum()), V_uncover=float((dV * unc).sum()))
    gas = (prev == 0) & (cur == 0)
    big, ext_z, ext_r, nodon = 0, 0, 0, 0
    for m, isunc in ((cov, False), (unc, True)):
        lab, n = ndimage.label(m)
        for k, sl in enumerate(ndimage.find_objects(lab), start=1):
            sz = int((lab[sl] == k).sum())
            big = max(big, sz); ext_z = max(ext_z, sl[0].stop - sl[0].start); ext_r = max(ext_r, sl[1].stop - sl[1].start)
            if isunc:
                comp = lab == k
                if not (ndimage.binary_dilation(comp) & gas).any():
                    nodon += 1
    out.update(max_component_cells=big, max_extent_z_cells=int(ext_z), max_extent_r_cells=int(ext_r), uncover_no_donor=nodon)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--geom", required=True); ap.add_argument("--grid", required=True); ap.add_argument("--crater", required=True)
    ap.add_argument("--t0", type=int, default=0); ap.add_argument("--t1", type=int, default=800); ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--rmax", type=float, default=150.0); ap.add_argument("--zmax", type=float, default=450.0)
    ap.add_argument("--out", required=True); ap.add_argument("--check", default=None, help="crown.log for the volume check")
    ap.add_argument("--v1", action="store_true", help="legacy v1 header and nearest-segment fallback (diagnostic only)")
    a = ap.parse_args(argv)
    import hashlib, json
    rE, zE = read_grid(a.grid)
    rE = rE[rE[:, 0] < a.rmax]; zE = zE[zE[:, 0] < a.zmax]
    Dp = crater_depth(a.crater)
    times = list(range(a.t0, a.t1 + 1, a.stride))
    log = np.genfromtxt(a.check, names=True) if a.check else None
    dV = (np.pi * (rE[:, 1] ** 2 - rE[:, 0] ** 2))[None, :] * (zE[:, 1] - zE[:, 0])[:, None]   # um^3 per cell
    rc, zc = 0.5 * (rE[:, 0] + rE[:, 1]), 0.5 * (zE[:, 0] + zE[:, 1])
    pre, prev = [], None
    with open(a.out, "wb") as fp:
        if a.v1:
            fp.write(struct.pack("<3i2d", len(times), len(rE), len(zE), float(times[0]), float(a.stride)))
        else:   # v2 (S-v1a amendment B): magic, version, dims, times, cell centres; w_z in the PLUTO frame (+ dD_P/dt)
            fp.write(b"SV1AWAL2"); fp.write(struct.pack("<4i2d", 2, len(times), len(rE), len(zE), float(times[0]), float(a.stride)))
            fp.write(rc.astype("<f8").tobytes()); fp.write(zc.astype("<f8").tobytes())
        for t in times:
            if (Path(a.geom) / f"poolcells_{t:04d}.bin").exists():
                frac, wz, wr, Vdep = raster_cells(load_cells(a.geom, t), Dp(t), rE, zE)
                m = (frac >= 0.5).astype(np.uint8)
            elif a.v1:                    # segment fallback (diagnostic only: PLIC facets are not watertight)
                m, wz, wr = raster(load_frame(a.geom, t), Dp(t), rE, zE); Vdep = np.nan
            else:
                raise SystemExit(f"poolcells_{t:04d}.bin missing: v2 tables are fail closed")
            if not a.v1:
                dDdt = (Dp(t + 0.5) - Dp(t - 0.5)) * 1.0e3          # um/ns -> m/s
                wz = np.where(m > 0, wz + dDdt, 0.0).astype(np.float32); wr = np.where(m > 0, wr, 0.0).astype(np.float32)
                if not (np.isfinite(wz).all() and np.isfinite(wr).all()):
                    raise SystemExit(f"non-finite wall velocity at {t} ns")
            fp.write(m.tobytes()); fp.write(wz.astype("<f4").tobytes()); fp.write(wr.astype("<f4").tobytes())
            if prev is not None:
                pf = preflight(prev, m, dV); pf["t_ns"] = t; pre.append(pf)
            prev = m
            if log is not None and (t % 50 == 0):
                row = log[np.argmin(abs(log["t_ns"] - t))]
                Vpool = row["V_up_um3"] - row["M_det_ng"] / 8.0e-3
                Vw = float((dV * m).sum())
                print(f"t {t:4d} ns  D_P {Dp(t):5.2f}  wall cells {int(m.sum()):5d}  V_wall {Vw:8.1f} um3  "
                      f"deposited {Vdep:8.1f}  VOF pool-connected above face ~{Vpool:8.1f} um3  ratio {Vw / Vpool if Vpool > 0 else np.nan:5.2f}  "
                      f"max |w| {float(np.hypot(wz, wr).max()):6.1f} m/s")
    sha = hashlib.sha256(Path(a.out).read_bytes()).hexdigest()
    summ = dict(out=str(a.out), sha256=sha, frames=len(times), nr=len(rE), nz=len(zE), version=1 if a.v1 else 2,
                max_cover=max((p["n_cover"] for p in pre), default=0), max_uncover=max((p["n_uncover"] for p in pre), default=0),
                max_component_cells=max((p["max_component_cells"] for p in pre), default=0),
                max_extent_z=max((p["max_extent_z_cells"] for p in pre), default=0),
                max_extent_r=max((p["max_extent_r_cells"] for p in pre), default=0),
                uncover_no_donor_total=sum(p["uncover_no_donor"] for p in pre))
    Path(str(a.out) + ".preflight.json").write_text(json.dumps(dict(summary=summ, frames=pre), indent=1))
    print(json.dumps(summ, indent=1))




# ---------------------------------------------------------------------------------------------------------------
# Union preflight (astra 1217-D B6): python scripts/poolgeom_wall.py-preflight is run as
#   python -c "import sys; sys.argv=[...]; ..."  -- or via:  python scripts/poolgeom_wall.py --preflight TABLE.bin
# ---------------------------------------------------------------------------------------------------------------
def read_v2(path):
    b = Path(path).read_bytes()
    assert b[:8] == b"SV1AWAL2", "not a v2 table"
    ver, nt, nr, nz = struct.unpack_from("<4i", b, 8); t0, dt = struct.unpack_from("<2d", b, 24)
    off = 40; rc = np.frombuffer(b, "<f8", nr, off); off += 8 * nr; zc = np.frombuffer(b, "<f8", nz, off); off += 8 * nz
    n = nr * nz; fr = 9 * n
    def frame(k):
        o = off + k * fr
        return np.frombuffer(b, np.uint8, n, o).reshape(nz, nr)
    return nt, t0, dt, rc, zc, frame


def control_mask(rc, rE, zc, D, R):
    """it15 v1x3b ring wall: R <= r < R + max(D, dr), z < D (crown height 0)."""
    dr = rE[:, 1] - rE[:, 0]
    W = np.maximum(D, dr)
    ring = (rc >= R) & (rc < R + W) & (D > 0) & (R > 0)
    return (zc[:, None] < D) & ring[None, :]


def union_preflight(table, grid, crater, stride):
    from scipy import ndimage
    nt, t0, dt, rc, zc, frame = read_v2(table)
    rE, zE = read_grid(grid); rE = rE[:len(rc)]; zE = zE[:len(zc)]
    c = np.loadtxt(crater)
    dV = (np.pi * (rE[:, 1] ** 2 - rE[:, 0] ** 2))[None, :] * (zE[:, 1] - zE[:, 0])[:, None]
    four = ndimage.generate_binary_structure(2, 1)
    out, prev, tprev = [], None, None
    for k in range(0, nt, stride):
        t = t0 + k * dt
        D, R = float(np.interp(t, c[:, 0], c[:, 1])), float(np.interp(t, c[:, 0], c[:, 2]))
        vof = frame(k).astype(bool); ctl = control_mask(rc, rE, zc, D, R)
        floor_overlap = int((vof & (zc[:, None] < D) & (rc[None, :] < R)).sum())
        m = vof | ctl
        if prev is not None:
            cov = m & ~prev; unc = ~m & prev; pers = ~m & ~prev; oldgas = ~prev
            lab_og, _ = ndimage.label(oldgas, four)
            ok_og = set(np.unique(lab_og[pers])) - {0}
            trapped = int(sum(1 for l in np.unique(lab_og[cov]) if l and l not in ok_og))
            iso, big, ez, er, nod = 0, 0, 0, 0, 0
            for mm, isunc in ((cov, False), (unc, True)):
                lab, n = ndimage.label(mm, four)
                for q, sl in enumerate(ndimage.find_objects(lab), start=1):
                    comp = lab[sl] == q; sz = int(comp.sum())
                    iso += sz == 1; big = max(big, sz)
                    ez = max(ez, int(comp.any(axis=1).sum())); er = max(er, int(comp.any(axis=0).sum()))
                    if isunc and not (ndimage.binary_dilation(lab == q, four) & pers).any():
                        nod += 1
            out.append(dict(t=t, n_cover=int(cov.sum()), n_uncover=int(unc.sum()), V_cover=float((dV * cov).sum()),
                            V_uncover=float((dV * unc).sum()), max_component=big, thick_z=ez, thick_r=er, isolated=iso,
                            donorless_uncover=nod, trapped_cover=trapped, floor_overlap=floor_overlap))
        prev = m
    s = dict(table=str(table), stride=stride, pairs=len(out),
             **{f"max_{key}": max((o[key] for o in out), default=0) for key in
                ("n_cover", "n_uncover", "max_component", "thick_z", "thick_r", "isolated", "floor_overlap")},
             donorless_total=sum(o["donorless_uncover"] for o in out), trapped_total=sum(o["trapped_cover"] for o in out),
             frames_with_donorless=[round(o["t"], 3) for o in out if o["donorless_uncover"]][:20],
             frames_with_trapped=[round(o["t"], 3) for o in out if o["trapped_cover"]][:20])
    return s, out


if __name__ == "__main__":
    import sys, json
    if len(sys.argv) > 1 and sys.argv[1] == "--preflight":
        # --preflight TABLE GRID CRATER OUT.json : union (VOF U control) preflight at 1 and 2 frame strides
        tab, grid, crater, outp = sys.argv[2:6]
        res = {}
        for st in (1, 2):
            s1, frames = union_preflight(tab, grid, crater, st)
            res[f"stride{st}"] = dict(summary=s1, pairs=frames)
            print(json.dumps(s1))
        Path(outp).write_text(json.dumps(res, indent=1))
    else:
        main()
