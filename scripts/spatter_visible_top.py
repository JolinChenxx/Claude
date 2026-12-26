"""PREREG PLATEAU-1: visible top of the computed axisymmetric liquid, from facets_*.dat (z r segments, um) and pieces_*.dat.

    python scripts/spatter_visible_top.py --run X=DIR --run F=DIR --out results/SPATTER_PLATEAU

Variant `ring`: the interface is revolved. A horizontal line of sight at height z and offset x meets liquid when |x| < r_max(z), the largest
liquid radius at that height, so the darkest pixel of a row lies on the axis and its dark fraction is the covered share of its height.
Variant `drops`: every detached piece becomes Rayleigh-Plateau droplets of equal volume (radius 1.89 x tube radius, at least one drop) at random
azimuth, 20 draws; pieces whose centre radius is below their tube radius stay one sphere. The part below H_conn keeps the revolved interface.
Overlapping discs are united on a 0.125 um raster. Experiment clock = solver - 28 ns."""
import argparse
from multiprocessing import Pool
from pathlib import Path
import numpy as np

OFF, FINE = 28.0, 0.125
QS, PIX = (0.05, 0.1, 0.25, 0.5), (2.5, 5.0)
REPO = Path(__file__).resolve().parents[1]


def segments(path):
    pts = [tuple(map(float, l.split())) if l.strip() else None for l in path.read_text().splitlines()]
    return np.array([(a, b) for a, b in zip(pts[:-1], pts[1:]) if a and b]).reshape(-1, 2, 2)


def covered_rows(seg, dz):
    """rows of height dz above the face that hold liquid (interface crossed or touched)"""
    z = np.sort(seg[:, :, 0], axis=1); z = z[z[:, 1] > 0]
    n = int(np.ceil(z.max() / dz)) + 1 if len(z) else 1
    i = (np.clip(z, 0, None) / dz).astype(int).reshape(-1, 2); d = np.zeros(n + 1, int)
    np.add.at(d, i[:, 0], 1); np.add.at(d, np.minimum(i[:, 1] + 1, n), -1)
    return np.cumsum(d)[:n] > 0


def ring_top(seg, pix, dz=1 / 64):
    c = covered_rows(seg, dz); m = int(round(pix / dz)); c = np.pad(c, (0, -len(c) % m))
    f = c.reshape(-1, m).mean(1)
    return [pix * (np.nonzero(f >= q)[0].max() + 1) if (f >= q).any() else 0.0 for q in QS]


