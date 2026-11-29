---
id: T050
title: Band-b emitter budget by species and layer (scripts/emission_species.py) on the T045 production runs
owner: codex
status: running
started: 2026-11-29T22:30:49+08:00
depends: []
milestone: D2
est_time: ~10 min per run (single core)
---

## Background
PREREG_v0, "T049 result and T050 emitter budget". Diagnostic only. Run it alongside T048 without disturbing it.

## Steps
1. `git pull` on ws.
2. For D:/sim_runs/T045/high_v1rs_u/it2 and D:/sim_runs/T045/high_wf_u/it2:
   `python scripts/emission_species.py <run> --tables D:/sim_runs/tables/v1d --out results/T050/<batch>_<member>_it2.csv --tmax 150`
3. Write tasks/T050.report.md. For each run at model 30, 50, 70, 90, 120 and 150 ns, give:
   - the total power per layer (_0, _10, _50);
   - the percentage shares per layer of CuI, CuII, NII, OII and cont.
4. Write handoff/to_claude/T050.md and push. Mark T049 done once its G0w part is delivered.

## Acceptance
- Two CSVs.
- The report table is complete.
