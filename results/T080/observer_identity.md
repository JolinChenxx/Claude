# T080 observer identity check

Compared observer-on `D:\sim_runs\T080\replay` to the only available observer-off full replay, `D:\sim_runs\T079_replay_x9`. The off baseline was stopped at 642.4932 ns (not a matched full-duration twin); it has 0 `obs_source_*.txt` files. Thus the updated stage0 script was not run on the off baseline, per instruction. The separate T080 20 ns smoke off/on identity in `replay_verification.json` reports byte-identical budgets and no `.dbl` mismatches.

For the full replay comparison, raw bytes were checked. The observer-on output continues beyond the observer-off baseline, so whole files are not identical; however, every common-length byte prefix is exactly identical (zero byte mismatches):

| Files | Observer-on bytes each | Observer-off bytes each | Common prefix bytes | Prefix identical |
|---|---:|---:|---:|---|
| `budget.csv` | 1,064,228 | 854,404 | 854,404 | yes |
| `surftrans_000.txt` to `surftrans_011.txt` (12 files) | 1,095,084 | 878,940 | 878,940 | yes |
| `surftrans_012.txt` to `surftrans_015.txt` (4 files) | 1,003,827 | 805,695 | 805,695 | yes |

Observer-on has 16 observer files totaling 1,538,161,259 bytes (from `results/T080/replay_verification.json`). Observer-off has none. These results establish exact identity only over the shared output prefix ending with the shorter baseline; they do not establish an off-vs-on comparison after 642.4932 ns.
