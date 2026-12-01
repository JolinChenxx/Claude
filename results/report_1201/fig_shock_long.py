"""T054 最终图：精细 FF 与粗 FFc；速度在过压 < 2*eps = 0.004 处不再画（报告 1201 声明的截断规则）。"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei"]; plt.rcParams["axes.unicode_minus"] = False
ROOT = Path(__file__).resolve().parents[2]; OUT = Path(__file__).parent / "figs"
d = pd.read_csv(ROOT / "results/T054/shock_long.csv"); c0 = 343.3; CUT = 0.004
def series(far, ray="axis"):
    f = d[(d.run == "fine") & (d.ray == ray)]; g = d[(d.run == far) & (d.ray == ray)]
    return pd.concat([f[f.t_ns < g.t_ns.min()], g]).sort_values("t_ns")
def vlog(q, fac=1.25):
    t = q.t_ns.values; R = q.R_um.values; v = np.full_like(t, np.nan)
    for i, ti in enumerate(t):
        m = (t >= ti / fac) & (t <= ti * fac) & np.isfinite(R)
        if m.sum() >= 4: v[i] = np.polyfit(t[m], R[m], 1)[0] * 1e3
    return v
e = pd.read_csv(ROOT / "data/exp/curves/fig3d_shock.csv", comment="#"); e = e[e.fluence == "high"]
fig, ax = plt.subplots(1, 3, figsize=(15.5, 4.6), constrained_layout=True)
out = {}
for far, c, lab in (("FF", "#d9480f", "精细网格 FF（10 µm）"), ("FFc", "#2a6fdb", "粗网格 FFc（20 µm）")):
    q = series(far); t = (q.t_ns.values - 28) * 1e-3; m = t > 0
    v = vlog(q); keep = q.dp.values >= CUT
    vk = np.where(keep, v, np.nan); vr = np.where(keep, q.M_rh.values * c0, np.nan)
    ax[0].plot(t[m], q.R_um.values[m] * 1e-3, color=c, lw=1.8, label=lab)
    ax[1].plot(t[m], vk[m], color=c, lw=1.8, label=lab + "：由位置求导")
    ax[1].plot(t[m], vr[m], color=c, lw=1.2, ls="--", label=lab + "：由压力跃变推算")
    ax[2].plot(t[m], q.dp.values[m], color=c, lw=1.8, label=lab)
    out[far] = (q, v)
ax[0].plot(e.t_ns * 1e-3, e.R_um * 1e-3, "o", ms=4, mfc="none", color="#222", label="实验 Fig. 3d")
ax[1].axhline(c0, color="#555", lw=1, ls=":"); ax[1].annotate("声速 343 m/s", (0.02, c0 * 0.9), xycoords=("axes fraction", "data"), color="#444")
ax[2].axhline(0.01, color="#555", lw=1, ls=":"); ax[2].annotate("过压 1%（视为消失）", (0.02, 0.0115), xycoords=("axes fraction", "data"), color="#444")
ax[2].axhline(CUT, color="#999", lw=0.8, ls=":"); ax[2].annotate("0.4%：低于此不再画速度", (0.02, CUT * 0.8), xycoords=("axes fraction", "data"), color="#777", fontsize=8)
for a, tt, yl in zip(ax, ("冲击波前沿位置（轴向）", "冲击波速度", "前沿峰值过压 Δp/p0"), ("R [mm]", "速度 [m/s]", "Δp/p0")):
    a.set_xscale("log"); a.set_yscale("log"); a.set_title(tt); a.set_ylabel(yl); a.set_xlabel("时间 [µs]（实验时钟）"); a.grid(True, which="both", color="#e8e8e8", lw=0.6)
ax[0].legend(frameon=False, fontsize=8); ax[1].legend(frameon=False, fontsize=7)
fig.savefig(OUT / "shock_long.png", dpi=150)
for far, (q, v) in out.items():
    t = q.t_ns.values; keep = (q.dp.values >= CUT) & np.isfinite(v) & (t > 1000)
    for lev in (1.1, 1.05, 1.02):
        y = v / c0; idx = np.where(keep & (y >= lev))[0]
        nxt = [i for i in np.where(keep)[0] if idx.size and i > idx.max()]
        print(far, "kinematic M<", lev, "at ~", round(t[nxt[0]]) if nxt else "not within record", "ns")
