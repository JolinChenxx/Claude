---
id: T058
title: v1x3 growing crater (high_xg_G0wr) + with crown breakup (high_xgb_G0wr), plus robustness members xg on G0wrr and the waveform member wfxg; 800 ns, images + diagnostics
owner: codex
status: superseded (v1x3 walls leak Cu; replaced by T060/T061 v1x4; data kept)
started: 2026-12-01T23:32:01+08:00
depends: []
milestone: D2
est_time: build ~10 min; 2 runs × 16 ranks, about 8 h in parallel; imaging about 7 h
priority: high (user-approved N2)
---

## Background
PREREG_v0, "Growing crater (v1x3, T058)".
- The new build v1x3 switches to the growing crater when lip_tables/crater.txt exists; it has no new ini parameter, because PLUTO caps user parameters at 32. lipsim.batch writes crater.txt from the target model's melt_history.csv. The target build now writes melt_history.csv.
- The crown wall thickness follows the depth.
- The v1x2 crown-breakup top-face bug is fixed here.

Cloud smoke (smokew, crater-only growing geometry from a target it0 melt history, to 50 ns): rc 0, log shows '> v1x3: growing crater'.
- About 18k ConsToPrim repairs, 2–3.7k per 1000 steps after 35 ns.
- Most are at cells on the rising rim top (solid/fluid transition, e.g. r = 11.25 µm, z = 1.4 µm).
- About 4.5k are in fluid cells just inside the rim near the floor (the wall-free reference has about 280 there).
- In the report, give ConsToPrim by location and step for every run, split into rim-transition cells (|z − D(t)| < Δz or |r − R(t)| < Δr), other wall cells, and other fluid.
- Known simplification: gas in cells that turn solid is overwritten (a small mass loss at the rim). Report the M_total drift from budget.csv.

## Steps
1. `git pull` on ws. Build into D:\sim_tools\pluto_lip\build_v1x3\mpi with the T039 command (PATH with MinGW, as T056). Run the full pytest.
2. With PYTHONPATH=src, start `python -m lipsim.batch configs/batches/T058.yaml` and `python -m lipsim.batch configs/batches/T058cd.yaml` in the background, as separate jobs (4 runs × 16 ranks = 64 cores; the user wants the workstation fully used overnight). If cores are short, priority is xg > xgb > xg_G0wrr > wfxg (radial-only decomposition as T053/T056). Check:
   - pluto.log contains '> v1x3: growing crater'; pluto.ini has CROWN_TB 0 for xg and about 150 for xgb.
   - lip_tables/crater.txt exists and its D column rises to the source melt depth. Record D and R at 30/60/100/150/300 ns.
   - lip_tables/crown.txt is all zero for xg and the measured curve for xgb.
3. Imaging and diagnostics as T056 for both runs (four image sets, peak_lift, shock_track, laser_deposition, emission_layers). Archive to results/T058/<id>/it2/ (G0wrr has 248 radial cells = 120 + 48 + 80 and is slower; "168" in the first version was a Claude arithmetic slip).
4. Write tasks/T058.report.md:
   - the T056 tables for xg and xgb, against T055, T056b and T053 high_xr;
   - cumulative M_src and E_src from budget.csv at 100/145/300/800 ns;
   - ConsToPrim by location and step.
5. Write handoff/to_claude/T058.md and push.

## Acceptance
- The build and tests pass.
- Both runs reach 800 ns with rc 0.
- The imaging and diagnostics are present.
- The report tables are complete.
