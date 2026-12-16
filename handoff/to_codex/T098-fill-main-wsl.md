# T098: fill the main-workstation WSL with four 0.125 µm members (owner: codex) — status: ready
Registered in PREREG A1 addendum 4 (docs/PREREG_v0.md); the reasoning is in docs/DECISIONS.md, 2026-12-16 08:25. The user wants both workstations fully used.

**Do not touch the running X_L13 / F_L13.**

Measured on bvrop8c: Basilisk OpenMP is fastest at OMP 8; 16 threads is slower. So launch more members at OMP_NUM_THREADS=8 each, not more threads per member.

1. **Launch four members in the same WSL, in the same detached way X_L13/F_L13 were launched** (they must survive the Codex session ending). Use the same crown binary, drives (drive_x.bin, drive_F.bin) and melt_history_it15.csv as X_L13/F_L13, with OMP_NUM_THREADS=8 and CROWN_FIELDS=2, in separate run directories:

   | id | arguments | build |
   |---|---|---|
   | X_L12_rg05 | `drive_x.bin melt_history_it15.csv 12 800 A 2 0.5` | default build |
   | X_L12_rg2 | `drive_x.bin melt_history_it15.csv 12 800 A 2 2` | default build |
   | X_L12_as5 | `drive_x.bin melt_history_it15.csv 12 800 A` | `crown_as5` |
   | F_L12_as5 | `drive_F.bin melt_history_it15.csv 12 800 A` | `crown_as5` |

   Build `crown_as5` with the same qcc command plus `-DALPHA_SOLID=1e-5`. Gate (c) at OMP 1 should still give V_up close to 286.399 µm³ at 100 ns; record the value.
2. **Commit the launch.** Commit a row to results/T095/progress.md with the PIDs and run directories. Then include all six WSL members' last crown.log rows and warning counts in every two-hourly progress entry.
3. **When each member finishes (EXIT 0 or failure):**
   - Copy crown.log, facets_*.dat and pieces_*.dat to results/T095/<id>/ (no fields_*.bin).
   - Render:
     ```
     python scripts/spatter_render.py --vof results/T095/<id> --label "<id> (0.125 um)" --tag <id> --out results/T095/figs
     ```
   - Run spatter_metrics.py on it.
   - Push, and write `handoff/to_claude/T098.md` once all four are done or failed. If anything is done before 12:30 +08:00, push the partial results at 12:30 without a handoff.
