"""Ray-cast view of the axisymmetric VOF liquid: the f > 0.5 liquid revolved about the symmetry axis.

view() alone shows only what the axisymmetric model computes (detached pieces are rings). bridge() and split() turn this
into an ILLUSTRATIVE 3-D reconstruction: sheet gaps closed, detached rings broken into drops, rim modulated in azimuth.
None of the azimuthal structure is computed; every use of them must be captioned as a reconstruction. Orthographic camera at a declared elevation; first hit per ray; Blinn-Phong shading.
Colour = |u| of the VOF cell that is hit. Grey = solid target.
"""
import numpy as np
from numba import njit, prange


@njit(parallel=True, fastmath=True, cache=True)
def cast(f, sol, dist, spd, r0, z0, h, xs, vs, elev, ds, smax, G, dG, Rp, skip):
    nv, nx = len(vs), len(xs)
    nz, nr = f.shape
    out = np.zeros((nv, nx)); val = np.zeros((nv, nx)); sh = np.zeros((nv, nx)); sp = np.zeros((nv, nx)); dep = np.full((nv, nx), 1e9)
    ce, se = np.cos(elev), np.sin(elev)
    ztop = (z0 + nz * h) * 1.6; rtop = r0 + nr * h
    # light direction (unit), camera direction towards the viewer
    vx, vy, vz = 0.0, -ce, se
    lx, ly, lz = -0.45, -0.60, 0.66
    n = np.sqrt(lx * lx + ly * ly + lz * lz); lx /= n; ly /= n; lz /= n
    hx, hy, hz = lx + vx, ly + vy, lz + vz
    n = np.sqrt(hx * hx + hy * hy + hz * hz); hx /= n; hy /= n; hz /= n
    for a in prange(nv):
        for b in range(nx):
            x = xs[b]; v = vs[a]
            s = -smax
            while s < smax:
                y = s * ce + v * se
                z = -s * se + v * ce
                sh_ = s; s += ds
                r = np.sqrt(x * x + y * y)
                if z > ztop: s += (z - ztop) / se; continue          # above the raster (stretched)
                if r > rtop and z > 0.5 and y < 0: s += max(0.5 * (r - rtop), 0.0); continue
                g_ = 1.0; dg = 0.0; rs = r; zs = z
                if z > -0.2 and r > 0.5 * Rp:
                    th = np.arctan2(y, x) / (2 * np.pi)
                    if th < 0: th += 1.0
                    kk = int(th * len(G)) % len(G); wz = min(max(z, 0.0) / 4.0, 1.0); wz = wz * wz * (3 - 2 * wz); wr = min(max(r / Rp * 2 - 1, 0.0), 1.0); wz *= wr * wr * (3 - 2 * wr)
                    g_ = 1 + (G[kk] - 1) * wz; dg = dG[kk] * wz
                    if r > Rp: rs = Rp + (r - Rp) / g_
                    if z > 0: zs = z / g_
                i = int((zs - z0) / h + 0.5); j = int((rs - r0) / h + 0.5)
                if j < 0: j = 0
                if i < 0 or i >= nz or j >= nr:
                    if z < 0.0 and i >= 0 and j >= nr:
                        out[a, b] = 2; sh[a, b] = 0.38 + 0.62 * lz; dep[a, b] = sh_; break
                    if i < 0: break
                    continue
                liq = f[i, j] > 0.5; so = sol[i, j] > 0.5
                if not (liq or so):
                    if skip > 0 and dist[i, j] > 1.5: s += skip * (dist[i, j] - 1.0)   # fixed fine step within 1.5 um of any liquid
                    continue
                q = f if liq else sol
                w = 3
                i0 = max(i - w, 0); i1 = min(i + w, nz - 1); j0 = max(j - w, 0); j1 = min(j + w, nr - 1)
                gz = 0.0; gr = 0.0
                for ii in range(i0, i1 + 1):
                    for jj in range(j0, j1 + 1):
                        t = max(q[ii, jj], sol[ii, jj])
                        gz -= t * (ii - i); gr -= t * (jj - j)
                g = np.sqrt(gz * gz + gr * gr)
                if g < 1e-9: gz = 1.0; gr = 0.0; g = 1.0
                gz /= g; gr /= g
                cx = x / r if r > 1e-9 else 0.0; cy = y / r if r > 1e-9 else 0.0
                gt = -(gr * max(r - Rp, 0.0) + gz * max(z, 0.0)) * dg / (g_ * g_ * max(r, 1e-6)) if liq else 0.0
                nx_, ny_, nz_ = gr * cx - gt * cy, gr * cy + gt * cx, gz
                gn = np.sqrt(nx_ * nx_ + ny_ * ny_ + nz_ * nz_); nx_ /= gn; ny_ /= gn; nz_ /= gn
                if so and not liq and z > -4.0 * h: nx_ = 0.0; ny_ = 0.0; nz_ = 1.0   # flat original face
                if nx_ * vx + ny_ * vy + nz_ * vz < 0: nx_, ny_, nz_ = -nx_, -ny_, -nz_
                dif = max(nx_ * lx + ny_ * ly + nz_ * lz, 0.0)
                spc = max(nx_ * hx + ny_ * hy + nz_ * hz, 0.0)
                out[a, b] = 1 if liq else 2
                sh[a, b] = 0.38 + 0.62 * dif
                sp[a, b] = spc ** 40
                val[a, b] = spd[i, j]; dep[a, b] = sh_
                break
    return out, val, sh, sp, dep


