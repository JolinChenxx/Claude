---
id: T057
title: N1 light and source audit (review_1202) — post-processing of T055 high_u_G0wr and T056 high_xc_G0wr (no solver runs)
owner: codex
status: running
started: 2026-12-01T22:33:46+08:00
depends: []
milestone: D2
est_time: about 2–4 h, single-threaded jobs in parallel
priority: high (user-approved 2026-12-01 23:xx)
---

## Background
docs/review_1202.md, item N1 (approved by the user). Diagnostics only; nothing enters a run.

## Steps
1. `git pull` on ws. With PYTHONPATH=src, for each of D:/sim_runs/T055/high_u_G0wr/it2 and D:/sim_runs/T056/high_xc_G0wr/it2:
   - `python scripts/nearface_budget.py <run> --tables D:/sim_runs/tables/v1d --out results/T057/<id>/nearface.csv --tmax 300`
     This writes nearface.csv and nearface_source.csv.
   - `python scripts/emission_species.py <run> --tables D:/sim_runs/tables/v1d --out results/T057/<id>/species.csv --tmax 760`
   - `python scripts/emission_layers.py <run> --tables D:/sim_runs/tables/v1d --out results/T057/<id>/layers.csv --tmax 760`
2. Write tasks/T057.report.md.
   - The printed tables of each script.
   - For both runs, at t = 30/80/150/300/730 ns (plume clock, so +28 ns on the solver clock):
     - the share of thin band-b power from z < 10, 10–50 and > 50 µm;
     - the line/continuum split;
     - Cu I and Cu II.
   - The near-face P_las, P_rad, P_bb/P_las and T_hot at 40/60/80/100/145 ns solver time.
   - The post-pulse share of the evaporated mass.
3. Write handoff/to_claude/T057.md and push. The CSVs are small; commit them.

## Acceptance
- All six CSVs plus the two _source.csv files are present for both runs.
- The report table is complete.
