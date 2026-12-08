# Phase 0 handoff: T072 it8 v3_rim_kz imaging (frames first) + zero-PLUTO diagnostics

Priority: top. Utilize the ~32 freed physical cores (respecting the 64 physical-core cap; do **not** stop or disturb the running 32-rank `T072_retry2 G0wrr it6` solver). No physics, solver, or case-input changes.

## 1. T072 it6 / it7 / it8 Picard & budget summary (fast, < 2 min)
Read `source_meta.json`, `budget.csv`, and `grid.out` / `dbl` for `high_xg4pe_C_G0wr` and `high_xg4bdpe_C_G0wr` across `it6`, `it7`, and `it8` (once each member reaches `t_ns == 800`, rc=0).
Write `results/T072/it6_it8_summary.md` containing:
- Target-model vs PLUTO target absorption (`abs_J`, relative diff `%`), vaporised Knight mass + `pe_mass_kg` (`source_meta`), mass change vs previous iteration (`%`);
- PLUTO 800 ns `E_inc`, `E_gas_abs` (and `%` of `E_inc`), `E_esc`, `E_rad`, `E_wall`, `M_Cu`, `M_pe`, `M_pe_suppressed`;
- Axial shock at solver 100 / 200 / 300 ns and peak `T` at 60 / 100 ns;
- Axis `p_wall(t, r=0)` summary over 20–120 ns (peak and fraction of cap-plateau time where `p_wall >= 202.85 MPa`).

## 2. Production `v3_rim_kz` imaging of T072 it8 — FRAMES FIRST (16 + 16 workers <= 32 free cores)
Once each `it8` G0wr member is verified complete at 800 ns (`pe` is already at 800 ns; start `bdpe` as soon as it reaches 800 ns, or run `T071 B it5` in the second 16-worker slot first if `bdpe` is still running):
- Run production imaging with `configs/imaging/v3_rim_kz.yaml`, `--tables D:/sim_runs/tables/v1d_kz`, `--series high`, `--t-offset-ns 28`, `--workers 16`:
  - `results/T072/v3_high_xg4pe_C_G0wr_it8/image_v3r_t28`
  - `results/T072/v3_high_xg4bdpe_C_G0wr_it8/image_v3r_t28`
- Extract `shock_track.csv` for both `it8` members.
- Immediately plot frame-by-frame comparison PNGs (`results/figures/frames_T072it8_{early,late}.png`) comparing: Experiment, `T060旧 (v3r)`, `T071 C it5 (v2r)`, `T072 PE it8 (v3r)`, and (when ready) `T072 BDPE it8 (v3r)` — each model with its own 300 ns gain, matching `frames_T072it6_pe_{early,late}.png` format.
- Run `scripts/scorecard_p1.py` -> `results/P1/scorecard_T072it8.md` (include `T060旧 v3r`, `T071 C it5`, `T072 PE it6`, `T072 PE it8 v3r`, `T072 BDPE it8 v3r`), plus a frame table of `L/L300`, `L_radiance/L_rad(300)`, `L_rad(300)`, and `n_sat` at 0, 20, 30, 50, 60, 70, 80, 150, 160, 180, 200, 250, 260, 300, 400, 500, 730 ns.
- Verify `v3r` acceptance (all 29 frames finite; pixelwise `SA/thin <= 1.01`).

## 3. Zero-PLUTO-cost Phase 0/1 diagnostics (run on existing completed snapshots)
1. **T071 B it5 (NIST) vs T071 C it5 (Kurucz) A/B**:
   - Run `configs/imaging/v3_rim.yaml` (`--tables D:/sim_runs/tables/v1d_b`) on `D:/sim_runs/T071/high_xg4bd_B_G0wr/it5` -> `results/T071/v3_B_G0wr_it5/image_v3r_t28`, and `configs/imaging/v3_rim_kz.yaml` (`--tables D:/sim_runs/tables/v1d_kz`) on `D:/sim_runs/T071/high_xg4bd_C_G0wr/it5` -> `results/T071/v3_C_G0wr_it5/image_v3r_t28`.
   - Run `scripts/core_energy.py` on `T071 B it5` (`v1d_b`, `--nec thin`) and `T071 C it5` (`v1d_kz`, both `--nec thin` and `--nec trap`) -> `results/P1/diag_phase1/T071_{B_thin,C_thin,C_trap}_core.csv`.
2. **T072 PE it8 (and BDPE it8) core, species & laser diagnostics**:
   - `scripts/core_energy.py` (`v1d_kz`, both `--nec thin` and `--nec trap`) -> `results/P1/diag_phase1/T072_{pe,bdpe}_it8_core_{thin,trap}.csv`
   - `scripts/emission_species.py` (`--tables D:/sim_runs/tables/v1d_kz --tmax 450 --scenarios configs/imaging/v3_rim_kz.yaml`) -> `results/P1/diag_phase1/T072_{pe,bdpe}_it8_species.csv`
   - `scripts/laser_deposition.py` (`--tmax 200`) -> `results/P1/diag_phase1/T072_{pe,bdpe}_it8_laser.csv`

## 4. Handoff
Commit and push frames, scorecards, summary and diagnostic CSVs (keep total <= 20 MB; no raw fields), copy PNGs + summary/scorecard to `D:\Sync\T072\`, delete this handoff note once followed, and write `handoff/to_claude/T072-it8-phase0.md`.
If `PE it8` frames finish noticeably before `BDPE it8` or `T071 B/C`, deliver `PE it8` frames first in an interim handoff rather than holding them back.
