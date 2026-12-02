---
id: T059
title: B2 upper-bound radiative-loss bracket — base model on G0wr with NEC_LIMIT 2 (UB-a escape) and 3 (UB-b down-deposit), 800 ns, images + diagnostics
owner: codex
status: running
started: 2026-12-02T09:31:46+08:00
depends: []
milestone: D2
est_time: build ~10 min; 2 runs, about 8 h each at 16 ranks; imaging about 7 h
priority: after the T058 solvers; start as soon as cores allow (user approved B2 as an upper-bound test)
---

## Background
PREREG_v0, "B2 upper-bound radiative-loss bracket (v2u, T059)".
- The new build v2u adds NEC_LIMIT modes 2/3; 0/1 are unchanged. It also contains v1x3.
- Cloud smoke of UB-a (smokew, 70 ns): stable, with as many ConsToPrim repairs as the thin base (279 against 280). It radiated 8.1e-5 J by 70 ns, 18× the base and about 50% of the gas-absorbed energy.

## Steps
1. `git pull` on ws. Build into D:\sim_tools\pluto_lip\build_v2u\mpi with the T039 command (MinGW PATH as T058). Run the full pytest.
2. With PYTHONPATH=src, start `python -m lipsim.batch configs/batches/T059.yaml` in the background (radial-only decomposition).
   - If fewer than 32 cores are free (the T058 imaging is still running), use 8 ranks per run and note it in the report; do not oversubscribe.
   - Check that pluto.ini has NEC_LIMIT 2 and 3 respectively.
3. Imaging and diagnostics as T055 (four image sets, peak_lift, shock_track, laser_deposition, emission_layers), plus `scripts/nearface_budget.py` (as T057). Archive to results/T059/<id>/it2/.
4. Write tasks/T059.report.md:
   - the T055 primary table (80–300 ns: σz, σx, σz/σx, centroid and peak height) against T055;
   - σx and L/L300 at 150/300/500/730 ns;
   - the shock log-RMSE;
   - E_rad, E_rad_limited and E_gas_abs from budget.csv at 100/145/300/800 ns.
5. Write handoff/to_claude/T059.md and push.

## Acceptance
- Both runs reach 800 ns with rc 0.
- The imaging and diagnostics are present.
- The report table is complete.
