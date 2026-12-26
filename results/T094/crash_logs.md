# T094 crash diagnostics (2026-12-15)

Requested urgent snapshot for the three original T094 runs that exited abnormally. Read-only inspection of `D:\sim_runs\T094\{X_L11,F_L11,X_L10}`; no run was stopped and no run data was altered. Times below are workstation local time (UTC+08:00).

## X_L11

- Exit code: `139` (segmentation fault).
- `stderr.log` last 40 lines (the file contains only these 2 lines; verbatim):

```text
crown: maxlevel 11 (dx 0.25 um), t_end 800 ns, mode A, H_A 2 um, rho_gas 1 kg/m3, L0 512 um
/d/sim_runs/T094/X_L11/run.sh: line 5:  1448 Segmentation fault         OMP_NUM_THREADS=1 /d/sim_runs/T092/crown_eaafe4c3.exe /d/sim_runs/T091/drive_x.bin /d/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15/source/melt_history.csv 11 800
```

- Last 3 `crown.log` rows:

```text
418 1224.66 44.125 9.79727 4 1.625 1.16275 10.125 1563.01 0.0032491 49.625
419 1225.08 44.375 9.80067 4 1.625 1.1627 10.125 1563.01 0.0032491 78.375
420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625
```

- Last 3 files written in the directory, including runner metadata: `exitcode.txt` — 7 B (2026-12-15 02:12:23); `stderr.log` — 322 B (02:12:23); `fields_far_0420.bin` — 20,971,560 B (02:12:21).
- Last 3 simulation artifacts (excluding `exitcode.txt` and `stderr.log`): `fields_far_0420.bin` — 20,971,560 B (02:12:21); `fields_near_0420.bin` — 20,971,560 B (02:12:20); `pieces_0420.dat` — 309 B (02:12:19).

## F_L11

- Exit code: `134` (abort after assertion failure).
- `stderr.log` last 40 lines (the file contains only these 3 lines; verbatim):

```text
crown: maxlevel 11 (dx 0.25 um), t_end 800 ns, mode A, H_A 2 um, rho_gas 1 kg/m3, L0 512 um
/d/sim_tools/basilisk_dl/basilisk/src/grid/tree.h:1007: Assertion `mem_data (L->m,i,j)' failed.
/d/sim_runs/T094/F_L11/run.sh: line 5:  1450 Aborted                    OMP_NUM_THREADS=1 /d/sim_runs/T092/crown_eaafe4c3.exe /d/sim_runs/T091/drive_F.bin /d/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15/source/melt_history.csv 11 800
```

- Last 3 `crown.log` rows:

```text
379 1236.06 133.875 9.8885 34 2.125 9.30345 10.125 1542.27 0.00324379 10.625
380 1236.72 134.125 9.89376 34 2.125 9.30324 10.125 1542.28 0.00324379 10.625
381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625
```

- Last 3 files written in the directory, including runner metadata: `exitcode.txt` — 7 B (2026-12-15 02:03:13); `stderr.log` — 418 B (02:03:13); `crown.log` — 27,307 B (02:03:07).
- Last 3 simulation artifacts (excluding `exitcode.txt` and `stderr.log`): `crown.log` — 27,307 B (02:03:07); `fields_far_0380.bin` — 20,971,560 B (02:02:57); `fields_near_0380.bin` — 20,971,560 B (02:02:56).

## X_L10

- Exit code: `139` (segmentation fault).
- `stderr.log` last 40 lines (the file contains only these 2 lines; verbatim):

```text
crown: maxlevel 10 (dx 0.5 um), t_end 800 ns, mode A, H_A 2 um, rho_gas 1 kg/m3, L0 512 um
/d/sim_runs/T094/X_L10/run.sh: line 5:  1454 Segmentation fault         OMP_NUM_THREADS=1 /d/sim_runs/T092/crown_eaafe4c3.exe /d/sim_runs/T091/drive_x.bin /d/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15/source/melt_history.csv 10 800
```

- Last 3 `crown.log` rows:

```text
606 1218.38 0.25 9.747 2 0.25 0.785328 9.75 1637.84 0.00885251 47.25
607 1218.48 0.25 9.74781 2 0.25 0.783696 9.75 1637.84 0.00885251 47.25
608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25
```

- Last 3 files written in the directory, including runner metadata: `exitcode.txt` — 7 B (2026-12-15 01:45:39); `stderr.log` — 321 B (01:45:38); `crown.log` — 41,581 B (01:45:36).
- Last 3 simulation artifacts (excluding `exitcode.txt` and `stderr.log`): `crown.log` — 41,581 B (01:45:36); `fields_far_0600.bin` — 20,971,560 B (01:45:15); `fields_near_0600.bin` — 20,971,560 B (01:45:14).

## Memory evidence and scope

No per-process memory/working-set samples or peak-memory counters were present in these run directories' `job.json`, `stderr.log`, or other run artifacts examined. The processes had already exited when inspected, so memory usage near failure cannot be established from the available records. This is **unavailable evidence**, not evidence that memory was small.

The corrected `T094/corrected_eaafe4c3` batch was not stopped or modified.
