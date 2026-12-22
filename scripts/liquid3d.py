"""Ray-cast view of the axisymmetric VOF liquid: the computed f = 0.5 surface revolved about the symmetry axis.

No symbols, no added drops, no azimuthal perturbation: a detached piece of the r-z section is the ring that the
axisymmetric model actually computes. Orthographic camera at a declared elevation; first hit per ray; Blinn-Phong shading.
Colour = |u| of the VOF cell that is hit. Grey = solid target.
"""
import numpy as np
from numba import njit, prange


@njit(parallel=True, fastmath=True)
def cast(f, sol, spd, r0, z0, h, xs, vs, elev, ds, smax):
    nv, nx = len(vs), len(xs)
    nz, nr = f.shape
    out = np.zeros((nv, nx)); val = np.zeros((nv, nx)); sh = np.zeros((nv, nx)); sp = np.zeros((nv, nx))
    ce, se = np.cos(elev), np.sin(elev)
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
                s += ds
                r = np.sqrt(x * x + y * y)
                i = int((z - z0) / h + 0.5); j = int((r - r0) / h + 0.5)
                if j < 0: j = 0
                if i < 0 or i >= nz or j >= nr:
                    if z < 0.0 and i >= 0 and j >= nr:
                        out[a, b] = 2; sh[a, b] = 0.55 + 0.35 * lz; break
                    if i < 0: break
                    continue
                liq = f[i, j] > 0.5; so = sol[i, j] > 0.5
                if not (liq or so): continue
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
                nx_, ny_, nz_ = gr * cx, gr * cy, gz
                if so and not liq and z > -4.0 * h: nx_ = 0.0; ny_ = 0.0; nz_ = 1.0   # flat original face
                if nx_ * vx + ny_ * vy + nz_ * vz < 0: nx_, ny_, nz_ = -nx_, -ny_, -nz_
                dif = max(nx_ * lx + ny_ * ly + nz_ * lz, 0.0)
                spc = max(nx_ * hx + ny_ * hy + nz_ * hz, 0.0)
                out[a, b] = 1 if liq else 2
                sh[a, b] = 0.38 + 0.62 * dif
                sp[a, b] = spc ** 40
                val[a, b] = spd[i, j]
                break
    return out, val, sh, sp


def view(F, xlim, vlim, elev_deg, px, ss=2, cmap=None, norm=None, solid_rgb=(0.72, 0.73, 0.76), bg=(1, 1, 1), smax=None):
    """F: dict with z, r, f, solid, uz, ur. Returns an RGB image (origin lower) and its extent in um."""
    h = float(F["z"][1] - F["z"][0])
    f = np.where(F["solid"] > 0.5, 0.0, F["f"]).astype(np.float64)
    spd = np.hypot(F["uz"], F["ur"]).astype(np.float64)
    nx = int((xlim[1] - xlim[0]) / px) * ss; nv = int((vlim[1] - vlim[0]) / px) * ss
    xs = np.linspace(*xlim, nx); vs = np.linspace(*vlim, nv)
    smax = smax or float(F["r"][-1]) * 1.6
    o, val, sh, sp = cast(f, F["solid"].astype(np.float64), spd, float(F["r"][0]), float(F["z"][0]), h, xs, vs,
                          np.deg2rad(elev_deg), 0.9 * h, smax)
    img = np.ones((nv, nx, 3)) * np.array(bg)
    base = cmap(norm(val))[..., :3]
    L = o == 1; S = o == 2
    img[L] = np.clip(base[L] * sh[L][:, None] + 0.35 * sp[L][:, None], 0, 1)
    img[S] = np.clip(np.array(solid_rgb) * sh[S][:, None] + 0.05 * sp[S][:, None], 0, 1)
    img = img.reshape(nv // ss, ss, nx // ss, ss, 3).mean((1, 3))
    return img, [*xlim, *vlim]