def drops_top(pieces, hconn_top, pix, rng):
    z, x, a = [], [], []
    for _, V, zc, r, *_u, pool in pieces:
        if pool or V <= 0: continue
        tube = np.sqrt(V / (2 * np.pi ** 2 * r)) if r > 0 else np.inf
        rd, n = ((3 * V / (4 * np.pi)) ** (1 / 3), 1)
        if tube < r:
            n = max(1, int(round(V / (4 / 3 * np.pi * (1.89 * tube) ** 3)))); rd = (3 * V / (4 * np.pi * n)) ** (1 / 3)
        ph = rng.uniform(0, 2 * np.pi, n); z += [zc] * n; x += list(r * np.cos(ph)); a += [rd] * n
    if not z: return hconn_top
    z, x, a = map(np.array, (z, x, a)); m = int(round(pix / FINE))
    X0 = pix * np.ceil((np.abs(x) + a).max() / pix); nx = int(round(2 * X0 / FINE)); nz = m * int(np.ceil((z + a).max() / pix))
    if nz <= 0: return hconn_top
    cells = []                                       # only covered raster cells are kept; repeated ones are united below
    for ai in np.unique(a):                          # droplets of one radius together
        zi, xi = z[a == ai][:, None], x[a == ai][:, None]; o = np.arange(int(2 * ai / FINE) + 3)
        j = np.floor((zi - ai) / FINE).astype(int) + o; i = np.floor((xi - ai + X0) / FINE).astype(int) + o
        hit = (((j + .5) * FINE - zi) ** 2)[:, :, None] + (((i + .5) * FINE - X0 - xi) ** 2)[:, None, :] <= ai ** 2
        hit &= ((j >= 0) & (j < nz))[:, :, None] & ((i >= 0) & (i < nx))[:, None, :]
        cells.append((j[:, :, None] * nx + i[:, None, :])[hit])
    c = np.unique(np.concatenate(cells)) if cells else np.zeros(0, int)
    f = np.bincount((c // nx // m) * (nx // m) + c % nx // m, minlength=nz // m * (nx // m)).reshape(nz // m, nx // m).max(1) / m ** 2
    return [max(h, pix * (np.nonzero(f >= q)[0].max() + 1)) if (f >= q).any() else h for q, h in zip(QS, hconn_top)]


def frame(name, d, f, tl, hcl, hl):
    k = int(f.stem[-4:]); t = k - OFF; seg = segments(f); out = []
    pc = np.loadtxt(d / f"pieces_{k:04d}.dat", ndmin=2) if (d / f"pieces_{k:04d}.dat").exists() else np.zeros((0, 8))
    hc = float(np.interp(k, tl, hcl)); hany = float(np.interp(k, tl, hl))
    low = seg[seg[:, :, 0].min(1) <= hc] if len(seg) else seg; low = np.stack([np.minimum(low[:, :, 0], hc), low[:, :, 1]], -1) if len(low) else low
    for p in PIX:
        top = ring_top(seg, p) if len(seg) else [0.] * 4; base = ring_top(low, p) if len(low) else [0.] * 4
        D = np.array([drops_top(pc, base, p, np.random.default_rng(s)) for s in range(20)])
        for i, q in enumerate(QS):
            for v, (h, lo, hi) in (("ring", (top[i],) * 3), ("drops", (np.median(D[:, i]), D[:, i].min(), D[:, i].max()))):
                out.append(((p, v, q), t, h, f"{name},{t:g},{p},{v},{q},{h:.3f},{lo:.3f},{hi:.3f},{hany:.3f}"))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--run", action="append", required=True); ap.add_argument("--out", type=Path, required=True); ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    te, he = np.loadtxt(REPO / "data/exp/paper/spatter_top_fig4e1_px.csv", delimiter=",", skiprows=3).T
    rows, score = ["run,t_exp_ns,pixel_um,variant,q,H_vis_um,H_lo_um,H_hi_um,H_any_um"], ["run,pixel_um,variant,q,rise_130_446_ms,mean_474_642_um,slope_474_642_ms,rmse_90_645_um,n_frames_plateau"]
    for item in a.run:
        name, d = item.split("=", 1); d = Path(d); log = np.genfromtxt(d / "crown.log", names=True, invalid_raise=False)
        cur = {}
        with Pool(a.jobs) as pool: done = pool.starmap(frame, [(name, d, f, log["t_ns"], log["H_conn_um"], log["H_um"]) for f in sorted(d.glob("facets_*.dat"))])
        for part in done:
            for key, t, h, line in part: rows.append(line); cur.setdefault(key, []).append((t, h))
        for t, h in zip(log["t_ns"] - OFF, log["H_um"]): cur.setdefault(("-", "H_any", "-"), []).append((t, h))
        for key, c in cur.items():
            t, h = np.array(sorted(c)).T; r = (t >= 130) & (t <= 446); w = (t >= 474) & (t <= 642); s = (te >= 90) & (te <= 645) & (te <= t.max())
            sl = lambda m: np.polyfit(t[m], h[m], 1)[0] * 1e3 if m.sum() > 2 and np.ptp(t[m]) > 100 else np.nan
            score.append(f"{name},{key[0]},{key[1]},{key[2]},{sl(r):.1f},{h[w].mean() if w.any() else np.nan:.1f},{sl(w):.1f},"
                         f"{np.sqrt(np.mean((np.interp(te[s], t, h) - he[s]) ** 2)):.1f},{w.sum()}")
    (a.out / "visible_top.csv").write_text("\n".join(rows) + "\n"); (a.out / "score.csv").write_text("\n".join(score) + "\n")
    print("\n".join(score))


def selftest():
    s = np.array([[[10., 5.], [10.3, 5.]], [[10., 5.], [10., 5.2]]])            # a thin ring: 0.3 um of a 2.5 um pixel
    assert ring_top(s, 2.5)[:3] == [12.5, 12.5, 0.0]
    V = 4 / 3 * np.pi * 2 ** 3                                                   # sphere of radius 2 um on the axis at z = 21.25
    assert drops_top([[1, V, 21.25, 0, 0, 0, 2, 0]], [0.] * 4, 2.5, np.random.default_rng(0))[3] == 22.5
    print("selftest ok")


if __name__ == "__main__":
    import sys
    selftest() if sys.argv[1:] == ["--selftest"] else main()
