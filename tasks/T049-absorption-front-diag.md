---
id: T049
title: Absorption-front diagnostic (scripts/absorption_front.py) on the T045 production runs; later on T048 G0w
owner: codex
status: running
started: 2026-11-29T22:01:47+08:00
depends: []
milestone: D2
est_time: ~5 min per run (single core)
---

## Background
See PREREG_v0, "Absorption-front diagnostic (T049)". Diagnostic only. It runs alongside T048 and must not disturb it.

## Steps
1. `git pull` on ws.
2. For D:/sim_runs/T045/high_v1rs_u/it2 and D:/sim_runs/T045/high_wf_u/it2:
   `python scripts/absorption_front.py <run> --tables D:/sim_runs/tables/v1d --out results/T049/<batch>_<member>_it2.csv --tmax 120 --radii 0,5,10`
3. Write tasks/T049.report.md with a table for r = 0 at model 30, 40, 50, 60, 70, 80, 100 ns:
   - tau_tot, z_tau1_um, tau_above20, tau_cu_above20, tau_air_above20;
   - zfront_um, T_mid, rho_mid, ne_mid, alpha_mid, alpha_need.
4. Write handoff/to_claude/T049.md and push.
5. When the T048 G0w runs finish, repeat steps 2–4 on them with suffix _G0w and append to the same report.

## Acceptance
- The CSVs are present and the report table is complete.
