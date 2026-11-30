---
id: T052
title: Crater + crown collimation (solver build v1x) — build, test, run v1rsx_high on G0w seeded as T048 (800 ns), image with/without rim shield, diagnostics
owner: codex
status: running
started: 2026-11-30T11:00:00+08:00
depends: []
milestone: D2
est_time: build ~10 min; run ~6–8 h at 16 ranks; imaging ~1 h
---

## Background
PREREG_v0, "Crater + crown collimation (v1x, T052)". New solver parameters: CROWN_ON, CRATER_D, CRATER_R and CROWN_W. lipsim.batch fills them from source_meta (melt depth and radius) and writes lip_tables/crown.txt from the measured spatter-top curve. With CROWN_ON 0 the build is identical to v1w. The solid cells are mirrored at the end of each source step (lip_apply_walls). Cloud smoke run (grid smokew, 1 rank, 70 ns, tables v1c; with vs without walls): it ran stably and the plume did not blow up. Every ConsToPrim warning (about 2.5k) sits in solid cells (r in [Rc, Rc+W], z < D+h). Those cells are overwritten by the end-of-step mirror, so this is expected. Thin band-b, unblurred, no shield, solver time 60 ns: σx 21.6 vs 37.0 µm, σz 31.4 vs 33.1 µm. That is, much narrower but not taller. The wall is only about 2 cells wide in r (Δr = 2.5 µm, the same as G0w).

## Steps
1. `git pull` on ws. Build into D:\sim_tools\pluto_lip\build_v1x\mpi with the T039 build command; only the output dir changes. Run the T039 test set (pytest).
2. `python -m lipsim.batch configs/batches/T052.yaml` in the background.
   - Check pluto.ini: CROWN_ON 1, CRATER_D and CRATER_R equal to the source_meta melt depth (µm) and melt radius (µm), CROWN_W = CRATER_D.
   - Check that lip_tables/crown.txt exists, with its first time = 28.0 ns.
3. Image with `--tables D:/sim_runs/tables/v1d --t-offset-ns 28`, using v2.yaml, v2_rim.yaml and v2_rimw.yaml, out image_v2u_t28, image_v2r_t28 and image_v2rw_t28. Also image_v2u without an offset. Then run peak_lift, shock_track, and laser_deposition / emission_layers (`--tables D:/sim_runs/tables/v1d --tmax 200`).
4. Archive to results/T052/high_x_G0w/it2/, keeping band-b frame stacks only (the 20 MB rule).
5. Write tasks/T052.report.md. For each image set, against T048 high_u_G0w (same set), at 0/20/30/50/80/150/300/500/730 ns, give L/L300, σx and σz. Also give the shock log-RMSE at +28 ns and at the best offset, and emission z50/z90 at 30/50/80/110 ns.
6. Also add the PREREG 'Evaluation window amendment' primary table: σz, σx and σz/σx at the S4 frames 80–300 ns, plus centroid height and row-sum peak height, against T048 high_u_G0w. Also count the pluto.log ConsToPrim warnings: total, and split into cells with r < CRATER_R (fluid, which should be about 0 apart from the step-0 ablation cells) and r >= CRATER_R (wall interior, expected).
7. Write handoff/to_claude/T052.md and push.

## Acceptance
- The build and tests pass.
- The run reaches 800 ns with rc 0.
- Four image sets and the diagnostics are present.
- The report table is complete.
