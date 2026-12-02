---
id: T060
title: v1x4 conservative walls on G0wr: growing crater only (main), static crater, static crown; 800 ns, images + diagnostics + Cu budget
owner: codex
status: running
started: 2026-12-02T16:31:30+08:00
depends: []
milestone: D2
est_time: build ~10 min; 3 runs × 16 ranks, about 8 h in parallel; imaging about 7 h
priority: high (replaces the leaky v1x/v1x3 wall results; PREREG 2026-12-02 'v1x4 conservative walls')
---

## Background
The v1x mirror wall loses 24–43% of the evaporated Cu by 45 ns in cloud smoke runs. That puts the T052–T058 wall verdicts on hold. v1x4 replaces the mirror:
- solid cells become PLUTO internal-boundary cells (reflected states, no update);
- walls are adiabatic and Cu-tight for conduction and diffusion;
- no sources act inside the walls;
- gas swept by a growing wall is handed to the fluid cell above it;
- the growing ring is at least one cell wide.

Cloud smoke runs (smokew, 44.5 ns): M_Cu − M_src is −0.032% of M_src for the static crown and for the growing crater, against −43% and −23% with the mirror walls. ConsToPrim: 280 for the static crown (the wall-free run has 280) and 2 for the growing crater. No NaN. Details in DECISIONS 2026-12-02 16:xx.

New: Init() zeroes all primitives. Before, vx3 was left unset, which only affected v1x4 wall cells.

## Steps
1. `git pull` on ws. Build into D:\sim_tools\pluto_lip\build_v1x4\mpi with the T039 build command; only the output dir changes. Check the build provenance lists definitions.h with INTERNAL_BOUNDARY YES. Run the full pytest.
2. With PYTHONPATH=src, start `python -m lipsim.batch configs/batches/T060.yaml` in the background (3 runs × 16 ranks).
   - If cores are short, the priority is high_xg4 > high_xc4 > high_x4. T059 and the T058 imaging keep running.
   - The T059_batch duplicate UB-b stays stopped (superseded).
3. Every 100 ns of solver time, and at the end, record from budget.csv: M_Cu − M_src, and (M_tot − M_tot(0)) − M_src, at 100/300/800 ns.
   - If |M_Cu − M_src| > 5% of M_src at any check, stop that run (record why) and write the handoff right away.
4. Imaging and diagnostics as for T058, for all three runs: four image sets, peak_lift, shock_track, laser_deposition, emission_layers.
   - Archive to results/T060/<id>/it2/.
   - For high_xg4, write the T058-format shock comparison against T055 and T058a.
5. Write tasks/T060.report.md:
   - the T056/T058 tables for the three runs against T055, T058a, T056b (static crater, mirror) and T053 high_xr (static crown, mirror);
   - the Cu budget table from step 3;
   - ConsToPrim counts by location (wall-adjacent / other).
6. Write handoff/to_claude/T060.md and push.

## Acceptance
- The build and tests pass.
- The runs reach 800 ns with rc 0.
- The imaging and diagnostics are present.
- The report tables are complete.
- **Reading (pre-declared, PREREG 2026-12-02):**
  - The same adoption rule against T055.
  - Cu closure |M_Cu − M_src| ≤ 1% of M_src at 100/300/800 ns.
  - Domain-mass drift beyond the net source ≤ 2e-13 kg.
  - Agreement with the mirror counterparts is reported, not judged.
