# P2-SR Stage 0 — pressure observation replay

Run `D:\sim_runs\T080\replay`; target input `D:\sim_runs\T079_source_91561\target_source.npz`. Reference x_p = pwall_used of that input.

| field | support | pwall_rel_l2 | rms_over_pstar | sq_share_covered | sq_share_exposed | frac_above_0.9Tc | frac_above_0.999Tc |
|---|---:|---:|---:|---:|---:|---:|---:|
| A legacy feedback | 0.9993 | 0.4611 | 0.04376 | 0.01124 | 0.9888 | 0.007569 | 0.002265 |
| B obs @ legacy cadence | 0.9993 | 0.4613 | 0.04374 | 0.01124 | 0.9888 | 0.007569 | 0.002266 |
| C obs @ full cadence | 1 | 0.4644 | 0.04384 | 0.01119 | 0.9888 | 0.007541 | 0.002175 |

max |A−B| = 48.4 MPa (sampling convention); max |B−C| = 516 MPa (cadence).


## Replay verification

20 ns check: 9 byte-identical dumps and byte-identical budgets. Replay wall time: 35989.78 s. Observer files: 16, 1,538,161,259 bytes total (range 89,964,732–98,451,599 bytes). Replay final budget: 800.0 ns.

The T079 x9 baseline was stopped by user direction at 642.4932 ns. Comparison is limited to the retained overlap; no baseline exists beyond it. Complete shared dumps: 258, through 642.4932 ns; mismatches: `[]`. Identical budget prefix: 1286/1286 complete baseline data rows. See verification JSON for coverage.
