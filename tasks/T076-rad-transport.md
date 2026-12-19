# T076 — Self-Absorbed Kurucz+NIST Radiative-Transport NEC (Stage 1 Fixed-Source Matrix)

**Status:** Pre-registered in `docs/PREREG_v0.md` (`## P2-rad (T076)`), independent physics review completed (`Modify -> incorporated before launch`).

## Objective
Test single-factor self-absorbed Kurucz+NIST radiative cooling (`opt.bin:nec_trap` under `NEC_LIMIT = 1`) against the thin-cooling Kurucz baseline on fixed, SHA256-verified historical target sources (`T072 PE it8` and `T071 C it5`), using a benchmark-selected closure length `R_p` frozen strictly from the `T074` 3D axisymmetric ray benchmark before any `T076` hydro run.

## Compute Budget (48 Free Physical Cores Alongside 16-Rank `T075`)
- **DO NOT touch or stop running `T075` (16 MPI ranks).**
- Steps 1–2 (`select_t076_radius.py` + `build_t076_tables.py`): ~5–8 min wall time total on 32–48 workers.
- Step 3 (`T076_stage1.yaml`): 3 members × 16 MPI ranks = 48 cores in parallel (`--max-cores 48`), ~1.5–2 h wall time to 800 ns.
- Step 4: `v3_rim_kz --filters b` imaging on all 3 Stage 1 members (~28 min each, runnable in parallel with 16 workers each = 48 cores -> ~30 min total!).

## Exact Execution Sequence

### Step 1 — Frozen-Field Matched Radius Selection (~3 min, 32 workers)
Run against `T072/high_xg4pe_C_G0wr/it8` and `results/T074/rad_bench_PE_it8.csv`:
```powershell
python scripts/select_t076_radius.py `
  --run-dir D:/sim_runs/T072/high_xg4pe_C_G0wr/it8 `
  --tables D:/sim_runs/tables/v1d_kz `
  --bench-csv results/T074/rad_bench_PE_it8.csv `
  --radii-um 25 50 100 `
  --workers 32 `
  --out-dir results/T076
```
**Checks:**
- Confirm `ovlp_noC_gt_iso_violations == []` (`ovlp_noC <= iso` on the wing-converged unified grid).
- Record `primary_R_um`, `bracket_R_um`, `ranking_reversed_on_refinement`, and cell-integrated continuum shares in `results/T076/radius_selection.{csv,md,json}`.
- Commit & push `results/T076/radius_selection.*` before launching hydro!

### Step 2 — Build & Verify Self-Absorbed Tables `v1e_kz_R{25,50,100}` (~2–4 min, 48 workers)
Builds all three radii in a single pass so pointwise ordering `0 < NEC_100 <= NEC_50 <= NEC_25 <= NEC_thin` is verified across all 181,440 nodes:
```powershell
python scripts/build_t076_tables.py `
  --base-tables D:/sim_runs/tables/v1d_kz `
  --out-root D:/sim_runs/tables `
  --radii-um 25 50 100 `
  --workers 48 `
  --report-md results/T076/table_verification.md
```
**Required binary hygiene assertions (enforced by script):**
- `eos.bin`, `pop.bin`, and all non-`nec_trap` fields in `opt.bin` bit-identical to `v1d_kz`.
- Zero NaN/Inf, strictly `nec_trap > 0` at every node (preserving PLUTO log interpolation).
- `0 < NEC_100 <= NEC_50 <= NEC_25 <= NEC_thin` at every node, `R -> 0` recovers `nec_thin`.
- Off-node log-interpolation check near ionization cutoffs and full manifest hashes recorded.

### Step 3 — Generate Stage 1 Batch & Launch 3×16 = 48-Core Fixed-Source Matrix
```powershell
python scripts/make_t076_stage1_batch.py `
  --selection-json results/T076/radius_selection.json `
  --out configs/batches/T076_stage1.yaml `
  --procs 16
python -m lipsim.batch configs/batches/T076_stage1.yaml --max-cores 48
```
Members (each uses bit-identical SHA256-verified historical `target_source.bin`, `source_meta.json`, `melt_history.csv` recorded in `fixed_source_manifest.json`):
1. `PE_it8_R{primary}` (`v1rsxgpe_high`, `G0wr`, `nec: trap`, `tables: v1e_kz_R{primary}`, source from `T072/high_xg4pe_C_G0wr/it8/source`)
2. `PE_it8_R{bracket}` (`v1rsxgpe_high`, `G0wr`, `nec: trap`, `tables: v1e_kz_R{bracket}`, source from `T072/high_xg4pe_C_G0wr/it8/source`)
3. `C_it5_R{primary}` (`v1rsxgbd_high`, `G0wr`, `nec: trap`, `tables: v1e_kz_R{primary}`, source from `T071/high_xg4bd_C_G0wr/it5/source`)

### Step 4 — Stage 1 Diagnostics, `v3_rim_kz --filters b` Imaging, Frames & Report
Once all 3 members reach `800 ns` (`returncode == 0`):
1. Run `lipsim.image.run` (`configs/imaging/v3_rim_kz.yaml --filters b --t-offset-ns 28 --workers 16`) on each member (output `image_v3r_t28` under each run dir), using the corresponding `v1e_kz_R*` table (identical `eos.bin`/`pop.bin` to `v1d_kz`).
2. Extract and report for every member (comparing against `T072 PE it8` thin and `T071 C it5` thin):
   - `budget.csv`: `E_gas_abs`, `E_gas_abs/E_inc`, `E_rad`, `E_rad_limited`, admitted & suppressed PE mass (`M_pe` / live wall-pressure gate), radiative power in clamped cells;
   - Shock log-RMSE on the 21 Fig. 3d points at `+28 ns`;
   - `metrics_b_sa_high.csv`: `L_rad(300)` (pre-gain), `L730/L300`, `tau_L(300–630)`, `L trend log-RMSE (>= 150 ns & all)`, median `sigma_x`, `sigma_z/sigma_x` (80–300 ns), `n_sat` at `70, 80, 150, 160, 180, 200, 250, 260 ns` (and `0–60 ns` diagnostic);
   - Frame-by-frame comparison PNGs (`results/figures/frames_T076_stage1_{early,late}.png`) + scorecard (`results/P1/scorecard_T076_stage1.md`) + `tasks/T076.report.md` + `handoff/to_claude/T076_stage1_done.md`.

### Stop & Stage 2 Handoff Rule
- Do **NOT** launch Stage 2 recoupling automatically before Stage 1 report & frames are committed and reviewed, and **NEVER** change `primary_R_um` based on Stage 1 camera appearance. Stage 2 recoupling will use the frozen-field `primary_R_um` only.
