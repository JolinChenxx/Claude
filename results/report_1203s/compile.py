"""Compile every high-fluence case since 2026-11-27 into one metrics table (raw values; band b, sa, S4 defocus 'high', rim +28 ns)."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
RUNS = [  # id, path, grid, ref, description
 ("T045 v1rs+v1u", "T045/high_v1rs_u", "G0", None, "基准模型 v1rs+v1u（G0 网格）"),
 ("T048", "T048/high_u_G0w", "G0w", None, "当前最佳基准模型（近壁加密 G0w）"),
 ("T048wf", "T048/high_wf_G0w", "G0w", None, "同 T048，实测激光波形"),
 ("T052", "T052/high_x_G0w", "G0w", "T048", "窄液冠+凹坑，刚性镜像墙 v1x（漏铜）"),
 ("T052b", "T052/high_wfx_G0w", "G0w", "T048wf", "T052 + 实测波形（漏铜）"),
 ("T053r", "T053/high_xr_G0wr", "G0wr", "T055", "窄液冠，径向加密 G0wr（漏铜）"),
 ("T053w", "T053/high_xw_G0w", "G0w", "T048", "宽液冠 60 µm（漏铜）"),
 ("T055", "T055/high_u_G0wr", "G0wr", None, "无墙对照，G0wr（带墙工况的参照）"),
 ("T056a", "T056/high_xb_G0wr", "G0wr", "T055", "液冠在 150.49 ns（求解器）破裂移除（漏铜）"),
 ("T056b", "T056/high_xc_G0wr", "G0wr", "T055", "只有静态凹坑（漏铜）"),
 ("T058a", "T058/high_xg_G0wr", "G0wr", "T055", "生长坑 v1x3（漏铜，作废）"),
 ("T058b", "T058/high_xgb_G0wr", "G0wr", "T055", "生长坑+液冠破裂 v1x3（漏铜，作废）"),
 ("T058c", "T058/high_xg_G0wrr", "G0wrr", "T055", "生长坑 v1x3 细网格（漏铜，作废）"),
 ("T058d", "T058/high_wfxg_G0wr", "G0wr", "T048wf", "生长坑 v1x3 + 实测波形（漏铜，作废）"),
 ("T059 UB-a", "T059/high_uba_G0wr", "G0wr", "T055", "辐射上限 A：富铜柱按黑体辐射"),
 ("T059 UB-b", "T059/high_ubb_G0wr", "G0wr", "T055", "辐射上限 B：多余辐射一半沉积回近靶面冷层"),
 ("T060 xg4", "T060/high_xg4_G0wr", "G0wr", "T055", "守恒墙 v1x4：生长坑（只有坑）"),
 ("T060 xc4", "T060/high_xc4_G0wr", "G0wr", "T055", "守恒墙 v1x4：静态凹坑"),
 ("T060 x4", "T060/high_x4_G0wr", "G0wr", "T055", "守恒墙 v1x4：静态凹坑+液冠"),
 ("T061 xgb4", "T061/high_xgb4_G0wr", "G0wr", "T055", "守恒墙 v1x4：生长坑+液冠（破裂移除）"),
 ("T061 wfxg4", "T061/high_wfxg4_G0wr", "G0wr", "T055", "守恒墙 v1x4：生长坑+实测波形"),
]
TS = (80, 150, 200, 300, 500, 730)
def met(p):
    d = pd.read_csv(p).groupby("t_ns").mean(numeric_only=True)
    d["sz"], d["sx"] = np.sqrt(d.sigma_z2_um2), np.sqrt(d.sigma_x2_um2); d["ar"] = d.sz / d.sx; return d
E = met(ROOT / "data/exp/metrics_high.csv")
ex3 = pd.read_csv(ROOT / "data/exp/curves/fig3d_shock.csv", comment="#"); ex3 = ex3[ex3.fluence == "high"]
def shock(p):
    f = ROOT / "results" / p / "it2/diagnostics/shock_track.csv"
    if not f.exists(): return (np.nan,) * 4
    s = pd.read_csv(f).dropna(subset=["R_axis_um"])
    m = ex3.t_ns + 28 <= s.t_ns.max(); r = np.interp(ex3.t_ns[m] + 28, s.t_ns, s.R_axis_um)
    rm = float(np.sqrt(np.mean(np.log(r / ex3.R_um[m]) ** 2)))
    R = [float(np.interp(t, s.t_ns, s.R_axis_um)) if t <= s.t_ns.max() else np.nan for t in (100, 300, 800)]
    return (rm, *R)
rows, D = [], {}
for name, p, g, ref, desc in RUNS:
    d = met(ROOT / "results" / p / "it2/image_v2r_t28/metrics_b_sa_high.csv"); D[name] = d
for name, p, g, ref, desc in RUNS:
    d = D[name]; r = {"工况": name, "说明": desc, "网格": g, "参照": ref or "—"}
    for t in TS:
        r[f"σx{t}"], r[f"σz{t}"], r[f"σz/σx{t}"] = d.sx.get(t, np.nan), d.sz.get(t, np.nan), d.ar.get(t, np.nan)
    r["L500/L300"] = d.L[500] / d.L[300]; r["L730/L300"] = d.L[730] / d.L[300]
    pk = ROOT / "results" / p / "it2/image_v2r_t28/peak_lift.csv"
    if pk.exists():
        q = pd.read_csv(pk).set_index("t_ns")
        for t in (80, 150, 300): r[f"峰高{t}"] = q.model_lift_sa_um.get(t, np.nan)
    win = [t for t in E.index if 80 <= t <= 300 and t in d.index]
    r["|Δσz|"] = np.mean([abs(d.sz[t] - E.sz[t]) for t in win]); r["|Δ(σz/σx)|"] = np.mean([abs(d.ar[t] - E.ar[t]) for t in win])
    if ref:
        b = D[ref]
        r["σz更近帧"] = f"{sum(abs(d.sz[t]-E.sz[t]) < abs(b.sz[t]-E.sz[t]) for t in win)}/{len(win)}"
        r["σz/σx更近帧"] = f"{sum(abs(d.ar[t]-E.ar[t]) < abs(b.ar[t]-E.ar[t]) for t in win)}/{len(win)}"
        dv = [100 * (d.sx[t] / b.sx[t] - 1) for t in (150, 300, 500, 730) if t in d.index and t in b.index]
        r["σx相对参照(150/300/500/730,%)"] = "/".join(f"{x:+.1f}" for x in dv)
    rm, R100, R300, R800 = shock(p)
    r["激波log-RMSE"], r["R100"], r["R300"], r["R800"] = rm, R100, R300, R800
    rows.append(r)
er = {"工况": "实验 S4", "说明": "Chen et al. LPR 2025 Fig. S4 / Fig. 3d"}
for t in TS: er[f"σx{t}"], er[f"σz{t}"], er[f"σz/σx{t}"] = E.sx.get(t), E.sz.get(t), E.ar.get(t)
er["L500/L300"], er["L730/L300"] = E.L[500] / E.L[300], E.L[730] / E.L[300]
q = pd.read_csv(ROOT / "results/T060/high_xg4_G0wr/it2/image_v2r_t28/peak_lift.csv").set_index("t_ns")
for t in (80, 150, 300): er[f"峰高{t}"] = f"{q.exp_lift_min_um[t]:.0f}–{q.exp_lift_max_um[t]:.0f}"
er["R100"], er["R300"], er["R800"] = (float(np.interp(t - 28, ex3.t_ns, ex3.R_um)) if t - 28 <= ex3.t_ns.max() else np.nan for t in (100, 300, 800))
out = pd.DataFrame([er] + rows)
out.to_csv(Path(__file__).with_name("metrics_all.csv"), index=False, float_format="%.4g")
print(out.drop(columns=["说明"]).to_string(max_cols=80, float_format=lambda x: f"{x:.3g}"))
