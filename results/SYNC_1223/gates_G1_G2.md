# SYNC-1 G1/G2 gate status

C1 remains running in `D:/sim_runs/SYNC_1223/C1/run_16x1`. Latest observed `budget.csv` solver time is 69.49969 ns.

## Build verification before gate credit

| version | source revision | parabolic source blob | object SHA-256 | executable SHA-256 | call site | return use | link evidence |
|---|---|---|---|---|---|---|---|
| 8341 old | 8341fb54 | 8888267a62ee7e4dd91a0e0fd4d058803ac7f29f | recorded in `D:/sim_tools/SYNC_1223_OLD/build_provenance.json` | recorded in provenance | `ParabolicRHS` | int, `cvtsi2sd %eax` | `build_final.log`, rc 0 recorded |
| 661 old | 661e6a21 | 8888267a62ee7e4dd91a0e0fd4d058803ac7f29f | `19c6fed8d12bd4bc1efd15b10299b6b9b71a5c50d95ca775ed7d31e39f40c4cb` | `82dd28c6aabc9b8670f12f9878f107ffb0559bec63ab976bf96110f0fb962289` | `ParabolicRHS` | int, `cvtsi2sd %eax` | `D:/sim_tools/SYNC_1223_OLD_VALID/build_link3.log`, rc 0 |
| 83 FIX | 83b49f23 | a58eba3177bba713449c6ade6c01a4fb9473f7da | `5a7bd2f776fccda98c1c28c87295d16ca319a5a9679122664e4083b031318588` | `d1be03f09b903773df423a8e1dc7cac264cc23d7d825dfb5dfcf9c878ff0ed5e` | `ParabolicRHS` | double, stores `%xmm0` | `D:/sim_tools/SYNC_1223_FIX_VALID/build_link3.log`, rc 0 |

No gate has been credited yet. Earlier failed launch folders remain preserved and are excluded.

Current progress: G2 8341 valid2 running at solver 3.199831e+01 ns; C1 at 7.799888e+01 ns. The prior G2_8341_VALID attempt failed before solver launch because Git was absent from the scheduled-task PATH and remains excluded.

## 2026-12-23 21:13 UTC+8

| Run | Terminal solver time | Mean rate over solver wall time | Budget NaN/Inf |
|---|---:|---:|---|
| C1 | 800 ns, completed 19:58:34 | 341 ns/h (2 h 20 m 45 s) | None |
| G2 on 8341fb54, VALID2 | 60 ns, completed about 19:15:29, MPI rc 0 | 85.9 ns/h (2,515.4 s) | None |

Whole-machine CPU sampled at 21:13 UTC+8 (four samples, 2 s apart) averaged 0.21% and peaked at 0.42%. No PLUTO ranks were active.

**G2 8341 fails the independent byte-prefix check.** The budget has 121 data records through 59.99889 ns, followed by one complete finite record at 60 ns. Of the required 122 prefix lines, only the header matches. The first differing field is data record 1, column 1 (t_ns), archived 0.000000e+000 versus gate 0.000000e+00. The run is preserved at D:/sim_runs/SYNC_1223/G2_8341_VALID2.

