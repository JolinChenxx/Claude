# SYNC-1 G1/G2 gate status

C1 completed at 800 ns in `D:/sim_runs/SYNC_1223/C1/run_16x1`.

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


## Compiler provenance and replacement gate queue

Archived it15 was built with TDM GCC 5.1.0. The archived objects under D:/sim_tools/pluto_lip/build_v1x9/mpi record GCC: (tdm64-1) 5.1.0 in .rdata$zzz. The archived executable contains both GCC: (tdm64-1) 5.1.0 and GCC: (tdm64-1) 4.9.2 and imports msvcrt.dll and msmpi.dll. The rebuilt control executable contains both strings too. The recovered toolchain's crt2.o, libmingw32.a and libmingwex.a contain the 4.9.2 string. All 108 rebuilt PLUTO objects contain only the 5.1.0 string. The compiler recovered from the ANSYS v261 MinGW-5.1.0 installation identifies as the same TDM release (gcc.exe SHA-256 9f2de2efbadbea1f2a17e140e7c5c1dd8c97438b72c8042e62ee2c2592a85d24).

The unmodified 91561f30 control built with that compiler in D:/sim_tools/SYNC_1223_tdm51/control matches all 108 archived object files byte for byte. Linking used the existing libmsmpi.a because GCC 5.1's linker rejected the current msmpi.lib. The linked control SHA-256 is 3b40a880248268aa0a823d69085bb732446f7a5446e0b88518311681e287a71f.

C1 embeds GCC: (Rev7, Built by MSYS2 project) 16.2.0 and imports api-ms-win-crt-* (UCRT). The C1?it15 comparison includes the compiler and runtime change alongside the conduction include.

The original UCRT G2 verdict remains FAIL. The numeric diagnosis in G2_8341_numeric.csv covers the 121 common preterminal records. The first numeric difference is E_inc at data record 10 (4.417875 ns), with maximum relative difference 3.02e-11 in that column. M_Cu first differs at record 64, with maximum relative difference 3.55e-11. The archive has no row at exactly 60 ns for a direct numeric comparison.

| Rebuild | Executable SHA-256 | Parabolic return |
|---|---|---|
| 8341fb54 | 8c00e8738ab4e9b1bfa8bb697fab582ff2f16378b07eda9b7b16979c76eb72e1 | eax, integer conversion |
| 661e6a21 | a7d7fdf6a5f01b62dd3386f69142884f767f1d8501458a1681dd358f43d31013 | eax, integer conversion |
| 83b49f23 | 4d1f83268951398d3507cda2a4cf63033ea3461f98720b847f2249c3cb864227 | xmm0, double |

Build manifests in D:/sim_tools/SYNC_1223_tdm51/{old8341,old661,fix83}/build_provenance.json bind the correct source blobs, objects, executables and input hashes. The one-shot Task Scheduler queue admitted both G1/G2 pairs and both at-risk G3 jobs from 21:23:46 through 21:25:17 UTC+8, with measured peaks through 45.88% and maximum projected admission load of 98/128 logical CPUs (76.56%). G3 results remain unopened pending all four G1/G2 verdicts. Pair scoring uses 2126881a.
- 23:00:25 UTC+8: **G2_661_TDM51 PASS**. Independent budget/replay summary: `{"name":"G2_661_TDM51","commit":"661e6a21438a13a0ee679b5b7e4f25d07ab39e83","rc":0,"latest":60.0,"matching_prefix_lines":122,"first_difference":null,"terminal":true}`. Scorer output: results/SYNC_1223/G2_661_TDM51_score.json.
- 23:00:32 UTC+8: **G2_8341_TDM51 PASS**. Independent budget/replay summary: `{"name":"G2_8341_TDM51","commit":"8341fb54143de34bde46536eab35714a2e76a083","rc":0,"latest":60.0,"matching_prefix_lines":122,"first_difference":null,"terminal":true}`. Scorer output: results/SYNC_1223/G2_8341_TDM51_score.json.
- 23:01:25 UTC+8: **G1_661_TDM51 FAIL**. Independent budget/replay summary: `{"name":"G1_661_TDM51","commit":"661e6a21438a13a0ee679b5b7e4f25d07ab39e83","rc":0,"latest":60.0,"matching_prefix_lines":122,"first_difference":null,"terminal":true,"replay":{"rows":1201,"ended":"[WinError 10054] 远程主机强迫关闭了一个现有的连接。","complete":false,"replay_max_abs_diff":0.0,"replay_fields_differing":0}}`. Scorer output: results/SYNC_1223/G1_661_TDM51_score.json.
- 23:03:27 UTC+8: **G1_8341_TDM51 FAIL**. Independent budget/replay summary: `{"name":"G1_8341_TDM51","commit":"8341fb54143de34bde46536eab35714a2e76a083","rc":0,"latest":60.0,"matching_prefix_lines":122,"first_difference":null,"terminal":true,"replay":{"rows":1201,"ended":"[WinError 10054] 远程主机强迫关闭了一个现有的连接。","complete":false,"replay_max_abs_diff":0.0,"replay_fields_differing":null}}`. Scorer output: results/SYNC_1223/G1_8341_TDM51_score.json.

## Registered Windows ending adjudication

Both TDM G1 runs pass parts 1, 2 and 3 of 1223-N. Part 4 applies to live runs. Each had 16 normally finished ranks, 1,201 advances, 1,202 served rows, zero replay difference and one unsent clipped step to 60 ns. The checker verified the executable hashes, server ending record, journal, replay arrays, ledger, and archived budget prefix plus terminal row. See G1_8341_TDM51_close.json and G1_661_TDM51_close.json.

Gates_8341_TDM51_raw.json and Gates_661_TDM51_raw.json preserve the unmodified 2126881a pair verdicts. Both G2 runs pass and both G1 runs fail only the raw expected-ending item. Under the registered ending rule, the four TDM gates pass. The UCRT failure remains on record.
