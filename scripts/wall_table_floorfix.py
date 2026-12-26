"""S-v1a amendment A compliance for existing v2 tables: VOF wall cells whose centre lies below the control crater
depth (z_P < D_P(t), i.e. below the original face) are removed (mask 0, w 0) -- below the face the control geometry
is kept unchanged. Union preflight (astra 1217-D B6) found such cells (rasterisation of the bottom half-cell).
python scripts/wall_table_floorfix.py IN.bin CRATER OUT.bin"""
import sys, struct, hashlib, numpy as np
from pathlib import Path
src, crater, dst = sys.argv[1:4]
b = bytearray(Path(src).read_bytes()); assert b[:8] == b"SV1AWAL2"
ver, nt, nr, nz = struct.unpack_from("<4i", b, 8); t0, dt = struct.unpack_from("<2d", b, 24)
off = 40; zc = np.frombuffer(bytes(b), "<f8", nz, off + 8 * nr); off += 8 * (nr + nz)
c = np.loadtxt(crater); n = nr * nz; removed = 0
for k in range(nt):
    o = off + k * 9 * n
    D = float(np.interp(t0 + k * dt, c[:, 0], c[:, 1]))
    m = np.frombuffer(bytes(b[o:o + n]), np.uint8).reshape(nz, nr).copy()
    bad = (m > 0) & (zc[:, None] < D)
    if bad.any():
        removed += int(bad.sum()); m[bad] = 0
        wz = np.frombuffer(bytes(b[o + n:o + 5 * n]), "<f4").reshape(nz, nr).copy(); wz[bad] = 0
        wr = np.frombuffer(bytes(b[o + 5 * n:o + 9 * n]), "<f4").reshape(nz, nr).copy(); wr[bad] = 0
        b[o:o + n] = m.tobytes(); b[o + n:o + 5 * n] = wz.tobytes(); b[o + 5 * n:o + 9 * n] = wr.tobytes()
Path(dst).write_bytes(bytes(b))
print(f"removed {removed} cell-frames below D_P; sha256 {hashlib.sha256(bytes(b)).hexdigest()}")
