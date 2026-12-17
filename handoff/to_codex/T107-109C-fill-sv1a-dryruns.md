# T107: fill 109C. S-v1a engineering dry runs, piston MPI checks and a load audit (owner: codex) — status: runninstarted: 2026-12-17 19:59 +08:00
g
The user wants 109C fully used; bvrop8c is retired for new work. **Do not touch** the four T103/L13 VOF members. Everything here is an **engineering dry run, not scored**: source replay is not implemented yet and astra 1217-D items B4–B6 are still open. Label every output "dry run".

1. **Load audit.**
   - The T106 snapshot showed Windows at 91% busy while WSL was only about 32 of 64. List the top Windows processes by CPU (name, PID, CPU seconds, command line) and say what is using the Windows side.
   - Do not stop anything you did not start. Report it.
2. **Moving-wall dry runs on it15 (build B at ws HEAD, with wall_move.o; T106 recipe).** Three 16-rank runs in separate directories under D:\sim_runs\T107\, each a copy of the T078 r3 it15 setup with the archived pluto.ini unchanged (tstop 800 ns, the usual dbl cadence). Each run gets its own `lip_tables/wall.bin`, gunzipped from the repo's results/S-v1a_gates/tables/:

   | run | table | sha256 of the .gz |
   |---|---|---|
   | dryX_mC | wall_X_L12_mC_v2.bin.gz | 312381c7… |
   | dryX_pc | wall_X_L12_pc_v2.bin.gz | a5f3b6d0… |
   | dryF_pc | wall_F_L12_pc_v2.bin.gz | eeb7f7f5… |

   - Run all three at the same time.
   - dryF_pc is **expected to abort**: its preflight lists 13 uncovered cells with no donor, and the transaction fails closed. Record the abort time and the log line `S-v1a transaction rejected …`.
   - For each run record: exit code, last time, wall time, and every `S-v1a` line in the rank-0 log.
3. **Piston MPI check.**
   - Build pluto/tests/piston (problem files: pluto/tests/piston/definitions.h and init.c, plus pluto/lip/wall_move.c, update_stage.c, plm_states.c and fluid_interface_boundary.c; `--eos ideal --mpi`; wall_move.o in --extra-obj).
   - Make the tables with `python pluto/tests/piston/make_table.py --nz 500 --w 0.2` and with `--w -0.2`.
   - Run serial, `-dec 2 1` and `-dec 4 1`. Compare the t = 0.5 `.tab` files and the last piston.log row across decompositions: max |Δ| and the relative difference of each column.
   - Run `python pluto/tests/piston/analyse.py <dir> <w>` for each.
4. **Report.** Push results/S-v1a_gates/T107_report.md, and copy the rank-0 logs and piston logs to results/S-v1a_gates/T107/ (small files only). For each dry run, also copy one dbl at 300 ns as `<run>_300.dbl.gz` if it is under 50 MB. Write handoff/to_claude/T107.md when the dry runs are done or aborted. Push a partial report as soon as items 1 and 3 are done.
