---
id: T067
title: E5 offline VUV photon and ionisation budget on T060 snapshots (UB + LTE), plus K=3 band-b split
owner: codex
status: ready
depends: [T060, T065]
milestone: D2
est_time: ~1-3 h single process per source (51 snapshots, 2e5 packets each); band split ~10 min
priority: high (PREREG_v0 'E5', ed22594b; review_1204 §4.2)
---

## Background
Cross sections: data/atomic/vuv/xsec.tsv (frozen 2026-12-05, provenance and SHA-256 in data/atomic/vuv/README.md); 410 energy bins 12.07–60 eV.

E5 is the parameter-free closure of the shock pre-ionisation hypothesis. Its reading rule was declared before any code (PREREG_v0 'E5'). The gate is internal; no experiment data is used. Script: `scripts/e5_vuv_budget.py`, cloud self-test PASS (slab against analytic E3 within 0.3%, photon closure 1e-9, electron balance exact).

## Steps (only after the status changes to ready)
1. Pull ws. Run `PYTHONPATH=src python scripts/e5_vuv_budget.py --selftest`; it must print `SELFTEST PASS`.
2. Main run, T060 high_xg4_G0wr it2, with the same `--tables` as its emission_layers:
   `python scripts/e5_vuv_budget.py <T060 run dir> --tables <dir> --out results/T067/T060_xg4 --sources ub,lte --packets 200000 --seed 1`
3. Declared checks, same command:
   - (a) `--packets 400000 --seed 2 --sources ub --out results/T067/T060_xg4_np2x`, for the ray-count check: max τ_extra within 10%;
   - (b) `--alpha3-scale 0.1 --sources ub --out results/T067/T060_xg4_a3x01`, reported only.
   Runs 2, 3a and 3b are independent and may run in parallel, one process each.
4. Band split: `python scripts/e5_vuv_budget.py <T065 high_xgp3_G0wr run dir> --tables <dir> --bandsplit 108,178 --out results/T067/T065_K3_bandsplit`.
5. Archive the CSVs, maps (.npz) and e5_summary.json under results/T067/.
6. Write tasks/T067.report.md:
   - each e5_summary.json verbatim;
   - the worst photon closure;
   - the 40–100 ns rows of e5_ub.csv and e5_lte.csv (t, N_emit, N_air, tau_max_col, tau_axis, z_abs_qlas, z_abs_rec, dz_abs_um, Keff_max_near100);
   - the band-split table.
   Do not interpret the gate. Hand off with handoff/to_claude/T067.md.

## Acceptance
- SELFTEST PASS on the workstation.
- Photon closure |closure − 1| < 1e-6 in every row.
- z_abs_rec within 20% of z_abs_qlas, or the report says where it is not; that is a consistency check of the beam reconstruction.
- All declared outputs present.
