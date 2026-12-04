---
id: T065
title: v1y pre-ionisation bracket on the T060 growing crater (K = 10, 3), G0wr, 800 ns; images + diagnostics + Cu budget
owner: codex
status: blocked
depends: [T064]
milestone: D2
est_time: build ~10 min; 2 runs × 16 ranks, ~8 h in parallel; imaging ~7 h
priority: high (PREREG 2026-12-03 'pre-ionisation bracket'; E4 rule triggered)
started: 2026-12-03T19:13:03+08:00
---

## Background
T064 put the required electron density in the shocked air at 3.8–7.9 × LTE, below the declared threshold of 10. v1y multiplies n_e in shocked air (Y < 0.5, p > 1.2 p_amb) by K while the pulse is on, so α1064 is multiplied by K². K is read from `lip_tables/preion.txt`, which lipsim.batch writes when the case has `plasma.preion_k > 1`. If the file is absent, v1y is identical to v1x4. PLUTO's user-parameter array is full (32), so K does not go in pluto.ini.

Cloud smoke run (sm_y10, K = 10, smoke grid, 46 ns): clean (no ConsToPrim, Cu −0.05%); detached absorption at the shock front from 37 ns. See DECISIONS 2026-12-03 ~18:55.

## Steps
1. `git pull` on ws. Build into `D:\sim_tools\pluto_lip\build_v1y\mpi` with the T060 build command; only the output dir changes. Run the full pytest.
2. With PYTHONPATH=src, start `python -m lipsim.batch configs/batches/T065.yaml` in the background (2 runs × 16 ranks; high_xgp10 first).
   - Check that each run dir has `lip_tables/preion.txt` (10, 3) and that the solver log prints `> lip: v1y pre-ionisation bracket K = ...`.
3. Do the T060 Cu and domain-mass checks at 100/300/800 ns. If |M_Cu − M_src| > 5% of M_src, stop that run, record why, and hand off right away.
4. Imaging and diagnostics as for T060 xg4: four image sets, peak_lift, shock_track, laser_deposition, emission_layers. Add `scripts/absorption_front.py` to 150 ns at r < 10 µm. Archive to results/T065/<id>/it2/.
5. Write tasks/T065.report.md:
   - the T060 tables for both members against T060 high_xg4_G0wr and T055;
   - laser_deposition z_abs_um and z90_abs_um at 40/50/60/70/80 ns, and E_gas_abs at 85 ns, for both members and T060 xg4;
   - the Cu budget table;
   - ConsToPrim counts.
6. Write handoff/to_claude/T065.md and push.

## Acceptance
- The build and tests pass. The runs reach 800 ns with rc 0, or a stop is recorded with its reason.
- The imaging and diagnostics are present, and the report tables are complete.
- Cu closure ≤ 1% and domain drift ≤ 2e-13 kg.
- The readings (a)–(c) in PREREG are applied by Claude, not in the report.

## Not allowed
- Changing K, the shocked-air criterion or the window. If a run fails numerically, report it as blocked.
