# T077 it13b ? frames-first quick look

- Solver: rc=0, final budget 800.0 ns; v1x7, hedge relaxation 0.25.
- Imaging: `v3_rim_kz.yaml`, `--series high --filters b --t-offset-ns 28 --workers 16`; job completed rc 0 with 29 metric frames (0?740 ns).
- Provenance: image summary originally lacked auto-recorded settings; settings were reconstructed from the logged invocation and code revision 78806c44, without changing image metrics.
- Same-channel frame comparison: T060, T075 it10, and T077 it13b; each member normalized to its own 300 ns reference. Figures are `results/figures/frames_T077it13b_early.png` and `_late.png`.

## Convergence check (recorded JSON)

| Measure | Value | Gate |
|---|---:|---|
| Solver completion | 800.0 ns, rc 0 | Pass |
| E_gas_abs / E_inc | 0.38622996 | ? |
| Target-vs-hydro absorbed-energy mismatch | 13.28125% | Fail (absolute limit 5%) |
| Total source-mass change | -58.31218% | Fail (absolute limit 10%) |
| pwall_rel_l2 | 0.53298447 | Fail (limit 0.10) |
| tau/trans_rel_l2 | 0.066098283 | Reported |
| PE target / PLUTO mass | 9.79382237e-13 / 9.79469119e-13 kg | ? |
| PE suppressed mass | 0.00000000e+00 kg | ? |

`results/P1/scorecard_T077_it13b.md` contains the image metrics and 300 ns-normalized comparison. The it13b shock track is not yet computed; its shock score is therefore explicitly `n/a` pending a free core slot. Inputs and convergence JSON are staged under `results/T077/pe2_thin_G0wr_r25/it13/`. Fixed-source manifest SHA-256: `9977daf6c12253e72c80eaff05c0c248bdb0f0578fe5d80fd4a27ea3184935ae`.

## Follow-on launch status

The first it14b driver attempt stopped before MPI because the expected seed file `it13/source/target_source.npz` was absent; the matching source file was verified against the identical `source_meta.json` and copied from the completed source-build output. The failed attempt and logs were retained. A clean retry is running at `D:/sim_runs/T077/it14b_r1/pe2_thin_G0wr_r25/it14` using the same v1x7 binary, case, 16 ranks, 800 ns target, and 0.25 relaxation; latest sampled budget was 25.498 ns.

T077 it12c reached 800 ns rc 0 and its v3 image has started (16 workers); latest image progress was 15/154 snapshots. T078 it13 remains active at 45.50 ns. A/B imaging remains active on T060 C/strict/subpix4. At this sample the workload is 32 solver ranks + 32 imaging workers = 64/64; no further diagnostics were started.
