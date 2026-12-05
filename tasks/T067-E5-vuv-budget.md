---
id: T067
title: E5 offline VUV photon and ionisation budget on T060 snapshots (UB + LTE), plus K=3 band-b split
owner: codex
status: running
started: 2026-12-05T15:08:47.2937933+08:00
depends: [T060]   # the K=3 snapshots for step 4 already exist; do NOT wait for T065 imaging
milestone: D2
est_time: main run ~20-40 min with --workers 24; full weekend set ~3-5 h on ~60 cores
priority: high (PREREG_v0 'E5', ed22594b; review_1204 §4.2)
---

## Background
Cross sections: data/atomic/vuv/xsec.tsv (frozen 2026-12-05, provenance and SHA-256 in data/atomic/vuv/README.md); 410 energy bins 12.07–60 eV.

E5 is the parameter-free closure of the shock pre-ionisation hypothesis. Its reading rule was declared before any code (PREREG_v0 'E5'). The gate is internal; no experiment data is used. Script: `scripts/e5_vuv_budget.py`, cloud self-test PASS (slab against analytic E3 within 0.3%, photon closure 1e-9, electron balance exact).

## Steps (start now, alongside the K=10 imaging)
Weekend: nobody else uses the workstation (user, 2026-12-05). Use it fully. Keep the total at about 70 busy cores, counting the 16 K=10 imaging workers, and give K=10 imaging first claim. `--workers N` parallelises the per-snapshot transport. Memory is about 1.5 GB per worker at dx 2.5 µm and about 5 GB at dx 1.25 µm.

1. Pull ws. Run `PYTHONPATH=src python scripts/e5_vuv_budget.py --selftest`; it must print `SELFTEST PASS`.
2. **Main (gate) run**, T060 high_xg4_G0wr it2, with the same `--tables` as its emission_layers:
   `... e5_vuv_budget.py <T060 run> --tables <dir> --out results/T067/T060_xg4 --sources ub,lte --packets 200000 --seed 1 --workers 24`
   Hand off as soon as this run is verified, with a short handoff/to_claude/T067.md: its e5_summary.json verbatim plus the closure check. Do not wait for the rest.
3. **Declared checks** (PREREG), each `--workers 8`:
   - (a) `--sources ub --packets 400000 --seed 2 --out results/T067/T060_xg4_np2x`
   - (b) `--sources ub --alpha3-scale 0.1 --out results/T067/T060_xg4_a3x01`
4. **Robustness set**, declared 2026-12-05 before any E5 result. Reported only, never part of the gate. As cores free up:
   - (R1) analysis grid: `--sources ub --dx-um 1.25 --packets 400000 --workers 12 --out results/T067/T060_xg4_dx125`
   - (R2) model resolution: T061 high_xg4_G0wrr run (20–145 ns exist), `--sources ub,lte --workers 16 --out results/T067/T061_xg4_G0wrr`
   - (R3) MC noise floor: `--sources ub,lte --packets 1000000 --seed 3 --workers 16 --out results/T067/T060_xg4_np5x`
   - (R4) model dependence: T055 base model (no walls) G0wr run, `--sources ub --workers 8 --out results/T067/T055_G0wr`
5. Band split (K=3): `... e5_vuv_budget.py <T065 high_xgp3_G0wr run> --tables <dir> --bandsplit 108,178 --out results/T067/T065_K3_bandsplit`
6. Archive the CSVs, the maps (.npz) and every e5_summary.json under results/T067/.
7. Write tasks/T067.report.md:
   - every e5_summary.json verbatim;
   - the worst photon closure;
   - the 40–100 ns rows of the main run's e5_ub.csv and e5_lte.csv (t, N_emit, N_air, tau_max_col, tau_axis, z_abs_qlas, z_abs_rec, dz_abs_um, Keff_max_near100);
   - a one-line table per robustness member (tau_max_40_100 and dz_abs_max_40_100_um for each source);
   - the band-split table.
   Do not interpret the gate. Final handoff: handoff/to_claude/T067.md.

## Acceptance
- SELFTEST PASS on the workstation. 1-worker and N-worker runs give identical results (same per-snapshot seeds; checked in the cloud).
- Photon closure |closure − 1| < 1e-6 in every row.
- z_abs_rec within 20% of z_abs_qlas, or the report says where it is not; that is a consistency check of the beam reconstruction.
- All declared outputs present.
