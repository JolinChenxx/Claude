"""Gate-3 piston wall table v2: cells with z_c < w t_k are solid with w_z = w (written as m/s: code * 1000).
python make_table.py --nz N --w 0.2 --fr 0.25 --out lip_tables/wall.bin   (fr: frame interval in units of dz/|w|)"""
import argparse, struct, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--nz", type=int, required=True); ap.add_argument("--nr", type=int, default=4)
ap.add_argument("--w", type=float, required=True); ap.add_argument("--fr", type=float, default=0.25)
ap.add_argument("--tend", type=float, default=0.5); ap.add_argument("--out", required=True); a = ap.parse_args()
z0, z1, R = -0.25, 1.0, 0.04
dz = (z1 - z0) / a.nz
rc = (np.arange(a.nr) + 0.5) * R / a.nr; zc = z0 + (np.arange(a.nz) + 0.5) * dz
dtf = a.fr * dz / abs(a.w); nt = int(np.ceil(a.tend / dtf)) + 3
with open(a.out, "wb") as fp:
    fp.write(b"SV1AWAL2"); fp.write(struct.pack("<4i2d", 2, nt, a.nr, a.nz, 0.0, dtf))
    fp.write(rc.astype("<f8").tobytes()); fp.write(zc.astype("<f8").tobytes())
    for k in range(nt):
        m = np.repeat((zc < a.w * k * dtf)[:, None], a.nr, axis=1).astype(np.uint8)
        wz = np.where(m > 0, a.w * 1000.0, 0.0).astype("<f4"); wr = np.zeros_like(wz)
        fp.write(m.tobytes()); fp.write(wz.tobytes()); fp.write(wr.tobytes())
print(f"nz {a.nz} dz {dz:g} frames {nt} dt_f {dtf:g}")
