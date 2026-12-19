# T107 report

Unscored engineering dry runs on 109C. Executor: Codex, 2026-12-17 (UTC+8).

## Windows load audit

At 19:59 +08:00, before launching T107, the Windows processor counter showed 39% busy and WSL vmstat showed 50% busy (32 of 64 visible CPUs). The table ranks busy Windows processes by CPU seconds accumulated across two CIM samples approximately five seconds apart. The idle process accrued 381.328 seconds. The measured interval is consistent with substantial spare logical CPU time despite the earlier T106 counter reading of 91%.

| Process | PID | Lifetime CPU s | Interval CPU s | Command line |
|---|---:|---:|---:|---|
| vmmemWSL | 30824 | 4414101.89 | 178.531 | Not exposed by CIM |
| comsolbatch.exe | 67492 | 5276.06 | 153.672 | Not exposed by CIM |
| System | 4 | 46452.88 | 1.062 | Not exposed by CIM |
| ProcessGovernor.exe | 13180 | 3298.70 | 0.812 | Not exposed by CIM |
| WmiPrvSE.exe | 73852 | 119.06 | 0.594 | Not exposed by CIM |
| ToDesk.exe | 7376 | 3005.78 | 0.438 | Not exposed by CIM |
| MsMpEng.exe | 6700 | 2895.66 | 0.422 | Not exposed by CIM |
| svchost.exe | 14812 | 44.70 | 0.234 | Not exposed by CIM |
| ProcessLasso.exe | 11188 | 2528.98 | 0.188 | Not exposed by CIM |

COMSOL Batch was the dominant native Windows workload. WSL accounted for most of the remaining process CPU. The audit cannot establish which job caused the earlier one-sample 91% reading. No existing workload was stopped or modified.

## Moving-wall dry runs in progress

Build B is from ws code snapshot `c59136f3`, built using the T106 Windows MPI/PVTE/TC-RKL recipe with `wall_move.o`. Executable SHA-256: `29f723b79e295d2314a03f9f1c120a9d8a649c0247e14e038765931cded1ff9f`. All jobs launched concurrently with `-dec 16 1` and the byte-for-byte archived it15 pluto.ini. Rank zero confirmed the moving-wall table loaded in each run.

| Dry run | Verified gzip SHA-256 | Job wrapper PID |
|---|---|---:|
| dryX_mC | `312381c79bce232fb69cdbbe9cc897f186bd7fff72d4731e92a22d54845989e5` | 5668 |
| dryX_pc | `a5f3b6d098a03558b7a057967464bbcd3d892466c750b02506b7f34e31154b64` | 42360 |
| dryF_pc | `eeb7f7f551fd75af8a60184db6c220ec6db4d417b027aff1c051f450f42b8430` | 42028 |

Jobs and raw fields live in `D:\sim_runs\T107\<run>`; query them with `scripts/win/job.ps1 status -RunRoot D:\sim_runs\T107 -Id <run>`. No completion or abort was observed when this partial report was prepared.

## Piston MPI dry checks

All six piston jobs (w = +0.2 and -0.2, each serial and at 2 x 1 and 4 x 1) exited 0 and reached t = 0.5. The supplied analyse.py ran successfully on each. Per-column maxima and relative differences are in [dry_piston_comparison.csv](T107/dry_piston_comparison.csv), with relative difference defined as max absolute difference divided by the serial column's maximum magnitude. Rank-zero logs, final diagnostics, analysis outputs and build provenance are in [T107](T107/).

The largest advancing 4-rank versus serial field deltas were rho 3.50e-5, vz 1.11e-5 and pressure 3.21e-5. The corresponding relative differences were 2.65e-5, 4.24e-5 and 3.22e-5. Both 2-rank cases matched the serial tabulated physical fields. The retreating 4-rank tabulated differences were at roundoff, up to 1.0e-15 in vz. The unused vx3 slot contains uninitialized subnormal values and is listed for transparency. Every piston run reported zero created cells, failed routes, conversion failures and pressure floors.

Local diagnostic adjustment: the supplied piston init opened the same piston.log on every rank, and upstream PLUTO skips native MPI tab output. A [local patch](T107/dry_piston_diagnostics.patch) reduces rank-local inventories, ledgers and face counts to global values and writes only on rank zero. The transaction counters are already global on each rank. Parallel pluto.ini files use dbl output at t = 0.5 in place of tab. Those fields were converted to the native serial tab order and precision before comparison and analysis. The checked-in solver physics and test files were unchanged.

## Moving-wall dry run final results

| Dry run | Exit | Last budget t (ns) | Last DBL t (ns) | Wall time | Terminal event |
|---|---:|---:|---:|---|---|
| dryX_mC | 1 | 487.4965 | 487.4965 | 10h 43m 44s, wrapper | Transaction rejected at 487.521242 ns |
| dryX_pc | 0 | 800 | 800 | 7h 33m 41s, PLUTO | Reached tstop |
| dryF_pc | 1 | 58.99947 | 57.49971 | 2h 52m 43s, wrapper | Rank 1 energy NaN at step 27866, stage 10 |

The T107 build wrote no wall_epochs.log for any run. Per-epoch created, failed, fb_cover, fb_groups and c2p counters are unavailable. The rank-zero dryX_mC rejection explicitly reported failed routes 0, donorless cells 2, invalid states 0, and residual 0. The dryF_pc abort was a ConsToPrim failure at (r,z) = (11.75, 3.375), with negative energy followed by NaN. The logs contain no transaction-rejection line for dryF_pc. Its exact abort time was not logged.

Rank-log excerpts include every S-v1a line and the terminal output. Full logs remain under D:\sim_runs\T107. The excerpts and dryF_pc MPI abort output are in [T107](T107/). The gzipped near-300 ns DBLs are dryX_mC at 299.9922 ns and dryX_pc at 299.9968 ns, both output #120. dryF_pc stopped before reaching that output. These remain unscored engineering dry runs.