def view(F, xlim, vlim, elev_deg, px, ss=2, cmap=None, norm=None, solid_rgb=(0.72, 0.73, 0.76), bg=(1, 1, 1), smax=None, drops=None, rim=None, skip=0.1, step=0.2, raw=False):
    """F: dict with z, r, f, solid, uz, ur. Returns an RGB image (origin lower) and its extent in um."""
    h = float(F["z"][1] - F["z"][0])
    f = np.where(F["solid"] > 0.5, 0.0, F["f"]).astype(np.float64)
    spd = np.hypot(F["uz"], F["ur"]).astype(np.float64)
    nx = int((xlim[1] - xlim[0]) / px) * ss; nv = int((vlim[1] - vlim[0]) / px) * ss
    xs = np.linspace(*xlim, nx); vs = np.linspace(*vlim, nv)
    smax = smax or float(F["r"][-1]) * 1.6
    from scipy import ndimage as nd
    dist = nd.distance_transform_edt(~((f > 0.5) | (F["solid"] > 0.5))) * h
    o, val, sh, sp, dep = cast(f, F["solid"].astype(np.float64), dist, spd, float(F["r"][0]), float(F["z"][0]), h, xs, vs,
                          np.deg2rad(elev_deg), step * h, smax, *(rim or (np.ones(8), np.zeros(8), 1e9)), skip)
    if raw: return o, dep
    if drops is not None and len(drops):
        spheres(drops, dep, o, val, sh, sp, xs[0], vs[0], xs[1] - xs[0], np.deg2rad(elev_deg))
    img = np.ones((nv, nx, 3)) * np.array(bg)
    base = cmap(norm(val))[..., :3]
    L = o == 1; S = o == 2
    img[L] = np.clip(base[L] * sh[L][:, None] + 0.35 * sp[L][:, None], 0, 1)
    img[S] = np.clip(np.array(solid_rgb) * sh[S][:, None] + 0.05 * sp[S][:, None], 0, 1)
    img = img.reshape(nv // ss, ss, nx // ss, ss, 3).mean((1, 3))
    return img, [*xlim, *vlim]


# ---- droplet realisation of detached rings (same rule as composite_4e2.py branch R: N = round(2 pi R / 9.02 a)) ----
def split(F, cv=0.30, seed=20261222, Rp=9.565, amp=0.09, vs=0.12):
    """Detached r-z pieces -> droplets. Returns (field with those pieces removed, drops array [x, y, z, rad, speed]).

    A piece of section area A at centroid radius R is a ring of minor radius a = sqrt(A/pi) and volume 2 pi R A. It breaks
    into N = round(2 pi R / (9.02 a)) drops (fastest Rayleigh-Plateau mode), assumed complete. Total volume is conserved.
    Declared rendering choices, not computed: random phase and unequal segment lengths (gamma, coefficient of variation cv).
    Illustrative azimuthal modulation (declared, not computed): liquid outside the pool edge (r = Rp, z = 0) is stretched
    about that edge by g(theta) = 1 + amp * noise * w(z), w rising smoothly from 0 at the face to 1 at z = 4 um
    and from 0 at r = Rp / 2 to 1 at r = Rp (the axial jet is not modulated); the noise is half
    irregular (modes 3-11), half a band below the rim's Rayleigh-Plateau mode number;
    each drop also gets an individual spread vs of its flight distance. Mean zero, fixed seed. No height, size or count may
    be read off the rendered view as a prediction.
    Kept as computed: liquid attached to the target or pool, and pieces on the axis."""
    from scipy import ndimage as nd
    rng = np.random.default_rng(seed)
    h = float(F["z"][1] - F["z"][0]); sol = F["solid"] > 0.5
    f = np.where(sol, 0.0, F["f"]); liq = f > 0.5
    lab, n = nd.label(liq, np.ones((3, 3)))
    if n == 0: return dict(F, rim=None), np.zeros((0, 5)), {}
    idx = np.arange(1, n + 1)
    Z, R = np.meshgrid(F["z"], F["r"], indexing="ij")
    near = np.unique(lab[nd.binary_dilation(sol, iterations=2) & liq])
    A = nd.sum(f, lab, idx) * h * h; Vr = 2 * np.pi * nd.sum(f * R, lab, idx) * h * h
    zc = nd.sum(f * Z, lab, idx) * h * h / A; rc = Vr / (2 * np.pi * A)
    spd = np.hypot(F["uz"], F["ur"]); sc = nd.sum(f * spd, lab, idx) * h * h / A
    rmin = nd.minimum(R, lab, idx); a = np.sqrt(A / np.pi)
    go = ~np.isin(idx, near) & (rmin > 2 * h) & (rc > 2 * a)
    att = liq & np.isin(lab, near) & (Z > 0.5)
    n0 = 24; arim = 0.0
    if att.any():
        dt = nd.distance_transform_edt(liq) * h; q0 = np.argmax(np.where(att, Z, -1)); iz, ir = np.unravel_index(q0, Z.shape)
        win = att & (np.hypot(Z - Z[iz, ir], R - R[iz, ir]) < 2.0); arim = float(dt[win].max())
        n0 = int(np.clip(round(2 * np.pi * R[iz, ir] / (9.02 * arim)), 8, 60))
    tt = np.arange(2880) / 2880 * 2 * np.pi
    def band(ms):
        am = rng.rayleigh(size=len(ms)); ph = rng.random(len(ms)) * 2 * np.pi
        w_ = (am[:, None] * np.cos(ms[:, None] * tt + ph[:, None])).sum(0); return w_ / w_.std()
    w_ = 0.7 * band(np.arange(3, 12)) + 0.7 * band(np.unique(np.round(n0 * np.linspace(0.4, 0.8, 7)).astype(int)))
    gt = np.clip(1 + amp * w_, 0.55, 1.6); dgt = np.gradient(np.r_[gt, gt[0]], tt[1])[:-1]
    drops = []
    for q in np.nonzero(go)[0]:
        N = max(1, int(round(2 * np.pi * rc[q] / (9.02 * a[q]))))
        w = rng.gamma(1 / cv ** 2, size=N); w /= w.sum()
        th = 2 * np.pi * (np.cumsum(w) - 0.5 * w + rng.random())
        rad = (3 * Vr[q] * w / (4 * np.pi)) ** (1 / 3)
        wz = float(np.clip(zc[q] / 4, 0, 1)); wz = wz * wz * (3 - 2 * wz); wr = float(np.clip(rc[q] / Rp * 2 - 1, 0, 1)); wz *= wr * wr * (3 - 2 * wr)
        g = (1 + (gt[(th / (2 * np.pi) * len(gt)).astype(int) % len(gt)] - 1) * wz) * np.clip(1 + vs * rng.standard_normal(N), 0.5, 1.6)
        rr = np.where(rc[q] > Rp, Rp + (rc[q] - Rp) * g, rc[q]); zz = np.where(zc[q] > 0, zc[q] * g, zc[q])
        zz = np.maximum(zz, rad) if zc[q] > 0 else zz
        drops.append(np.c_[rr * np.cos(th), rr * np.sin(th), zz, rad, np.full(N, sc[q])])
    D = np.concatenate(drops) if drops else np.zeros((0, 5))
    G = dict(F); G["f"] = np.where(np.isin(lab, idx[go]), 0.0, F["f"])
    info = dict(rings=int(go.sum()), drops=len(D), V_rings=float(Vr[go].sum()), V_drops=float((4 / 3 * np.pi * D[:, 3] ** 3).sum()),
                V_kept=float(Vr[~go].sum()), r_med=float(np.median(D[:, 3])) if len(D) else 0.0)
    info.update(n_rim=n0, a_rim=round(arim, 3)); G['rim'] = (gt, dgt, Rp)
    return G, D, info


@njit(fastmath=True, cache=True)
def spheres(D, s0, out, val, sh, sp, u0, v0, px, elev):
    ce, se = np.cos(elev), np.sin(elev)
    lx, ly, lz = -0.45, -0.60, 0.66
    n = np.sqrt(lx * lx + ly * ly + lz * lz); lx /= n; ly /= n; lz /= n
    hx, hy, hz = lx, ly - ce, lz + se
    n = np.sqrt(hx * hx + hy * hy + hz * hz); hx /= n; hy /= n; hz /= n
    nv, nx = out.shape
    for q in range(D.shape[0]):
        x, y, z, a, w = D[q]
        u = x; v = y * se + z * ce; s = y * ce - z * se
        i0 = max(int((v - a - v0) / px), 0); i1 = min(int((v + a - v0) / px) + 1, nv - 1)
        j0 = max(int((u - a - u0) / px), 0); j1 = min(int((u + a - u0) / px) + 1, nx - 1)
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                du = u0 + j * px - u; dv = v0 + i * px - v; q2 = a * a - du * du - dv * dv
                if q2 <= 0: continue
                ds = -np.sqrt(q2)
                if s + ds >= s0[i, j]: continue
                s0[i, j] = s + ds
                nx_ = du / a; ny_ = (ds * ce + dv * se) / a; nz_ = (-ds * se + dv * ce) / a
                out[i, j] = 1; val[i, j] = w
                sh[i, j] = 0.38 + 0.62 * max(nx_ * lx + ny_ * ly + nz_ * lz, 0.0)
                sp[i, j] = max(nx_ * hx + ny_ * hy + nz_ * hz, 0.0) ** 40


# ---- sheet reconnection -----------------------------------------------------------------------------------------
def bridge(F, gap=2.0, thick=2):
    """Join neighbouring liquid components for visual continuity. Returns (field, info).

    Many components are only one or a few samples thick, so their rupture mechanism is not resolved. Fragments are joined along the shortest links (minimum spanning tree) if the gap is at
    most `gap` um; the link is a band `thick` cells wide with linearly interpolated velocity. Added volume is reported.
    A rendering choice: it shows the sheet as unbroken, it does not predict when the real sheet ruptures."""
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    h = float(F["z"][1] - F["z"][0]); sol = F["solid"] > 0.5
    f = np.where(sol, 0.0, F["f"]); liq = f > 0.5
    lab, n = nd.label(liq, np.ones((3, 3)))
    edge = liq & ~nd.binary_erosion(liq)
    pts = [np.argwhere(edge & (lab == q)) for q in range(1, n + 1)]
    trees = [cKDTree(p) for p in pts]
    L = []
    for a in range(n):
        for b in range(a + 1, n):
            d, j = trees[b].query(pts[a], distance_upper_bound=gap / h)
            m = int(np.argmin(d))
            if np.isfinite(d[m]): L.append((float(d[m]), a, b, tuple(pts[a][m]), tuple(pts[b][j[m]])))
    par = list(range(n))
    def root(a):
        while par[a] != a: a = par[a]
        return a
    g = f.copy(); uz = F["uz"].copy(); ur = F["ur"].copy(); dV = 0.0; nl = 0
    for d, a, b, p, q in sorted(L):
        ra, rb = root(a), root(b)
        if ra == rb: continue
        par[ra] = rb; nl += 1
        m = int(np.ceil(d * 2)) + 1
        for t in np.linspace(0, 1, m):
            i, j = p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])
            for ii in range(int(round(i)), int(round(i)) + thick):
                for jj in range(int(round(j)), int(round(j)) + thick):
                    if ii < g.shape[0] and jj < g.shape[1] and not sol[ii, jj] and g[ii, jj] <= 0.5:
                        dV += 2 * np.pi * F["r"][jj] * h * h * (1 - g[ii, jj]); g[ii, jj] = 1.0
                        uz[ii, jj] = (1 - t) * F["uz"][p] + t * F["uz"][q]; ur[ii, jj] = (1 - t) * F["ur"][p] + t * F["ur"][q]
    vol = lambda q: float((np.where(q > 0.5, q, 0) * F["r"][None, :]).sum() * 2 * np.pi * h * h)   # same threshold before and after
    V = vol(f); dV = vol(g) - V
    G = dict(F); G.update(f=np.where(sol, F["f"], g), uz=uz, ur=ur)
    return G, dict(pieces=n, links=nl, V=round(V, 1), V_added=round(dV, 1), pct=round(100 * dV / V, 1))
