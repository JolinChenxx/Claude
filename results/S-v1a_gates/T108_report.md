# T108 report

Engineering verification, unscored. Source snapshot: ws `e05cc997`. Executor: Codex, 2026-12-17 (UTC+8).

## Builds and setup

- Replay: T106 Windows MPI PVTE + TC/RKL recipe with the archived it15 definitions and `lip_tables.o lip_physics.o lip_glue.o wall_move.o`. Executable SHA-256: `8fde85b1f4ecbcb7576a877bb47f374bc56b6ef1a9f489d5a7c741a5c7c66459`.
- Piston: Windows serial and MS-MPI ideal-gas builds, each with `wall_move.o` and the current stage, reconstruction and boundary overrides. All runs use 32 radial cells and 500 axial cells. The archived piston INI was set to write DBL output under all decompositions. All builds used the native MinGW make and the existing GNU MS-MPI import library. Build provenance is in [T108](T108/).
- Runtime orchestration and comparison scripts are in `D:\sim_tools\T108\run.py` and `D:\sim_tools\T108\compare.py`. Raw data are under `D:\sim_runs\T108`. Job wrappers are `T108-replay` and `T108-piston` under the default job root. Existing T103 and T107 jobs were left untouched.

## Static thick wall at t = 0.01

All six runs exited zero at step 53. Legacy vs table at 1, 2 and 16 ranks, and all three pairs of table decompositions, were bitwise identical across the entire DBL, including the gas cells. Maximum normalised gas-cell difference was zero for every variable and pair. Each DBL had SHA-256 `22a904286c57f32343ee4c526123af3a56f913ba6325179a8c478a18cd1b2d37`. The [per-field comparisons](T108/static_comparison.csv) use max absolute difference divided by max absolute reference value, with zero for an exact match in an all-zero column.

## Advancing piston at t = 0.5

Serial and 16 x 1 both exited zero after 1165 steps (125 s and 77 s of PLUTO elapsed time). The final DBLs were bitwise identical, with zero maximum normalised difference for all six fields. Both terminal wall records had frame 160, 1280 covers, 40 transactions, and zero pressure floors, created cells, failed routes and conversion failures. The largest difference in the reported impulse, work or volume entries was 1.40e-17 in gas volume. Full terminal rows follow in wall_epochs.log column order.

```text
serial  1165 0.5 160 0 0 0.0003759570852839121 7.5191417056780487e-005 0 7.9999999999997242e-005 1280 0 0 0 0 4.030e-016 40 0.00071999999999998508 0 0 0 8.0000000000000088e-005 0 0 0 2
16 x 1  1165 0.5 160 0 0 0.00037595708528390668 7.5191417056781436e-005 0 8.0000000000001524e-005 1280 0 0 0 0 4.030e-016 40 0.00071999999999999907 0 0 0 8.0000000000000088e-005 0 0 0 2
```

## 16-rank restarts at t = 0.1

All six restart branches restored the uninterrupted epoch history and exited zero at step 257. The final fields were byte-identical in all six comparisons. The terminal epoch rows differed only in axial impulse, work and swept volume.

| Restart DBL | Checkpoint t (ns) | Max field delta | abs(delta I_z) | abs(delta work) | abs(delta swept_V) |
|---|---:|---:|---:|---:|---:|
| 1 | 0.00364043434448 | 0 | 1.355e-20 | 3.388e-21 | 2.033e-20 |
| 2 | 0.00794670302517 | 0 | 2.711e-20 | 5.082e-21 | 1.355e-20 |
| 3 | 0.0119062313536 | 0 | 2.711e-20 | 1.694e-21 | 6.776e-20 |
| 4 | 0.0158739051026 | 0 | 4.066e-20 | 3.388e-21 | 6.776e-20 |
| 5 | 0.0198422636473 | 0 | 2.711e-20 | 1.694e-21 | 6.437e-20 |
| 6 | 0.0237932986275 | 0 | 0 | 1.694e-21 | 1.355e-19 |

The [per-field comparison CSV](T108/piston_comparison.csv) and complete wall epoch logs accompany this report. The piston harness's auxiliary piston.log is not used for MPI diagnostics because every rank writes to it. Wall epoch records are written by rank zero after collective reductions.

## it15 replay progress

Base and ctrlW were still running, with latest budget rows near 26.5 ns. The background replay wrapper launches rplR only after ctrlW exits zero and all 16 rank files exist. Final 40 ns field and budget comparisons, replay sizes, wall times and the final handoff are pending. Query with `scripts/win/job.ps1 status -Id T108-replay`. Once the three jobs finish, run `D:\sim_tools\envs\lipsim\python.exe D:\sim_tools\T108\compare.py replay` from the checkout to produce the comparison CSV and collect the logs. Use PLUTO elapsed times from the rank-zero logs for reporting.

## Replay final result

**Blocked.** Base and ctrlW reached 40 ns at step 11459 and produced byte-identical DBLs (SHA-256 `2e06b422ac9dccb26b0351cc063527716599c6bb17023feed2bec50987e17d11`). All ten per-field differences were zero. rplR exited 1 before writing a 40 ns DBL, so the requested read/write comparison at 40 ns is unavailable.

| Case | Exit | Last budget t (ns) | M_src (kg) | E_src (J) | Wall time |
|---|---:|---:|---:|---:|---|
| base | 0 | 40 | See budget CSV | See budget CSV | 47m 33s, PLUTO |
| ctrlW | 0 | 40 | 5.9442112289e-14 | 3.8366454185e-09 | 46m 38s, PLUTO |
| rplR | 1 | 28.99933 | 9.4077053424e-15 | 1.3773187980e-08 | 511.38 s, wrapper; no PLUTO elapsed footer |

rplR rank 1 logged a ConsToPrim internal-energy/temperature warning at step 3649, stage 3, followed by `! S-v1a replay: active floor ring i=4 covered at t=29.0591 (pair invalid)`. This was the prescribed no-wall.bin case. The last budget rows above refer to different simulation times.

The 16 [replay files](T108/replay_sizes.csv) total 6,904,356 bytes: rank 0 has 3,282,176, rank 1 has 413,436, and ranks 2-15 have 229,196 each. The [per-field comparison](T108/replay_comparison.csv), complete budgets and rank logs accompany the report.
