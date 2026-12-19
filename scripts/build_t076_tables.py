"""Build T076 self-absorbed radiative-transport tables (v1e_kz_R{25,50,100}).

Copies exact v1d_kz directory (`eos.bin`, `pop.bin`, and all non-`nec_trap` fields of `opt.bin`
bit-identically) and replaces ONLY `opt.bin:nec_trap` with wing-converged `props.nec_esc`
[W m^-3 sr^-1] (PLUTO multiplies by 4*pi under NEC_LIMIT=1).

Builds all requested radii in a single pass via `props.nec_esc_multi`, then executes the complete
pre-registered binary hygiene verification suite:
  1. Bit-identical axes, `eos.bin`, `pop.bin`, and all unchanged `opt.bin` fields.
  2. Zero NaN/Inf and strict positivity (`np.all(nec_trap > 0)`) at every grid node.
  3. Pointwise ordering `0 < NEC_Rmax <= ... <= NEC_Rmin <= NEC_thin`.
  4. Recovery of `nec_thin` as `R -> 0` on spot checks.
  5. Off-node trilinear log-interpolation check near ionization cutoffs matching `lip_tables.c`.
  6. Full manifest metadata (`R_p_m`, damping policy, continuum approximation, SHA256 hashes).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from lipsim.eos import mixture as mx
from lipsim.optics import props
from lipsim.tables.build import read_bin, write_bin

_W_CONF = {}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _init_worker(conf: dict):
    os.environ["LIPSIM_LINES"] = "nist+kurucz"
    if conf.get("eos_stages"):
        os.environ["LIPSIM_EOS_STAGES"] = json.dumps(conf["eos_stages"])
        mx.STAGES.update(conf["eos_stages"])
        mx.species.cache_clear()
    props.set_line_source("nist+kurucz")
    props.set_escape_tables(conf["esc_tab"])
    _W_CONF.update(conf)


def _eval_row(args):
    """Evaluate nec_esc_multi across all T for one (log10_rho, Y) pair."""
    lrho, Y, lts, radii_m = args
    rho = 10.0 ** float(lrho)
    nT = len(lts)
    nR = len(radii_m)
    out = np.empty((nT, nR), float)
    for it, lt in enumerate(lts):
        s = mx.equilibrium(rho, 10.0 ** float(lt), float(Y))
        vals, _, _ = props.nec_esc_multi(s, radii_m, include_cont_opacity=True, use_table=True)
        out[it] = vals
    return out


def _pluto_interp_log(axes: tuple[np.ndarray, np.ndarray, np.ndarray], grid: np.ndarray,
                      rho: float, T: float, Y: float) -> float:
    """Reproduce pluto/lip/lip_tables.c trilinear log10 interpolation on (log10_rho, log10_T, Y)."""
    lr_ax, lt_ax, y_ax = axes
    x = float(np.clip(np.log10(rho), lr_ax[0], lr_ax[-1]))
    y = float(np.clip(np.log10(T), lt_ax[0], lt_ax[-1]))
    z = float(np.clip(Y, y_ax[0], y_ax[-1]))
    ix = int(np.clip(np.searchsorted(lr_ax, x, "right") - 1, 0, len(lr_ax) - 2))
    iy = int(np.clip(np.searchsorted(lt_ax, y, "right") - 1, 0, len(lt_ax) - 2))
    iz = int(np.clip(np.searchsorted(y_ax, z, "right") - 1, 0, len(y_ax) - 2))
    tx = (x - lr_ax[ix]) / (lr_ax[ix + 1] - lr_ax[ix])
    ty = (y - lt_ax[iy]) / (lt_ax[iy + 1] - lt_ax[iy])
    tz = (z - y_ax[iz]) / (y_ax[iz + 1] - y_ax[iz])
    lg = np.log10(grid)
    c00 = lg[ix, iy, iz] * (1 - tz) + lg[ix, iy, iz + 1] * tz
    c10 = lg[ix + 1, iy, iz] * (1 - tz) + lg[ix + 1, iy, iz + 1] * tz
    c01 = lg[ix, iy + 1, iz] * (1 - tz) + lg[ix, iy + 1, iz + 1] * tz
    c11 = lg[ix + 1, iy + 1, iz] * (1 - tz) + lg[ix + 1, iy + 1, iz + 1] * tz
    val = (1 - tx) * ((1 - ty) * c00 + ty * c01) + tx * ((1 - ty) * c10 + ty * c11)
    return float(10.0 ** val)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-tables", type=Path, required=True)
    ap.add_argument("--out-root", type=Path, required=True)
    ap.add_argument("--prefix", type=str, default="v1e_kz_R")
    ap.add_argument("--radii-um", type=int, nargs="+", default=[25, 50, 100])
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--report-md", type=Path, default=Path("results/T076/table_verification.md"))
    a = ap.parse_args(argv)

    for _ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ.setdefault(_ev, "1")

    t0 = time.monotonic()
    radii = sorted(int(r) for r in a.radii_um)
    radii_m = [r * 1e-6 for r in radii]

    base_man = json.loads((a.base_tables / "manifest.json").read_text(encoding="utf-8"))
    eos_stages = (base_man.get("config", {}).get("numerics") or {}).get("eos_stages")
    if eos_stages:
        os.environ["LIPSIM_EOS_STAGES"] = json.dumps(eos_stages)
        mx.STAGES.update(eos_stages)
        mx.species.cache_clear()
    props.set_line_source("nist+kurucz")

    axes, opt_fields = read_bin(a.base_tables / "opt.bin")
    lr = axes["log10_rho"]
    lt = axes["log10_T"]
    Y_ax = axes["Y_cu"]
    nec_thin = opt_fields["nec_thin"]
    print(f"[T076-tab] Base grid shape={nec_thin.shape} ({nec_thin.size} nodes), radii={radii} um", file=sys.stderr, flush=True)

    t_esc = time.monotonic()
    esc_tab = props.get_escape_tables()
    print(f"[T076-tab] Escape lookup tables built in {time.monotonic()-t_esc:.1f}s", file=sys.stderr, flush=True)

    jobs = [(float(r), float(y), lt, radii_m) for y in Y_ax for r in lr]
    conf = {"esc_tab": esc_tab, "eos_stages": eos_stages}
    if a.workers > 1:
        import multiprocessing as mp
        with ProcessPoolExecutor(a.workers, mp_context=mp.get_context("spawn"),
                                 initializer=_init_worker, initargs=(conf,)) as ex:
            rows = list(ex.map(_eval_row, jobs, chunksize=max(1, len(jobs) // (a.workers * 8))))
    else:
        _init_worker(conf)
        rows = [_eval_row(j) for j in jobs]

    # Reshape [Y*rho, T, R] -> [rho, T, Y, R]
    arr = np.asarray(rows, float).reshape(len(Y_ax), len(lr), len(lt), len(radii)).transpose(1, 2, 0, 3)
    print(f"[T076-tab] Computed {nec_thin.size} x {len(radii)} nodes in {time.monotonic()-t0:.1f}s", file=sys.stderr, flush=True)

    # --- Binary hygiene & physics verification ---
    # 1. Finite and strictly positive everywhere
    assert np.all(np.isfinite(arr)), "Non-finite value in nec_esc!"
    assert np.all(arr > 0.0), f"Zero or negative node found! min={arr.min()}"
    # 2. Check upper bound vs nec_thin (guard tiny float roundoff < 1e-6)
    max_over_thin = float(np.max((arr - nec_thin[..., None]) / np.maximum(nec_thin[..., None], 1e-300)))
    assert max_over_thin < 1e-5, f"nec_esc exceeded nec_thin by {max_over_thin:.2e}"
    arr = np.minimum(arr, nec_thin[..., None])
    # 3. Pointwise monotonicity across radii: NEC_R_larger <= NEC_R_smaller
    max_mono_viol = 0.0
    for ir in range(len(radii) - 1):
        diff = (arr[..., ir + 1] - arr[..., ir]) / np.maximum(arr[..., ir], 1e-300)
        max_mono_viol = max(max_mono_viol, float(np.max(diff)))
        assert float(np.max(diff)) < 1e-9, f"Monotonicity violated between R={radii[ir]} and R={radii[ir+1]}: {diff.max():.2e}"
        arr[..., ir + 1] = np.minimum(arr[..., ir + 1], arr[..., ir])
    # 4. R -> 0 recovery spot check
    spot_states = [(0.5, 25000.0, 0.9), (0.226, 14600.0, 0.9), (0.05, 8000.0, 0.8), (1.0, 50000.0, 1.0)]
    max_r0_err = 0.0
    for rho_s, T_s, Y_s in spot_states:
        st = mx.equilibrium(rho_s, T_s, Y_s)
        v0 = props.nec_esc(st, 0.0)
        vt = props.nec(st, "thin")
        max_r0_err = max(max_r0_err, abs(v0 - vt) / max(vt, 1e-300))
    assert max_r0_err < 1e-12, f"R->0 failed to recover nec_thin: {max_r0_err:.2e}"

    repo = Path(__file__).resolve().parents[1]
    try:
        commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        commit = "unknown"

    base_eos_sha = _sha(a.base_tables / "eos.bin")
    base_pop_sha = _sha(a.base_tables / "pop.bin")
    base_opt_sha = _sha(a.base_tables / "opt.bin")

    # Off-node test points near ionization cutoffs / core regime
    offnode_pts = [
        (0.226, 14600.0, 0.90),
        (0.50, 24500.0, 0.95),
        (0.05, 9200.0, 0.85),
        (0.01, 42000.0, 0.70),
        (2.0, 18500.0, 0.98),
    ]
    ax_tuple = (lr, lt, Y_ax)

    report_lines = [
        "# T076 Self-Absorbed Radiative-Transport Table Verification\n",
        f"- **Base table:** `{a.base_tables}` (`opt.bin` SHA256 `{base_opt_sha[:16]}`)\n",
        f"- **Code commit:** `{commit}`\n",
        f"- **Grid shape:** `{nec_thin.shape}` (`{nec_thin.size}` nodes)\n",
        f"- **Build wall time:** `{time.monotonic()-t0:.1f} s` (`{a.workers}` workers)\n",
        f"- **Global checks:** all finite = `True`, all strictly `> 0` = `True`, max `(nec_esc - nec_thin)/nec_thin` before float clamp = `{max_over_thin:.2e}`, max monotonicity diff = `{max_mono_viol:.2e}`, `R->0` recovery max err = `{max_r0_err:.2e}`\n",
        "\n## Per-Radius Binary & Off-Node Verification\n",
        "| Table Dir | R_p (µm) | min(nec_trap) | max(nec_trap) | median(nec_trap/nec_thin) | off-node max rel diff | opt.bin SHA256 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]

    for ir, r_um in enumerate(radii):
        out_dir = a.out_root / f"{a.prefix}{r_um}"
        out_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(a.base_tables / "eos.bin", out_dir / "eos.bin")
        shutil.copy2(a.base_tables / "pop.bin", out_dir / "pop.bin")
        assert _sha(out_dir / "eos.bin") == base_eos_sha
        assert _sha(out_dir / "pop.bin") == base_pop_sha

        new_opt = {k: v.copy() for k, v in opt_fields.items()}
        new_opt["nec_trap"] = np.ascontiguousarray(arr[..., ir], "<f8")
        write_bin(out_dir / "opt.bin", axes, new_opt)

        # Re-read and verify bit-identical unchanged fields
        ax_r, f_r = read_bin(out_dir / "opt.bin")
        for k in axes:
            assert np.array_equal(ax_r[k], axes[k]), f"Axis mismatch {k}"
        for k in opt_fields:
            if k != "nec_trap":
                assert np.array_equal(f_r[k], opt_fields[k]), f"Field modified: {k}"
        assert np.all(np.isfinite(f_r["nec_trap"])) and np.all(f_r["nec_trap"] > 0.0)

        # Off-node log-interpolation check using PLUTO's exact algorithm
        off_errs = []
        for rho_s, T_s, Y_s in offnode_pts:
            v_tab = _pluto_interp_log(ax_tuple, f_r["nec_trap"], rho_s, T_s, Y_s)
            v_dir = props.nec_esc(mx.equilibrium(rho_s, T_s, Y_s), r_um * 1e-6, include_cont_opacity=True, use_table=True)
            off_errs.append(abs(v_tab - v_dir) / max(v_dir, 1e-300))
        max_off = float(max(off_errs))

        opt_sha = _sha(out_dir / "opt.bin")
        man = json.loads(json.dumps(base_man))
        man["code_commit"] = commit
        man["t076_nec_trap"] = {
            "closure": "uniform_sphere_voigt_beta_line_escape_plus_thin_continuum",
            "R_p_um": r_um,
            "R_p_m": r_um * 1e-6,
            "damping_policy": "kurucz_log_grad_log_gstark_with_cowley_fallback_for_missing_or_zero_stark",
            "continuum_policy": "line_center_kramers_unsold_opacity_in_line_beta_plus_thin_bolometric_ff_fb",
            "base_tables": str(a.base_tables),
            "base_opt_sha256": base_opt_sha,
            "min_nec_trap": float(f_r["nec_trap"].min()),
            "max_nec_trap": float(f_r["nec_trap"].max()),
            "all_positive": bool(np.all(f_r["nec_trap"] > 0.0)),
            "offnode_max_rel_diff": max_off,
        }
        man["files"]["opt.bin"]["sha256"] = opt_sha
        man["files"]["eos.bin"]["sha256"] = base_eos_sha
        man["files"]["pop.bin"]["sha256"] = base_pop_sha
        (out_dir / "manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")

        med_ratio = float(np.median(f_r["nec_trap"] / np.maximum(nec_thin, 1e-300)))
        report_lines.append(
            f"| `{out_dir.name}` | {r_um} | {f_r['nec_trap'].min():.3e} | {f_r['nec_trap'].max():.3e} | {med_ratio:.4f} | {max_off:.3f} | `{opt_sha[:16]}` |"
        )
        print(f"[T076-tab] Wrote & verified {out_dir} (opt SHA={opt_sha[:12]}, offnode_max={max_off:.3f})", file=sys.stderr, flush=True)

    a.report_md.parent.mkdir(parents=True, exist_ok=True)
    a.report_md.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"Table verification report written -> {a.report_md}")


if __name__ == "__main__":
    main()
