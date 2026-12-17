"""Gate-3 piston analysis against the frozen references (PREREG S-v1a amendment B).
python analyse.py RUN_DIR w   (reads the last *.tab and piston.log)"""
import sys, glob, numpy as np
d, w = sys.argv[1], float(sys.argv[2]); T = 0.5; g = 1.4; p0 = 1 / g
ref = {+1: dict(p=0.9397205673, rho=1.2157091796, s=1.1271742650, I=0.4698602836, W=0.0939720567),
       -1: dict(p=0.5367481986, rho=0.8153726976, s=0.76, I=0.2683740993, W=-0.0536748199)}[1 if w > 0 else -1]
tab = sorted(glob.glob(f"{d}/data.*.tab"))[-1]
a = np.loadtxt(tab); r0 = a[:, 0].min(); a = a[a[:, 0] == r0]          # first radial column: z, rho, vr, vz, p, tr
z, rho, vz, p, tr = a[:, 1], a[:, 2], a[:, 4], a[:, 6], a[:, 7]   # tab: r z rho vr vz (unused) p tr
zp = w * T
if w > 0:   # shock: half-pressure-jump position; plateau = central 50% between piston and shock
    half = 0.5 * (p0 + ref["p"]); k = np.nonzero((p[:-1] - half) * (p[1:] - half) <= 0)[0]; zs = np.interp(half, p[k[-1] + 1:k[-1] - 1:-1], z[k[-1] + 1:k[-1] - 1:-1]) if len(k) else np.nan
    s_meas = zs / T; lo, hi = zp + 0.25 * (zs - zp), zp + 0.75 * (zs - zp)
else:       # rarefaction tail at (u2 + c2) T; plateau = central 50% between piston and tail
    zt = ref["s"] * T; s_meas = np.nan; lo, hi = zp + 0.25 * (zt - zp), zp + 0.75 * (zt - zp)
m = (z > lo) & (z < hi)
pp, vv, rr = p[m].mean(), vz[m].mean(), rho[m].mean()
log = np.loadtxt(f"{d}/piston.log", skiprows=1); A = 0.04 ** 2 / 2
I, W = log[-1, 6] / A, log[-1, 7] / A
res = dict(shock_speed_rel=(abs(s_meas - ref["s"]) / ref["s"]) if w > 0 else None,
           p_rel_jump=abs(pp - ref["p"]) / abs(ref["p"] - p0), v_rel=abs(vv - w) / abs(w),
           rho_rel_jump=abs(rr - ref["rho"]) / abs(ref["rho"] - 1.0), impulse_rel=abs(I - ref["I"]) / ref["I"],
           work_rel=abs(W - ref["W"]) / abs(ref["W"]), cu_max_abs_err=float(np.max(np.abs(tr[z > zp + 0.01] - 0.25))),
           counters=dict(Pw_floor=log[-1, 8], created=log[-1, 11], failed=log[-1, 12], c2p=log[-1, 13], max_tx_res=log[-1, 14]),
           mass_drift_rel=abs(log[-1, 1] - log[0, 1]) / log[0, 1], cu_drift_rel=abs(log[-1, 2] - log[0, 2]) / log[0, 2])
for k, v in res.items(): print(k, v)
