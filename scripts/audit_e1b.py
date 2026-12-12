"""E1'b offline image and metric audit (PREREG_v0 'E1'b', declared 2026-12-05 before any of it was computed).

    python scripts/audit_e1b.py            -> results/audit_e1b/{audit_frames.csv, rscan.csv, summary.json, audit_e1b.png}

Bound/audit only: the declared primary metric, the adoption rule and every verdict are unchanged.
(a) face row from the frames themselves; zc and peak height re-referenced to the face (ranges over the bracket);
(b) admissible defocus-disk radius R from sigma_x(0 ns), sigma_x(730 ns) and the lower (face) edge width, with the
    model evaluated at the experiment's own noise threshold and with rows below the face (the model frame is padded
    with dark rows so the blurred light can spill below the face as in the camera); sigma_z is never used to pick R;
(c) ghost lobe by the declared criteria; experimental sigma_z with acausal rows (z > R_shock(t+28) + R) set to the
    background, with the face at the highest row of the bracket (fewest rows masked: conservative);
(d) model metrics at the experiment's per-frame threshold; unclipped brightness trend;
(e) the E6 bound (T068) at 450-740 ns, reported as an upper bound only;
(f) found while doing (b), reported as a secondary bracket: the production chain blurs the model frame and keeps only
    rows above the face (a sharp, in-focus occluding edge: light blurred below the face is lost). The S4 frames show
    light below the face (lower10 to row ~76) with a ~60 um edge, i.e. the edge is not sharp. The other optical extreme
    (no occlusion of the defocused light; frame cropped to the experiment's rows above/below the face) is evaluated
    at R = 218 um over the face-row bracket. The truth lies between the two extremes.
Same definitions as lipsim.pipeline.metrics and lipsim.image.camera.
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim.image import camera  # noqa: E402
from lipsim.pipeline import metrics as mt  # noqa: E402

OUT = ROOT / "results/audit_e1b"
T060 = ROOT / "results/T060/high_xg4_G0wr/it2/image_v2r_t28"
T068 = ROOT / "results/T068/T060_xg4_e6ub/image_v2r_t28"
PRIMARY = [80, 150, 160, 180, 200, 250, 260, 300]
R_PROD = 0.436 * 500.0          # um, production disk radius
T_REF = 300.0
CLOCK = 28.0                    # ns, pre-registered solver - plume offset (used here only to widen the causal horizon)
PAD = 16                        # rows of dark target below the face in the padded model frame (> 12 rows seen in S4)
TRANSFERRED_BRACKET = (60.4, 69.3)


def metrics_thr(img, t, um, thr_min):
    """frame_metrics with the emission-mask threshold raised to thr_min (the experiment's own 3-sigma level)."""
    img = np.asarray(img, float)
    h, w = img.shape
    B, s = mt.corner_stats(img)
    sig = img - B
    m = sig > max(mt.MASK_MIN, mt.MASK_K_SIGMA * s, thr_min)
    m = mt._largest(ndi.binary_opening(m, np.ones((3, 3), bool)))
    m = ndi.binary_dilation(m, iterations=mt.MASK_DILATE)
    wts = np.where(m, sig, 0.0)
    L = wts.sum()
    yy, xx = np.mgrid[0:h, 0:w]
    zz, xx = (h - 1 - yy) * um, xx * um
    if L <= 0:
        return dict(L=0.0, zc=np.nan, sx=np.nan, sz=np.nan)
    xc, zc = (wts * xx).sum() / L, (wts * zz).sum() / L
    return dict(L=float(L), zc=float(zc), sx=float(np.sqrt((wts * (xx - xc) ** 2).sum() / L)),
                sz=float(np.sqrt((wts * (zz - zc) ** 2).sum() / L)))


def lower_edge(img):
    """lower50 / lower10 rows of the background-subtracted row sums below the peak (scripts/exp_surface_rows.py)."""
    a = np.asarray(img, float)
    bg = np.median(np.r_[a[:3].ravel(), a[:, :3].ravel(), a[:, -3:].ravel()])
    p = np.clip(a - bg, 0, None).sum(1)
    pk = int(p.argmax())

    def cross(lv):
        for i in range(pk, len(p)):
            if p[i] < lv * p.max():
                j = i - 1
                return i - (lv * p.max() - p[i]) / (p[j] - p[i] + 1e-12)
        return np.nan
    return cross(0.5), cross(0.1)


def exp_frames():
    S = yaml.safe_load((ROOT / "data/exp/meta.yaml").read_text())["sets"]["high"]
    fr = {int(f["t_ns"]): np.asarray(Image.open(ROOT / f"data/exp/frames/high/{f['file']}").convert("L"), float)
          for f in S["frames"]}
    return fr, float(S["um_per_px"])


def model_frames(path, R_um, pad, L_ref, um):
    d = np.load(path / "frames_b_sa.npz")
    rad = {int(round(t)): x for t, x in zip(d["t_ns"], d["radiance"]) if np.isfinite(x).all()}
    out = {}
    for t, x in rad.items():
        xp = np.vstack([x, np.zeros((pad, x.shape[1]))]) if pad else x
        out[t] = camera.blur(xp, um, R_um / 0.436)
    g = camera.gain_for_reference(out[min(out, key=lambda t: abs(t - T_REF))], L_ref)
    return {t: camera.to_8bit(x, g) for t, x in out.items()}, {t: x * g for t, x in out.items()}


def shock_R(t_ns):
    s = pd.read_csv(ROOT / "data/exp/curves/fig3d_shock.csv", comment="#")
    s = s[s.fluence == "high"].groupby("t_ns", as_index=False).R_um.max().sort_values("t_ns")
    tt = np.r_[0.0, s.t_ns.to_numpy()]
    rr = np.r_[0.0, s.R_um.to_numpy()]
    if t_ns >= tt[-1]:                                  # beyond the data: last slope, never shrinking
        sl = max((rr[-1] - rr[-4]) / (tt[-1] - tt[-4]), 0.0)
        return rr[-1] + sl * (t_ns - tt[-1])
    return float(np.interp(t_ns, tt, rr))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ex, um = exp_frames()
    h = next(iter(ex.values())).shape[0]
    em = pd.read_csv(ROOT / "data/exp/metrics_high.csv").groupby("t_ns").mean(numeric_only=True)
    L_ref = float(np.interp(T_REF, em.index, em.L))
    m060 = pd.read_csv(T060 / "metrics_b_sa_high.csv").set_index("t_ns")
    times = sorted(t for t in ex if t in m060.index)
    summ = {"declared": "PREREG_v0 E1'b (bd86c70e)", "um_per_px": um}

    # (a) face row ---------------------------------------------------------------------------------------------
    edges = {t: lower_edge(ex[t]) for t in times}
    l50 = np.array([edges[t][0] for t in times])
    face_lo = float(np.nanmax(l50))                    # a blurred step's 50% point lies at or above the face
    face_hi = float(edges[0][1])                       # t = 0: emission sits on the face; its 10% point bounds it
    summ["a_face_row"] = {"internal_bracket": [face_lo, face_hi], "transferred_bracket": list(TRANSFERRED_BRACKET),
                          "note": "rows counted from the top; the face cannot lie above max(lower50) of any frame"}
    def above_face(z_from_bottom, f):
        return z_from_bottom - (h - 1 - f) * um

    # (b) admissible R ------------------------------------------------------------------------------------------
    unc = {}
    for t in (0, 730):
        vals = [metrics_thr(ex[t], t, um, k * em.noise.loc[t])["sx"] for k in (2.0, 3.0, 4.0)]
        unc[t] = (float(np.mean(vals)), float(max(np.ptp(vals) / 2, 0.03 * np.mean(vals))))
    edge_exp = float(np.nanmedian([edges[t][1] - edges[t][0] for t in times if t >= 150]))
    rows = []
    for R in np.arange(150.0, 305.0, 10.0):
        q8, _ = model_frames(T060, R, PAD, L_ref, um)
        r = {"R_um": R}
        for t in (0, 730):
            r[f"sx_{t}"] = metrics_thr(q8[t], t, um, mt.MASK_K_SIGMA * em.noise.loc[t])["sx"]
        ed = [lower_edge(q8[t]) for t in times if t >= 150 and t in q8]
        r["edge_w_rows"] = float(np.nanmedian([b - a for a, b in ed]))
        r["ok_sx"] = all(abs(r[f"sx_{t}"] - unc[t][0]) <= unc[t][1] for t in (0, 730))
        r["ok_edge"] = abs(r["edge_w_rows"] - edge_exp) <= 1.0
        sz = {t: metrics_thr(q8[t], t, um, mt.MASK_K_SIGMA * em.noise.loc[t]) for t in PRIMARY}
        r["dsz_primary"] = float(np.mean([abs(sz[t]["sz"] - np.sqrt(em.sigma_z2_um2.loc[t])) for t in PRIMARY]))
        r["dratio_primary"] = float(np.mean([abs(sz[t]["sz"] / sz[t]["sx"] - np.sqrt(em.sigma_z2_um2.loc[t] / em.sigma_x2_um2.loc[t]))
                                             for t in PRIMARY]))
        rows.append(r)
    rs = pd.DataFrame(rows)
    rs.to_csv(OUT / "rscan.csv", index=False, float_format="%.4g")
    adm = rs[rs.ok_sx & rs.ok_edge]
    summ["b_psf"] = {"exp_sx0": unc[0], "exp_sx730": unc[730], "exp_edge_w_rows_median_150_740": edge_exp,
                     "admissible_R_um": [float(adm.R_um.min()), float(adm.R_um.max())] if len(adm) else None,
                     "admissible_by_sx_only": [float(rs[rs.ok_sx].R_um.min()), float(rs[rs.ok_sx].R_um.max())] if rs.ok_sx.any() else None,
                     "rescored_at_ends": adm.iloc[[0, -1]][["R_um", "dsz_primary", "dratio_primary"]].to_dict("records") if len(adm) else None,
                     "padded_production_R218": rs.iloc[(rs.R_um - R_PROD).abs().argmin()][["R_um", "dsz_primary", "dratio_primary"]].to_dict()}

    # (c) ghost lobe and causal mask -----------------------------------------------------------------------------
    f_c = min(face_lo, TRANSFERRED_BRACKET[0])          # highest face in any bracket -> highest horizon (conservative)
    ghost, causal = [], {}
    for t in times:
        a = ex[t]
        z_hor = shock_R(t + CLOCK) + R_PROD                       # um above the face
        row_hor = f_c - z_hor / um                                # rows above this are acausal
        prof = np.median(a[:, 28:56], axis=1)                     # central columns (core +-14 px)
        B = mt.corner_stats(a)[0]
        acaus = np.arange(h) < np.floor(row_hor)
        rec = {"t_ns": t, "row_horizon": row_hor, "lobe_row": np.nan, "lobe_rel": np.nan, "valley_rel": np.nan}
        if acaus.sum() >= 3:
            i = int(np.argmax(prof[acaus]))
            lobe = prof[i] - B
            below = prof[i:int(np.ceil(row_hor)) + 1] - B if row_hor > i else np.array([lobe])
            rec.update(lobe_row=i, lobe_rel=float(lobe / (a.max() - B)), valley_rel=float(below.min() / lobe) if lobe > 0 else np.nan)
        ghost.append(rec)
        b = a.copy()
        if acaus.any():
            b[acaus] = B
        causal[t] = metrics_thr(b, t, um, 0.0)
    gd = pd.DataFrame(ghost)
    cand = gd[(gd.lobe_rel >= 0.05) & (gd.valley_rel <= 0.70)]
    fixed = cand.lobe_row.between(cand.lobe_row.median() - 2, cand.lobe_row.median() + 2) if len(cand) else []
    n_fixed = int(np.sum(fixed)) if len(cand) else 0
    summ["c_ghost"] = {"face_row_used": f_c, "frames_meeting_level_and_valley": cand.t_ns.tolist(),
                       "fixed_position_frames": n_fixed, "confirmed": n_fixed >= 5,
                       "lobe_row_median": float(cand.lobe_row.median()) if len(cand) else None}

    # (d) matched model metrics and unclipped trend ---------------------------------------------------------------
    q8p, _ = model_frames(T060, R_PROD, 0, L_ref, um)                  # production geometry, no pad
    rec = []
    for t in times:
        e_sz, e_sx = np.sqrt(em.sigma_z2_um2.loc[t]), np.sqrt(em.sigma_x2_um2.loc[t])
        mm = metrics_thr(q8p[t], t, um, mt.MASK_K_SIGMA * em.noise.loc[t])
        rec.append({"t_ns": t, "exp_sz_declared": e_sz, "exp_sz_causal": causal[t]["sz"], "exp_sx": e_sx,
                    "model_sz_declared": np.sqrt(m060.sigma_z2_um2.loc[t]), "model_sz_noise_matched": mm["sz"],
                    "model_sx_declared": np.sqrt(m060.sigma_x2_um2.loc[t]),
                    "exp_zc_above_face_lo": above_face(em.zc_um.loc[t], face_hi), "exp_zc_above_face_hi": above_face(em.zc_um.loc[t], TRANSFERRED_BRACKET[0]),
                    "model_zc_above_face": m060.zc_um.loc[t] + 0.5 * um,
                    "exp_L_rel": em.L.loc[t] / em.L.loc[300], "model_L8_rel": m060.L.loc[t] / m060.L.loc[300],
                    "model_Lrad_rel": m060.L_radiance.loc[t] / m060.L_radiance.loc[300]})
    fd = pd.DataFrame(rec).set_index("t_ns")
    P = fd.loc[PRIMARY]
    late = fd.index >= 150
    summ["primary_window"] = {
        "dsz_declared": float((P.model_sz_declared - P.exp_sz_declared).abs().mean()),
        "dsz_exp_causal": float((P.model_sz_declared - P.exp_sz_causal).abs().mean()),
        "dsz_noise_matched": float((P.model_sz_noise_matched - P.exp_sz_declared).abs().mean()),
        "dsz_causal_and_matched": float((P.model_sz_noise_matched - P.exp_sz_causal).abs().mean())}
    summ["d_brightness"] = {
        "logrmse_L8_all": float(np.sqrt(np.mean(np.log(fd.model_L8_rel / fd.exp_L_rel) ** 2))),
        "logrmse_Lrad_all": float(np.sqrt(np.mean(np.log(fd.model_Lrad_rel / fd.exp_L_rel) ** 2))),
        "logrmse_L8_ge150": float(np.sqrt(np.mean(np.log(fd.model_L8_rel / fd.exp_L_rel)[late] ** 2))),
        "tau_exp_ns": mt.decay_time(fd.index.to_numpy(), fd.exp_L_rel.to_numpy())[0],
        "tau_model_ns": mt.decay_time(fd.index.to_numpy(), fd.model_L8_rel.to_numpy())[0]}
    summ["a_zc_gap_300ns_um"] = [float(P.exp_zc_above_face_lo.loc[300] - P.model_zc_above_face.loc[300]),
                                 float(P.exp_zc_above_face_hi.loc[300] - P.model_zc_above_face.loc[300])]

    # (e) T068 late tail ------------------------------------------------------------------------------------------
    m068 = pd.read_csv(T068 / "metrics_b_sa_high.csv").set_index("t_ns")
    tl = [t for t in times if t >= 450]
    summ["e_T068_late_bound"] = {str(t): {"exp_sz": float(fd.exp_sz_declared.loc[t]), "T060_sz": float(fd.model_sz_declared.loc[t]),
                                          "E6bound_sz": float(np.sqrt(m068.sigma_z2_um2.loc[t]))} for t in tl}
    summ["e_L730_L300"] = {"exp": float(em.L.loc[730] / em.L.loc[300]), "T060": float(m060.L.loc[730] / m060.L.loc[300]),
                           "E6bound": float(m068.L.loc[730] / m068.L.loc[300])}

    # (f) bottom-boundary bracket --------------------------------------------------------------------------------
    d = np.load(T060 / "frames_b_sa.npz")
    rad = {int(round(t)): x for t, x in zip(d["t_ns"], d["radiance"]) if np.isfinite(x).all()}
    fb = {"production_sharp_occluder": summ["primary_window"]["dsz_declared"]}
    for face in (TRANSFERRED_BRACKET[0], face_lo, face_hi):
        below = int(round((h - 1) - face))
        fr = {}
        for t, x in rad.items():
            xp = np.vstack([x, np.zeros((below + 20, x.shape[1]))])
            fr[t] = camera.blur(xp, um, R_PROD / 0.436)[: x.shape[0] + below][-h:]
        g = camera.gain_for_reference(fr[min(fr, key=lambda t: abs(t - T_REF))], L_ref)
        q = {t: camera.to_8bit(x, g) for t, x in fr.items()}
        szm = {t: metrics_thr(q[t], t, um, mt.MASK_K_SIGMA * em.noise.loc[t])["sz"] for t in PRIMARY}
        fb[f"no_occlusion_face_row_{face:.2f}"] = {
            "dsz_primary": float(np.mean([abs(szm[t] - np.sqrt(em.sigma_z2_um2.loc[t])) for t in PRIMARY])),
            "sz80": szm[80], "sz300": szm[300]}
    summ["f_bottom_boundary_bracket_R218"] = fb

    fd.join(gd.set_index("t_ns")).to_csv(OUT / "audit_frames.csv", float_format="%.4g")
    (OUT / "summary.json").write_text(json.dumps(summ, indent=2, default=float))
    figure(fd, rs, edge_exp, unc)
    print(json.dumps(summ, indent=2, default=float))


def figure(fd, rs, edge_exp, unc):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",):
        try:
            font_manager.fontManager.addfont(f)
            plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
        except Exception:
            pass
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    t = fd.index.to_numpy()
    a = ax[0]
    a.plot(t, fd.exp_sz_declared, "k-o", ms=3, label="实验 σz（原定义）")
    a.plot(t, fd.exp_sz_causal, "k--s", ms=3, mfc="none", label="实验 σz（去掉因果视界外的光）")
    a.plot(t, fd.model_sz_declared, "C0-o", ms=3, label="T060 σz（原定义）")
    a.plot(t, fd.model_sz_noise_matched, "C0--s", ms=3, mfc="none", label="T060 σz（按实验噪声门限）")
    a.axvspan(80, 300, color="0.92", zorder=0)
    a.set(xlabel="t (ns)", ylabel="σz (µm)", title="(c)(d) 纵向宽度")
    a.legend(fontsize=7)
    a = ax[1]
    a.plot(rs.R_um, rs.sx_0, "C1-o", ms=3, label="模型 σx(0 ns)")
    a.plot(rs.R_um, rs.sx_730, "C2-o", ms=3, label="模型 σx(730 ns)")
    for tt, c in ((0, "C1"), (730, "C2")):
        a.axhspan(unc[tt][0] - unc[tt][1], unc[tt][0] + unc[tt][1], color=c, alpha=0.15)
    a.axvline(R_PROD, color="k", lw=0.8, ls=":")
    a2 = a.twinx()
    a2.plot(rs.R_um, rs.edge_w_rows, "C3-^", ms=3, label="模型靶面边缘宽度")
    a2.axhspan(edge_exp - 1, edge_exp + 1, color="C3", alpha=0.12)
    a2.set_ylabel("lower10−lower50（行）")
    a.set(xlabel="散焦盘半径 R (µm)", ylabel="σx (µm)", title="(b) 只用 σx 与靶面边缘约束 R")
    a.legend(fontsize=7, loc="upper left")
    a = ax[2]
    a.semilogy(t, fd.exp_L_rel, "k-o", ms=3, label="实验 L/L300（8 位）")
    a.semilogy(t, fd.model_L8_rel, "C0-o", ms=3, label="T060 L/L300（8 位）")
    a.semilogy(t, fd.model_Lrad_rel, "C0:", label="T060 未截断辐亮度")
    a.set(xlabel="t (ns)", title="(d) 亮度趋势")
    a.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "audit_e1b.png", dpi=150)


if __name__ == "__main__":
    main()
