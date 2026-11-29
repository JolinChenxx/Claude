---
id: T051
title: Ionization-lag imaging bracket v2n — build capped imaging tables v1d_cap2, re-image T045 production runs with t_dyn 10/30/100 ns (with and without rim), emitter budget with cap
owner: codex
status: running
started: 2026-11-29T23:01:31+08:00
depends: []
milestone: D2
est_time: table build ~20 min (32 workers, can wait for free cores); imaging ~15 min per set
---

## Background
PREREG_v0, "Ionization lag (imaging bracket v2n, T051)". Imaging only, so the solver is untouched. Run it alongside T048 with the free cores.

## Steps
1. `git pull` on ws.
2. `python -m lipsim.tables.build --config configs/tables/v1d_cap2.yaml --out D:/sim_runs/tables/v1d_cap2 --workers <free>`. It must sit next to D:/sim_runs/tables/v1d. Check: manifest eos_charge_cap {Cu: 2}, same axes as v1d.
3. For D:/sim_runs/T045/high_v1rs_u/it2 and D:/sim_runs/T045/high_wf_u/it2, image with `--tables D:/sim_runs/tables/v1d --t-offset-ns 28`:
   - `--scenarios configs/imaging/v2n_t10.yaml`, `v2n_t30.yaml` and `v2n_t100.yaml`, out image_v2n10_t28, image_v2n30_t28 and image_v2n100_t28;
   - peak_lift on each.
3b. Answer to question-T051: add one rim-shielded set per run, `--scenarios configs/imaging/v2nr_t30.yaml` (rim as v2_rim plus the cap at t_dyn = 30 ns), out image_v2nr30_t28, with peak_lift. Its comparison baseline is image_v2r_t28 from T048 step 2.
4. Emitter budget with the cap (t_dyn 30 ns), for both runs:
   `python scripts/emission_species.py <run> --tables D:/sim_runs/tables/v1d --cap-tables D:/sim_runs/tables/v1d_cap2 --t-dyn-ns 30 --out results/T051/<member>_species_cap30.csv --tmax 150`
5. Archive the metrics and frames to results/T045/<member>/it2/image_v2n*_t28/.
6. Write tasks/T051.report.md with:
   - for each set, against image_v2u_t28: L(t)/L(300), σz and zc at 0/20/30/50/80/150/300/500/730 ns (band b sa, defocus high);
   - the layer shares from step 4 at 30/50/70/90 ns.
7. Write handoff/to_claude/T051.md and push.

## Acceptance
- The table checks pass.
- Six image sets and two species CSVs.
- The report is complete.
