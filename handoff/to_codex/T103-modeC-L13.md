# T103: mode C convergence members at 0.0625 µm (L13) on the main-workstation WSL (owner: codex) — status: ready
This is the grid-convergence pair for VOF mode C (PREREG "S-v1 mode C" and its amendment 1; production at L12 runs on bvrop8c). The reasoning is in docs/DECISIONS.md, 2026-12-17 04:10. T098 is done, so the main WSL has room. **Do not touch the running X_L13 / F_L13.**

1. **Build** from this commit's `spatter/crown.c` (sha256 must start with `ce34aeab`):
   ```
   qcc -O2 -Wall -fopenmp crown.c -o crown_mc -lm
   ```
   Use the same qcc as X_L13/F_L13.
2. **Gas table** (about 810 MB). Build it in WSL; do not commit it:
   ```
   python3 scripts/spatter_drive.py gas --window results/T100/it15_p_window.npz --crater results/T078/it15_setup/lip_tables/crater.txt --out <W>/gas_it15
   ```
   Required checksums:
   - `<W>/gas_it15.bin`: sha256 `99987255a482038fdf5d68e7c91150d8e070a0deadb834a5f25eb2c047d0ed78`, the bvrop8c production table. Stop and hand off if it differs.
   - The window: sha256 `ac3bfa01…`.
   - Copy the crater file to `<W>/crater_it15.txt`. Its sha256 is `281d2dae…`.
3. **Launch two members,** detached like X_L13/F_L13, each in its own run directory. Use the same drive_x.bin / drive_F.bin / melt_history_it15.csv as X_L13/F_L13. Environment for both:
   ```
   OMP_NUM_THREADS=8 CROWN_FIELDS=2 CROWN_POOLGEOM=2 CROWN_GAS=<W>/gas_it15.bin CROWN_CRATER=<W>/crater_it15.txt
   ```
   | id | arguments |
   |---|---|
   | X_L13_mC | `drive_x.bin melt_history_it15.csv 13 800 C` |
   | F_L13_mC | `drive_F.bin melt_history_it15.csv 13 800 C` |

   Before the commit, check that each run directory has a `modeC.log` with rows, and that `run.err` has no `load_gas` error.
4. **Commit the launch** to results/T095/progress.md: PIDs, directories, both sha256 values. Add both members to every two-hourly progress entry, with the last crown.log row, the last modeC.log row and the warning count.
5. **When each member finishes:**
   - Copy `crown.log`, `modeC.log`, `facets_*.dat` and `pieces_*.dat` to `results/T095/<id>/`. No fields, no poolcells.
   - Run `python scripts/spatter_metrics.py "<id> 0.0625=results/T095/<id>/crown.log"` and save the output to `metrics.txt`.
   - Push, and write `handoff/to_claude/T103.md` once both are done or failed.
   - **Partial snapshot:** whatever state the members are in at 2026-12-18 08:00 +08:00, copy `crown.log` + `modeC.log` + facets/pieces to `results/T095/<id>_partial/`, then push. No handoff.
