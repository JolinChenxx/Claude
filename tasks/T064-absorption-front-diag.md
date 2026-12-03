---
id: T064
title: E4 absorption-front diagnostic on T060 xg4 and T055 snapshots (post-processing only); stop the stalled G0wrr solver after its early images
owner: codex
status: running
started: 2026-12-03T17:31:30+08:00
depends: []
milestone: D2
est_time: about 10–20 min per run, one core each
priority: high (light; review_1203 E4)
---

## Background
PREREG "1203 review" E4: is a laser absorption front above the face reachable by modest pre-ionisation? scripts/absorption_front.py was tested on a cloud smoke run. Near-axis column r < 10 µm, solver time ≤ 150 ns. It reports:
- the optical depth and the heights where τ reaches 0.1, 1 and 3;
- in the shocked-air layer, the peak α1064 and the ne at that point;
- the ne that would give α = 1/(50 µm), and its ratio to the model ne.

On the smoke grid the minimum ratio is 3.1–4.2 at 30–46 ns, inside the pre-declared threshold of 10, so production numbers are needed.

## Steps
1. With PYTHONPATH=src, run:
   - `python scripts/absorption_front.py D:/sim_runs/T060/high_xg4_G0wr/it2 --tables D:/sim_runs/T060/high_xg4_G0wr/it2/lip_tables --out results/T060/high_xg4_G0wr/it2/diagnostics/absorption_front.csv --tmax 150`
   - the same for D:/sim_runs/T055/high_u_G0wr/it2 → results/T055/high_u_G0wr/it2/diagnostics/absorption_front.csv
   - and with `--rmax-um 30` for both, appending `_r30` to the file names.
2. **T061 high_xg4_G0wrr:** as soon as its early rim +28 ns image set and emission layers are archived and handed off, stop the solver.
   - It has advanced about 0.4 ns in 2 h near 630 ns (Nrkl about 61). The adoption check needs only the primary window, which its existing snapshots cover.
   - Keep all data and record the reason in the T061 report. This is Claude's standing authority for stalled runs.
3. Commit the CSVs and the printed summaries in tasks/T064.report.md. Write handoff/to_claude/T064.md.

## Acceptance
- Four CSVs exist, each with rows up to 150 ns.
- The report gives the minimum ratio_ne_req over 30–110 ns for each run.
