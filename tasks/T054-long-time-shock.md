---
id: T054
title: Long-time shock (supervisor request) — far-field continuation of T048 high_u_G0w from 800 ns to 80 µs on a 30 mm grid (FF 10 µm, FFc 20 µm), shock speed / Mach / overpressure
owner: codex
status: running
started: 2026-11-30T18:31:10+08:00
depends: []
milestone: D2
est_time: build ~10 min; FF ~several h at 16 ranks; FFc ~1–2 h at 4 ranks; analysis ~10 min
priority: low (side request) — must not slow T052/T052b/T053
---

## Background
PREREG_v0, "Long-time shock (T054)". This is a supervisor request: the shock speed over a long time, its initial speed, when it decays to the sound speed and when it disappears.
- New solver build v1y: v1x plus an optional start from remap_in/. Without remap_in/ it is identical to v1x.
- The cloud test passed: remap of a 70 ns smoke snapshot onto a 6 mm grid. Mass and energy are conserved to 1e-16 by construction. PLUTO's own internal-energy budget agrees with the source within 2e-5 relative. The run is stable with no ConsToPrim warnings, and the front position is continuous across the switch (178 → 175 µm at 10 µm cells).

## Steps
1. `git pull` on ws. Build into D:\sim_tools\pluto_lip\build_v1y\mpi with the T039 build command; only the output dir changes. Run pytest.
2. Set up both runs (PYTHONPATH=src). The source is the last snapshot (800 ns) of D:/sim_runs/T048/high_u_G0w/it2.
   ```
   python scripts/farfield_setup.py D:/sim_runs/T048/high_u_G0w/it2 --tables D:/sim_runs/tables/v1d --out D:/sim_runs/T054/FF --cell-um 10
   python scripts/farfield_setup.py D:/sim_runs/T048/high_u_G0w/it2 --tables D:/sim_runs/tables/v1d --out D:/sim_runs/T054/FFc --cell-um 20
   ```
   - Save the printed lines (mass, energy, excess energy, t0, grid) to the report.
   - Check: t0 = 800, and the grids are FF 925×925 and FFc 462×462 (75 + 62 + 325 cells, ending at 29980 µm; 463 in the first version of this card was an arithmetic slip by Claude).
   - If the script stops with "source ... is disturbed", stop and write a question handoff.
3. Run each in its own directory: `mpiexec -n 16 <build_v1y>/pluto.exe` for FF and `-n 4` for FFc.
   - Use BelowNormal process priority.
   - T052/T052b/T053 come first. If cores are short, start FFc now and FF once T052b has finished.
   - Disk: FF writes about 68 MB per snapshot × 320 (about 22 GB) and FFc about 5.5 GB. Check free space first. If it is short, rerun step 2 for FF with `--dbl-dt-ns 500`, note it in the report, and never delete data.
   - If a run stops early, restart it with `-restart <last>` (normal PLUTO restart).
4. Analysis:
   ```
   python scripts/shock_long.py --fine D:/sim_runs/T048/high_u_G0w/it2 --far D:/sim_runs/T054/FF --far D:/sim_runs/T054/FFc --labels FF,FFc --tables D:/sim_runs/tables/v1d --out results/T054
   ```
   It writes shock_long.csv, shock_long_summary.md and shock_long.png.
5. Write tasks/T054.report.md. Include the step-2 printout, the run wall times, the ConsToPrim counts and the summary, and copy the figure into it. Also add an intermediate handoff when FFc finishes, which may come before FF.
6. Write handoff/to_claude/T054.md and push.

## Acceptance
- The build and tests pass.
- Both runs reach 80000 ns, or the axis front reaches 28 mm.
- The analysis outputs are present.
- The report has the remap budget lines.
