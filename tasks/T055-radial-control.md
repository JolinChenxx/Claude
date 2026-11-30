---
id: T055
title: Radial-resolution control — base model v1rs_high (no walls) on G0wr, 800 ns, images + diagnostics, compared with T048 high_u_G0w and T053 high_xr_G0wr
owner: codex
status: running
started: 2026-12-01T00:01:06+08:00
depends: []
milestone: D2
est_time: run ~7 h at 16 ranks (as T053 high_xr_G0wr); imaging ~2 h
priority: high (it decides how T052/T053 are read); above T054 FF
---

## Background
PREREG_v0, "T055 radial-resolution control". On the refined radial grid G0wr, the walled run T053 high_xr_G0wr gives a much faster shock than on G0w. This control without walls tells whether the base model itself is radially unconverged.

## Steps
1. `git pull` on ws. With PYTHONPATH=src, start `python -m lipsim.batch configs/batches/T055.yaml` in the background. Use the existing build_v1x and the same decomposition rule as T053.
   - Check pluto.ini: CROWN_ON 0.
   - Check grid.out: 188 radial cells.
2. Imaging and diagnostics exactly as T053 step 2, with the same four image sets, peak_lift, shock_track, laser_deposition and emission_layers. Archive to results/T055/high_u_G0wr/it2/.
3. Write tasks/T055.report.md.
   - Rows: T055, T048 high_u_G0w, T053 high_xr_G0wr, T052 high_x_G0w.
   - Contents: the T053 primary table (80–300 ns: σz, σx, σz/σx, centroid and peak heights) for image_v2r_t28; σx, L/L300 at 150/300/500/730 ns; shock log-RMSE at +28 ns and the best offset; R_axis at 100/300/800 ns.
4. Write handoff/to_claude/T055.md and push.

## Acceptance
- The run reaches 800 ns with rc 0.
- The imaging and diagnostics are present.
- The report table is complete.
