# P2-SR Stage 0: pressure observation replay

Run `D:\sim_runs\T080\replay`; input `D:\sim_runs\T079_replay_x9\source\target_source.npz`, bound to the deployed binary (sha256 `02d40ee27673e5c6…`). x_p = pwall_used. Weights: annulus area × trapezoid time. Early/late split at 30 ns.

**A2 trigger:** no trigger: the defect is not explained by the observation convention/cadence. Common support 0.9994; 2Σw(C−A)² / Σw(A−x)² = 0.06677.

| field | weight | rel_w | rel_w_early | rel_w_late | rms_over_pstar | share_exposed | share_covered | share_mixed | share_unattributed | frac_above_0.9Tc | frac_above_0.999Tc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A legacy feedback (cover class: B proxy) | 0.9994 | 0.4462 | 0.4069 | 0.4466 | 0.04376 | 0.9597 | 0.02438 | 0.01589 | 0 | 0.007569 | 0.002265 |
| B obs, step ending at analysis time | 0.9994 | 0.4462 | 0.4069 | 0.4466 | 0.04376 | 0.9597 | 0.02438 | 0.01589 | 0 | 0.007569 | 0.002265 |
| C obs, full cadence | 0.9994 | 0.4497 | 0.4276 | 0.4499 | 0.04386 | 0.9601 | 0.02393 | 0.01594 | 0 | 0.007546 | 0.002177 |

- declared re-derived binary field Mpe_cum: absent from the NPZ
- declared re-derived binary field Kpe_cum: absent from the NPZ
- score-style pwall_rel_l2 of A (with the score's support fill): 0.461121
- B: ambiguous joins 0; B weight on the common mask 1.0000
- observer rows 19712552; gaps between consecutive steps 0
- max |A−B| = 0.1756 MPa (sampled cell / convention); max |B−C| = 515.6 MPa (cadence)

## Frozen source and deployed binary provenance

- Frozen it14b NPZ passed to the analyzer: `D:\sim_runs\T079_replay_x9\source\target_source.npz`; SHA-256 `02d40ee27673e5c6028e074bb45daa91f8eae0feeed18b8a73a8b442c9696513` (26,391,253 bytes).
- Identified from the replay's own `source` directory; adjacent `source_meta.json` records `picard_iteration: 14`, case `v1rsxgpe2_pr_high`, and parent `D:\sim_runs\T077\pe2_thin_G0wr_r25\it13`. Its SHA-256 matches the it14 source archive at `D:\sim_runs\T077\it14b_r1\pe2_thin_G0wr_r25\it14\source\target_source.npz` exactly.
- The no-option binding run listed only `Mpe_cum` and `Kpe_cum` as absent from this frozen NPZ. Both are the named re-derived cumulative fields, so the instructed rerun used `--allow-rederived Mpe_cum,Kpe_cum`; the script reports both permitted fields. No other difference was reported.
- Binary production evidence: `D:\sim_runs\T079_source_91561\job.json` records exit code 0 and command `python -m lipsim.target.build --case D:\sim_runs\T077_it12b_case.yaml --out D:\sim_runs\T079_source_91561 --t-end-ns 800 --shielding D:\sim_runs\T077\pe2_thin_G0wr_r25\it13`, with `PYTHONPATH=D:\sim_tools\T078_fix_91561\src`, job checkout commit `00d6a528`. Its `source_meta.json` identifies iteration 14 and records `bin_sha256: c21debcabff44886fc9880a90901907e20884629dbb5ee8110bd9bcb480b4b54`.
- SHA-256 of `D:\sim_runs\T079_source_91561\target_source.bin`, `D:\sim_runs\T079_replay_x9\lip_tables\target_source.bin`, and `D:\sim_runs\T080\replay\lip_tables\target_source.bin` is identically `c21debcabff44886fc9880a90901907e20884629dbb5ee8110bd9bcb480b4b54` (30,850,336 bytes). Thus the deployed replay binary is byte-identical to the re-export build output.
- The stage0 analysis completed; its A2 verdict and quantitative A/B/C table are above. The script reports common support 0.9994, ratio 0.06677, and **no trigger**.

## No-option binding diagnostic (verbatim)

Command used the frozen it14b NPZ above, without `--allow-rederived`. The full error is:

```text
Traceback (most recent call last):
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 330, in <module>
    main()
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 322, in main
    _, lines = analyse(pm.run_path(a.run), a.source, allow)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 260, in analyse
    own = run_input(run, source, allow)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 142, in run_input
    raise ValueError(f"{run}: deployed binary differs from {npz.name}: "
ValueError: D:\sim_runs\T080\replay: deployed binary differs from target_source.npz: Mpe_cum: absent from the NPZ; Kpe_cum: absent from the NPZ
```
