"""T076 pre-registered frozen-field radius selection (PREREG_v0 'P2-rad (T076)').

Performs:
  1. Wing-converged isolated vs unified-grid overlap check at the 6 T074 representative states
     (verifying ovlp_noC <= iso and reporting continuum shares).
  2. Matched cell-by-cell core escape ratios at R_p in {25, 50, 100} um on the exact same Y > 0.5
     mask, coarse (20 x 24) fields, and selected lines as the T074 static core rays (continuum off).
  3. Wing/grid refinement ranking check (2x finer (40 x 48) coarse mesh + direct high-res quadrature).
  4. Full-grid, all-line, continuum-on production estimate and cell-integrated continuum share.
  5. Applies the pre-registered RMS log-discrepancy rule over {150, 200, 328, 500} ns against
     ray_static_esc_core to lock primary_R_um and bracket_R_um (frozen before any T076 hydro run).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from lipsim import params as P
from lipsim.eos import mixture as mx
from lipsim.image import forward as fw
from lipsim.image.run import snapshot_fields
from lipsim.io import pluto
from lipsim.optics import props

# Reuse exact field coarsening and overlap helper from rad_transport_bench
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rad_transport_bench as rtb  # noqa: E402

K_B = P.get("k_B")
H = P.get("h")
C = P.get("c")
E_CH = P.get("e")

_W_STATE = {}


def _init_worker(st):
    props.set_line_source("nist+kurucz")
    props.set_escape_tables(st["esc_tab"])
    _W_STATE.update(st)


def _eval_full_cells_chunk(args):
    """Evaluate production nec_esc_multi (all lines + line-center cont opacity + thin cont) on a chunk of full-grid core cells."""
    rhos, Ts, Ys, dVs, radii_m = args
    nR = len(radii_m)
    P_esc = np.zeros(nR, float)
    P_thin_lines = 0.0
    P_cont = 0.0
    for rho, T, Y, dV in zip(rhos, Ts, Ys, dVs):
        s = mx.equilibrium(float(rho), float(T), float(Y))
        vals, tl, cn = props.nec_esc_multi(s, radii_m, include_cont_opacity=True, use_table=True)
        w = 4.0 * np.pi * float(dV)
        P_esc += vals * w
        P_thin_lines += tl * w
        P_cont += cn * w
    return P_esc, P_thin_lines, P_cont


def _matched_cell_escape(re_c, ze_c, T_c, ne_c, dchi_c, Y_c, nQ_map, flat_lines, sel_idx, radii_um, use_table=True):
    """Cell-by-cell core escape ratio on the exact same coarse fields, Y_c > 0.5 mask, and selected lines (continuum off)."""
    dV_c = np.pi * np.diff(re_c ** 2)[None, :] * np.diff(ze_c)[:, None]
    core = Y_c > 0.5
    if not np.any(core):
        return {r: np.nan for r in radii_um}, 0.0
    T_k = T_c[core]
    ne_k = ne_c[core]
    dchi_k = dchi_c[core]
    dV_k = dV_c[core]
    radii_m = [r * 1e-6 for r in radii_um]
    P_thin = 0.0
    P_esc = {r: 0.0 for r in radii_um}
    for idx in sel_idx:
        el, z, wl, A, Ei, Ek, gi, gk, lgr, lgs, chi_z, mass = flat_lines[idx]
        nq_k = nQ_map[(el, z)][core]
        alive = Ek < (chi_z - (z + 1) * dchi_k)
        if not np.any(alive):
            continue
        nu0 = C / wl
        Ta = T_k[alive]; nea = ne_k[alive]; nqa = nq_k[alive]; dVa = dV_k[alive]
        n_u = nqa * gk * np.exp(-Ek * E_CH / (K_B * Ta))
        n_l = nqa * gi * np.exp(-Ei * E_CH / (K_B * Ta))
        p_cell = (H * nu0) * A * n_u * dVa
        p_sum = float(np.sum(p_cell))
        if p_sum <= 0.0:
            continue
        P_thin += p_sum
        x_hnu = H * nu0 / (K_B * Ta)
        kint = (wl ** 2 / (8.0 * np.pi)) * A * (gk / gi) * n_l * (-np.expm1(-x_hnu))
        dnu_D = np.sqrt(2.0 * K_B * Ta / mass) / wl
        kap_D = kint / (np.sqrt(np.pi) * dnu_D)
        gL, _ = props.line_gamma_L_hz(np.full_like(Ta, lgr), np.full_like(Ta, lgs), Ek, chi_z, z, nea, Ta)
        av = gL / dnu_D
        for r_um, r_m in zip(radii_um, radii_m):
            if use_table:
                esc = props.sphere_escape_factor_fast(kap_D * r_m, av, None)
            else:
                esc = props.sphere_escape_factor(kap_D * r_m, av, None, n_grid=320, s_max=21.0)
            P_esc[r_um] += float(np.sum(p_cell * esc))
    return {r: P_esc[r] / max(P_thin, 1e-300) for r in radii_um}, P_thin


def _build_coarse_and_lines(r_edges, z_edges, rho, T, Y, tab, entries, nr_c, nz_c):
    hot = T > 3000.0
    rc = 0.5 * (r_edges[:-1] + r_edges[1:])
    zc = 0.5 * (z_edges[:-1] + z_edges[1:])
    rmax_box = min(float(r_edges[-1]), (float(rc[hot.any(0)].max()) if hot.any() else 200e-6) + 150e-6)
    zmax_box = min(float(z_edges[-1]), (float(zc[hot.any(1)].max()) if hot.any() else 200e-6) + 150e-6)
    re_c, ze_c, rho_c = rtb._coarsen_field(r_edges, z_edges, rho, nr_c, nz_c, rmax_box, zmax_box)
    _, _, T_c = rtb._coarsen_field(r_edges, z_edges, T, nr_c, nz_c, rmax_box, zmax_box)
    _, _, Y_c = rtb._coarsen_field(r_edges, z_edges, Y, nr_c, nz_c, rmax_box, zmax_box)
    T_c = np.maximum(T_c, 300.0)
    rho_c = np.maximum(rho_c, 1e-6)
    Y_c = np.clip(Y_c, 0.0, 1.0)
    ne_c = tab("ne", rho_c, T_c, Y_c)
    dchi_c = tab("dchi_eV", rho_c, T_c, Y_c) if "dchi_eV" in tab.f else np.zeros_like(T_c)
    dV_c = np.pi * np.diff(re_c ** 2)[None, :] * np.diff(ze_c)[:, None]
    nQ_map = {}
    flat_lines = []
    thin_pow = []
    for el, z, wl, A, Ei, Ek, gi, gk, lgr, lgs, chi_z, mass in entries:
        key = (el, z)
        if key not in nQ_map:
            nQ_map[key] = tab(f"nQ_{el}{z}", rho_c, T_c, Y_c)
        nq = nQ_map[key]
        for j in range(len(wl)):
            alive = Ek[j] < (chi_z - (z + 1) * dchi_c)
            if not np.any(alive):
                continue
            nu = C / wl[j]
            p = float(np.sum(np.where(alive, H * nu * A[j] * nq * gk[j] * np.exp(-Ek[j] * E_CH / (K_B * T_c)), 0.0) * dV_c))
            if p > 0:
                flat_lines.append((el, z, float(wl[j]), float(A[j]), float(Ei[j]), float(Ek[j]),
                                   float(gi[j]), float(gk[j]), float(lgr[j]), float(lgs[j]), float(chi_z), float(mass)))
                thin_pow.append(p)
    thin_pow = np.array(thin_pow)
    ord_l = np.argsort(thin_pow)[::-1]
    cum_l = np.cumsum(thin_pow[ord_l]) / max(thin_pow.sum(), 1e-300)
    n95 = min(int(np.searchsorted(cum_l, 0.95)) + 1, 600)
    sel_idx = ord_l[:n95].tolist()
    return re_c, ze_c, T_c, ne_c, dchi_c, Y_c, nQ_map, flat_lines, sel_idx


def _rms_log(pred, ref):
    p = np.asarray(pred, float)
    r = np.asarray(ref, float)
    return float(np.sqrt(np.mean((np.log(p) - np.log(r)) ** 2)))


def _choose_primary_and_bracket(rms_by_r: dict[int, float], radii: list[int]) -> tuple[int, int]:
    primary = min(radii, key=lambda r: rms_by_r[r])
    idx = radii.index(primary)
    adj = []
    if idx > 0:
        adj.append(radii[idx - 1])
    if idx < len(radii) - 1:
        adj.append(radii[idx + 1])
    bracket = min(adj, key=lambda r: rms_by_r[r])
    return primary, bracket


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--bench-csv", type=Path, required=True)
    ap.add_argument("--radii-um", type=int, nargs="+", default=[25, 50, 100])
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out-dir", type=Path, default=Path("results/T076"))
    ap.add_argument("--skip-full-grid", action="store_true", help="Skip full-grid all-line production estimate")
    a = ap.parse_args(argv)

    for _ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ.setdefault(_ev, "1")

    t0_all = time.monotonic()
    radii = sorted(int(r) for r in a.radii_um)
    radii_m = [r * 1e-6 for r in radii]
    bench = pd.read_csv(a.bench_csv)

    props.set_line_source("nist+kurucz")
    esc_tab = props.get_escape_tables()
    entries = rtb._load_all_lines()

    g = pluto.read_grid(a.run_dir / "grid.out")
    idx = pluto.read_index(a.run_dir / "dbl.out")
    snap_t = np.array([t for _, t, *_ in idx])
    r_edges = g.x1_edges * 1e-6
    z_edges = g.x2_edges * 1e-6
    dV = np.pi * np.diff(r_edges ** 2)[None, :] * np.diff(z_edges)[:, None]
    tab = fw.Tables(str(a.tables), trace_linear=True)

    rows = []
    ovlp_violations = []
    import multiprocessing as mp

    for _, brow in bench.iterrows():
        t_req = float(brow["t_ns"])
        k = int(np.argmin(np.abs(snap_t - t_req)))
        n_snap, t_actual = idx[k][0], float(idx[k][1])
        _, rho, T, Y = snapshot_fields(a.run_dir, n_snap, g, str(a.tables))
        T = np.maximum(T, 300.0)
        core = Y > 0.5
        mcu = (rho * Y * dV)[core]
        T_mw = float((mcu * T[core]).sum() / max(mcu.sum(), 1e-300))
        rho_mw = float((mcu * rho[core]).sum() / max(mcu.sum(), 1e-300))
        Y_mw = float((mcu * Y[core]).sum() / max(mcu.sum(), 1e-300))

        # 1. Wing-converged overlap check at representative state
        ov = rtb._sphere_overlap_check(rho_mw, T_mw, Y_mw, entries, R_list_um=tuple(radii))
        for r in radii:
            if ov[f"ovlp_noC_R{r}"] > ov[f"iso_R{r}"] + 2e-3:
                ovlp_violations.append((t_actual, r, ov[f"iso_R{r}"], ov[f"ovlp_noC_R{r}"]))

        # 2. Exact matched cell-by-cell escape on (20x24) coarse grid (continuum off)
        c20 = _build_coarse_and_lines(r_edges, z_edges, rho, T, Y, tab, entries, 20, 24)
        esc_match, P_core_sel_thin = _matched_cell_escape(*c20, radii, use_table=True)

        # 3. Wing/grid refinement check: direct high-res quadrature on 20x24 + 2x finer (40x48) coarse grid
        esc_hiq, _ = _matched_cell_escape(*c20, radii, use_table=False)
        c40 = _build_coarse_and_lines(r_edges, z_edges, rho, T, Y, tab, entries, 40, 48)
        esc_fine, _ = _matched_cell_escape(*c40, radii, use_table=True)

        # 4. Full-grid, all-line, continuum-on production estimate + cell-integrated continuum share
        full_esc = {r: np.nan for r in radii}
        full_cont_share = np.nan
        if not a.skip_full_grid:
            # Evaluate on all emitting core cells (T > 2000 K & Y > 0.5)
            em = core & (T > 2000.0)
            rr_f = rho[em]; TT_f = T[em]; YY_f = Y[em]; dV_f = dV[em]
            n_cells = len(rr_f)
            nw = max(1, min(a.workers, n_cells))
            chunks = [(rr_f[i::nw], TT_f[i::nw], YY_f[i::nw], dV_f[i::nw], radii_m) for i in range(nw)]
            P_esc_tot = np.zeros(len(radii), float)
            P_tl_tot = 0.0
            P_cn_tot = 0.0
            if nw > 1:
                with ProcessPoolExecutor(nw, mp_context=mp.get_context("spawn"),
                                         initializer=_init_worker, initargs=({"esc_tab": esc_tab},)) as ex:
                    for pe, ptl, pcn in ex.map(_eval_full_cells_chunk, chunks):
                        P_esc_tot += pe; P_tl_tot += ptl; P_cn_tot += pcn
            else:
                for ch in chunks:
                    pe, ptl, pcn = _eval_full_cells_chunk(ch)
                    P_esc_tot += pe; P_tl_tot += ptl; P_cn_tot += pcn
            P_thin_tot = P_tl_tot + P_cn_tot
            full_cont_share = P_cn_tot / max(P_thin_tot, 1e-300)
            for ir, r in enumerate(radii):
                full_esc[r] = P_esc_tot[ir] / max(P_thin_tot, 1e-300)

        row = {
            "t_ns": t_actual,
            "ray_static_esc_core": float(brow["ray_static_esc_core"]),
            "ray_doppler_esc_core": float(brow["ray_doppler_esc_core"]),
            "cont_share_rep_state": float(ov["cont_share_thin"]),
            "cont_share_core_cells": float(full_cont_share),
            "cowley_frac": float(ov["cowley_frac"]),
            "P_core_sel_thin_W": float(P_core_sel_thin),
        }
        for r in radii:
            row[f"cell_match_R{r}"] = esc_match[r]
            row[f"cell_hiq_R{r}"] = esc_hiq[r]
            row[f"cell_fine40x48_R{r}"] = esc_fine[r]
            row[f"full_prod_R{r}"] = full_esc[r]
            row[f"rep_iso_R{r}"] = float(ov[f"iso_R{r}"])
            row[f"rep_ovlp_noC_R{r}"] = float(ov[f"ovlp_noC_R{r}"])
            row[f"rep_ovlp_lineC_R{r}"] = float(ov[f"ovlp_lineC_R{r}"])
            row[f"rep_ovlp_C_R{r}"] = float(ov[f"ovlp_C_R{r}"])
        rows.append(row)
        print(f"[T076-sel] t={t_actual:5.1f}ns ray_stat={row['ray_static_esc_core']:.3f} "
              f"cell_match={{{', '.join(f'{r}:{esc_match[r]:.3f}' for r in radii)}}} "
              f"full_prod={{{', '.join(f'{r}:{full_esc[r]:.3f}' for r in radii)}}} "
              f"cont_cell={100*full_cont_share:.2f}% elapsed={time.monotonic()-t0_all:.1f}s",
              file=sys.stderr, flush=True)

    df = pd.DataFrame(rows)
    # Pre-registered selection window: {150, 200, 328, 500} ns (t_ns >= 140)
    win = df[df["t_ns"] >= 140.0]
    assert len(win) == 4, f"Expected 4 selection snapshots (150, 200, 328, 500 ns), got {win['t_ns'].tolist()}"

    rms_static_match = {r: _rms_log(win[f"cell_match_R{r}"], win["ray_static_esc_core"]) for r in radii}
    rms_doppler_match = {r: _rms_log(win[f"cell_match_R{r}"], win["ray_doppler_esc_core"]) for r in radii}
    rms_all6_static = {r: _rms_log(df[f"cell_match_R{r}"], df["ray_static_esc_core"]) for r in radii}
    rms_hiq = {r: _rms_log(win[f"cell_hiq_R{r}"], win["ray_static_esc_core"]) for r in radii}
    rms_fine = {r: _rms_log(win[f"cell_fine40x48_R{r}"], win["ray_static_esc_core"]) for r in radii}

    primary, bracket = _choose_primary_and_bracket(rms_static_match, radii)
    primary_hiq, _ = _choose_primary_and_bracket(rms_hiq, radii)
    primary_fine, _ = _choose_primary_and_bracket(rms_fine, radii)
    ranking_reversed = (primary_hiq != primary) or (primary_fine != primary)

    a.out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = a.out_dir / "radius_selection.csv"
    json_path = a.out_dir / "radius_selection.json"
    md_path = a.out_dir / "radius_selection.md"

    df.to_csv(csv_path, index=False, float_format="%.6g")
    summary = {
        "run_dir": str(a.run_dir),
        "tables": str(a.tables),
        "bench_csv": str(a.bench_csv),
        "selection_times_ns": [float(t) for t in win["t_ns"]],
        "candidate_radii_um": radii,
        "primary_R_um": primary,
        "bracket_R_um": bracket,
        "rms_log_static_4pt": {str(k): v for k, v in rms_static_match.items()},
        "rms_log_doppler_4pt": {str(k): v for k, v in rms_doppler_match.items()},
        "rms_log_static_all6": {str(k): v for k, v in rms_all6_static.items()},
        "rms_log_hiq_4pt": {str(k): v for k, v in rms_hiq.items()},
        "rms_log_fine40x48_4pt": {str(k): v for k, v in rms_fine.items()},
        "primary_hiq_R_um": primary_hiq,
        "primary_fine40x48_R_um": primary_fine,
        "ranking_reversed_on_refinement": ranking_reversed,
        "ovlp_noC_gt_iso_violations": ovlp_violations,
        "elapsed_s": round(time.monotonic() - t0_all, 1),
    }
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Build readable markdown report
    cols_main = ["t_ns", "ray_static_esc_core", "ray_doppler_esc_core"] + \
                [f"cell_match_R{r}" for r in radii] + [f"full_prod_R{r}" for r in radii] + \
                ["cont_share_rep_state", "cont_share_core_cells"]
    cols_ovlp = ["t_ns"] + [c for r in radii for c in (f"rep_iso_R{r}", f"rep_ovlp_noC_R{r}", f"rep_ovlp_lineC_R{r}", f"rep_ovlp_C_R{r}")]
    md = [
        "# T076 Pre-Registered Frozen-Field Radius Selection\n",
        f"- **Selected Primary closure length:** `R_p = {primary} µm`\n",
        f"- **Selected Bracket closure length:** `R_p = {bracket} µm`\n",
        f"- **Refinement stability check:** hi-quad primary = `{primary_hiq} µm`, 40×48 grid primary = `{primary_fine} µm` (`ranking_reversed = {ranking_reversed}`)\n",
        f"- **Wing-converged overlap monotonicity (`ovlp_noC <= iso`):** `{'PASS (0 violations)' if not ovlp_violations else f'FAIL ({len(ovlp_violations)} violations)'}`\n",
        "\n## Pre-Registered RMS Log Discrepancy Summary\n",
        "| Candidate R_p (µm) | RMS log vs static (150–500 ns, PRIMARY) | RMS log vs Doppler (150–500 ns) | RMS log vs static (all 6) | RMS log hi-quad (150–500 ns) | RMS log 40×48 (150–500 ns) |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in radii:
        tag = " **(PRIMARY)**" if r == primary else (" **(BRACKET)**" if r == bracket else "")
        md.append(f"| {r}{tag} | {rms_static_match[r]:.4f} | {rms_doppler_match[r]:.4f} | {rms_all6_static[r]:.4f} | {rms_hiq[r]:.4f} | {rms_fine[r]:.4f} |")
    md += [
        "\n## Snapshot-by-Snapshot Matched Cell-by-Cell vs Production Estimates\n",
        df[cols_main].to_markdown(index=False, floatfmt=".4f"),
        "\n\n## Wing-Converged Representative-State Isolated vs Overlap Check\n",
        df[cols_ovlp].to_markdown(index=False, floatfmt=".4f"),
        "\n",
    ]
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"Selection complete: PRIMARY={primary} um, BRACKET={bracket} um -> {md_path}")
    if ovlp_violations:
        print(f"WARNING: overlap monotonicity violations: {ovlp_violations}", file=sys.stderr)


if __name__ == "__main__":
    main()
