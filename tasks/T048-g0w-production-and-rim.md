---
id: T048
title: (workstation) G0w production of v1rs+v1u and the waveform scenario (seeded as T045, 800 ns) + rim-occlusion imaging of the T045 production runs
owner: codex
status: running
started: 2026-11-29T22:01:47+08:00
depends: []
milestone: D2
est_time: rim imaging of T045 ~1 h; G0w production ~6-8 h per run at 16 ranks (in parallel)
---

## Background
DECISIONS 2026-11-29: the desk test T046/T047 showed that G0 is not converged near the wall, so production moves to G0w (0.25 µm in the first 20 µm). PREREG "Rim occlusion" (imaging v2r) is applied to the production runs. Start this when the workstation is back. Full authority.

## Steps
1. `git pull` on ws. Check that the G0w grid is in configs/grids/levels.yaml.
2. Start this first, because it is quick. Rim imaging of D:/sim_runs/T045/high_v1rs_u/it2 and D:/sim_runs/T045/high_wf_u/it2:
   `--tables D:/sim_runs/tables/v1d --t-offset-ns 28`, once with `--scenarios configs/imaging/v2_rim.yaml` (out image_v2r_t28) and once with `configs/imaging/v2_rimw.yaml` (out image_v2rw_t28). Run peak_lift on each.
3. `python -m lipsim.batch configs/batches/T048.yaml` in the background, both runs in parallel (32 cores).
   - Check the pluto.ini: X2-grid `3 0.0 80 u 20.0 80 u 100.0 110 s 1500.0`; PULSE_TAB 0 (high_u_G0w) or 1 (high_wf_G0w).
4. After each run: image as T045 (image_v2u, image_v2u_t28), plus the rim pair (image_v2r_t28, image_v2rw_t28). Then peak_lift, shock_track, and laser_deposition / emission_layers with `--tables D:/sim_runs/tables/v1d --tmax 200`.
5. Archive to results/T048/<id>/it2/ and results/T045/<id>/it2/image_v2r*_t28/.
6. Write tasks/T048.report.md with:
   - step 2: L(t)/L(300), σz and zc at 0/20/30/50/80/150/300/500 ns (band b sa, defocus high) for image_v2u_t28, image_v2r_t28 and image_v2rw_t28 side by side;
   - step 4: the same for G0w against T045 G0, plus the shock log-RMSE at Δ = 28 ns and at the best Δ.
7. Write a handoff for each part (handoff/to_claude/T048-rim.md, then T048.md) and push.

## Acceptance
- The rim images of both T045 runs are present.
- Both G0w runs reach 800 ns with rc 0.
- All products are present.
- The report tables are complete.
