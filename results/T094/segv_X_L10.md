# T094 original X_L10 segfault diagnostics

Run: `D:\sim_runs\T094\X_L10` (first batch, run started 2026-12-15 01:11:32 +08; PID recorded in `job.json` was 53560). Exit code 139 at final logged `t_ns=608`. The data and run directory remain untouched.

## stderr/stdout tails

`stderr.log` contains only these two lines, so both are the full file and also its last-30-line tail:

```text
crown: maxlevel 10 (dx 0.5 um), t_end 800 ns, mode A, H_A 2 um, rho_gas 1 kg/m3, L0 512 um
/d/sim_runs/T094/X_L10/run.sh: line 5:  1454 Segmentation fault         OMP_NUM_THREADS=1 /d/sim_runs/T092/crown_eaafe4c3.exe /d/sim_runs/T091/drive_x.bin /d/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15/source/melt_history.csv 10 800
```

`stdout.log` is empty (0 bytes; no output lines). The solver's progress was written to `crown.log`.

## Last five `crown.log` rows

```text
604 1218.18 0.25 9.74543 2 0.25 0.785325 9.75 1627.63 0.00885251 46.75
605 1218.28 0.25 9.74622 2 0.25 0.785328 9.75 1637.84 0.00885251 47.25
606 1218.38 0.25 9.747 2 0.25 0.785328 9.75 1637.84 0.00885251 47.25
607 1218.48 0.25 9.74781 2 0.25 0.783696 9.75 1637.84 0.00885251 47.25
608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25
```

## Last-written morphology/field files

| File | Size (bytes) | Last write (+08:00) |
|---|---:|---|
| `facets_0600.dat` | 4,232 | 2026-12-15 01:45:12 |
| `pieces_0600.dat` | 202 | 2026-12-15 01:45:12 |
| `fields_near_0600.bin` | 20,971,560 | 2026-12-15 01:45:14 |
| `fields_far_0600.bin` | 20,971,560 | 2026-12-15 01:45:15 |

## Memory evidence

No free-memory or per-process working-set sample for PID 53560 / the solver PID 1454 near the failure was recorded in `job.json`, run stdout/stderr, or the available T094 monitoring artifacts. Memory at failure is therefore unknown; no value is inferred.

## Batch comparison and current state

Compared the first batch (`D:\sim_runs\T094\<id>`) against `D:\sim_runs\T094\corrected_eaafe4c3\<id>` at each shared integer `t_ns`, across all 11 numeric `crown.log` columns. Every shared row is numerically identical (maximum absolute delta 0) through the current corrected-batch endpoints; see the new comparison table in `results/T094/progress.md`.

Corrected-batch X_L10 has **not** crashed: it was still running at `t_ns=486` when sampled. Corrected X_L11 and F_L11 were also still running (213 and 218 ns). The new range-index production batch is running separately; no jobs were stopped.
