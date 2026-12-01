---
id: T053
title: v1x radial convergence (G0wr) + wide-crown bracket (v1rsxw_high), 2 runs x 16 ranks, 800 ns, in parallel with T052/T052b
owner: codex
status: blocked
started: 2026-11-30T15:50:58+08:00
depends: []
milestone: D2
est_time: run ~2–3 h at 16 ranks each (G0wr has about 1.3x the cells); imaging ~1 h each
---

## Background
See PREREG_v0, "T053 v1x bracket and convergence" and "Evaluation window amendment". The build is build_v1x (already built and tested); no rebuild. The workstation is free, so start both runs at once, in parallel with T052/T052b. If cores are short, the order of priority is T052 > T052b > T053.

## Steps
1. `git pull` on ws. With PYTHONPATH=src, start `python -m lipsim.batch configs/batches/T053.yaml` in the background. Check pluto.ini:
   - high_xr_G0wr: CRATER_R = the melt radius (about 10.8 µm).
   - high_xw_G0w: CRATER_R = 60.0.
   - Both: CROWN_ON 1, and lip_tables/crown.txt present.
   - The grid.out of high_xr_G0wr has 188 radial cells.
2. Imaging and diagnostics as T052 step 3, for both runs. Archive to results/T053/<id>/it2/.
3. Write tasks/T053.report.md.
   - Primary table: σz, σx and σz/σx at the S4 frames 80–300 ns, plus centroid height and row-sum peak height, for both runs, T052 high_x_G0w and T048 high_u_G0w (same image sets).
   - Also the T052 card table (all times), the shock log-RMSE and ConsToPrim counts by location.
4. Write handoff/to_claude/T053.md and push.

## Acceptance
- Both runs reach 800 ns with rc 0.
- The imaging and diagnostics are present for both.
- The report tables are complete.
