---
id: T056
title: v1x2 crown breakup (high_xb_G0wr) + crater-only split (high_xc_G0wr) on G0wr, 800 ns, images + diagnostics
owner: codex
status: running
started: 2026-12-01T11:31:21+08:00
depends: []
milestone: D2
est_time: build ~10 min; runs ~8 h each at 16 ranks (parallel); imaging ~2 h each
priority: high (next mechanism); above T054 FF
---

## Background
PREREG_v0, "Crown breakup and crater-only split (v1x2, T056)". The new build v1x2 adds solver parameter 31, CROWN_TB (ns, solver clock): the crown wall is removed for t ≥ CROWN_TB, and 0 means never (identical to v1x).
- lipsim.batch computes CROWN_TB for crater_collimation: breakup from the melt dimensions and the measured spatter curve. With the T053 melt dimensions (D 4.790 µm, R 9.565 µm) it is about 150.5 ns.
- crater_collimation: crater_only writes a crown table of zeros, so the crater is present but the crown is not.

Cloud smoke run (smokew, 1 rank, CROWN_TB forced to 35 ns, run to 50 ns): rc 0.
- Removing the crown gives a short transient: about 24k ConsToPrim repairs in fluid cells, in the first column outside the old crown just above the outer face, over about 5 ns.
- After that there are no fluid warnings. The remaining warnings are all in one solid corner cell, which is overwritten every step.
- In the report, give the fluid-region step histogram around CROWN_TB.

## Steps
1. `git pull` on ws. Build into D:\sim_tools\pluto_lip\build_v1x2\mpi with the T039 build command; only the output dir changes. Run the full pytest.
2. Start `python -m lipsim.batch configs/batches/T056.yaml` in the background (PYTHONPATH=src, radial-only decomposition as T053). Check pluto.ini:
   - high_xb_G0wr: CROWN_ON 1, CRATER_R and CRATER_D equal to the source melt radius and depth, CROWN_TB of about 150 (record the exact value).
   - high_xc_G0wr: CROWN_TB 0 and an all-zero h column in lip_tables/crown.txt.
   - Both: 188 radial cells.
3. Imaging and diagnostics exactly as T053 step 2, for both runs. Archive to results/T056/<id>/it2/.
4. Write tasks/T056.report.md.
   - The T053 primary table (80–300 ns) for image_v2r_t28, plus σx and L/L300 at 150/300/500/730 ns, shock log-RMSE at +28 ns and the best offset, and R_axis at 100/300/800 ns.
   - Rows: T056 xb, T056 xc, T053 high_xr_G0wr, T055 high_u_G0wr, T048 high_u_G0w.
   - ConsToPrim counts by location, as in T053, including a step histogram.
5. Write handoff/to_claude/T056.md and push.

## Acceptance
- The build and tests pass.
- Both runs reach 800 ns with rc 0.
- The imaging and diagnostics are present.
- The report table is complete.
