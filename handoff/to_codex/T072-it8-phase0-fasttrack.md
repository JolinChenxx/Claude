# T072 it8 Phase 0 Fast-Track Addendum (Zero Physics Change)

Date: 2026-12-08 21:10 +08:00
Applies to: `handoff/to_codex/T072-it8-phase0.md`

## 1. Preserve Running Solver
- **Do NOT touch `T072_retry2 G0wrr it6` (32 ranks).** At 524.48 ns (20:31, ~209 ns/h), it is projected to reach 800 ns around 21:50–22:00. Once it completes with `rc=0`, verify 800 ns, append its row to `results/run_registry.csv`, and add its budget/shock/mass summary to `results/T072/it6_it8_summary.md`.

## 2. Immediate Push (~5 min, zero impact on solver)
Please commit and push right away (do not wait for full imaging to finish):
1. `results/T072/it6_it8_summary.md` (already prepared per 19:37 heartbeat: `PE` and `BDPE` `G0wr` `it6–it8` Picard convergence, budgets, `M_pe`, `M_pe_suppressed`, `p_wall(t)`, shocks, peak `T`).
2. Fast zero-PLUTO diagnostics on `T072 PE/BDPE it8` and `T071 B/C it5`:
   - `results/T072/diag/core_energy_pe_it8_{thin,trap}.csv` and `core_energy_bdpe_it8_{thin,trap}.csv`
   - `results/T072/diag/emission_species_{pe,bdpe}_it8.csv` (covering 0–450 ns)
   - `results/T072/diag/laser_deposition_{pe,bdpe}_it8.csv` (covering 0–200 ns)
   - `results/T072/shock_track_it8.csv`
   - `results/P1/diag/core_energy_T071_{B,C}_it5_{thin,trap}.csv` (direct NIST vs Kurucz core cooling A/B)

## 3. Fast-Track `v3_rim_kz` Imaging with `--filters b` (~3x faster, live stderr progress)
- **Root cause of the 57-min `STALL?` alert and long wall time**:
  1. `lipsim.image.run` previously buffered all snapshots in RAM and printed nothing until every snapshot and filter finished.
  2. Under `line_source: nist+kurucz`, filters `a + b + c` contain **252–430 active RT lines** (`RT_MIN >= 1e-4`) per hot row — **4–6x more** than `T069`'s NIST-only `v3_rim` (`74` lines, which took ~13.5 h on 16 workers). Filter `b` (`510 ± 12 nm`, our primary Fig. S4 baseline) alone is only **31–38%** of that workload (`69–147` lines); filter `c` (`500 ± 20 nm`) alone accounts for `44–58%`.
- **Code update pushed to `ws`**:
  - `src/lipsim/image/run.py` now supports `--filters b` (bit-identical production `v3_rim_kz` for the requested filter subset; zero physics change; `stdout` remains clean JSON) and streams per-snapshot completion progress to `stderr` via `as_completed`.
- **Action**:
  1. Check the two running `v3_rim_kz` imaging jobs (`PE it8` and `BDPE it8`). If either has already finished, keep its full output.
  2. If they are still mid-run with no outputs yet, cleanly stop them and relaunch with `configs/imaging/v3_rim_kz.yaml --filters b` (16+16 workers while `G0wrr it6` finishes; or 32+32 workers once `G0wrr it6` frees its 32 cores around 21:50–22:00).
  3. As soon as `PE it8` and `BDPE it8` filter-`b` imaging finish, generate and push:
     - `results/figures/frames_T072it8_early.png`
     - `results/figures/frames_T072it8_late.png`
     - `results/P1/scorecard_T072it8.md`
  4. Next on freed cores (after `G0wrr it6` finishes 800 ns and `PE/BDPE it8` filter-`b` imaging finish):
     - `T072_retry2 G0wrr it6` with `v3_rim_kz.yaml --filters b`
     - `T071 B it5` (`v3_rim.yaml --filters b`) vs `T071 C it5` (`v3_rim_kz.yaml --filters b`) direct A/B frames & scorecard.
  5. Defer filters `a` and `c` sensitivity brackets to the final Phase 2/3 winning candidate.
