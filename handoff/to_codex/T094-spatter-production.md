# T094: spatter v0 VOF production + figures + camera C2 (owner: codex) — status: ready after T092 passes
PREREG: S-v0 and amendment A1 (end of docs/PREREG_v0.md). **Deadline:** figures by Wednesday 12-16 14:00 Beijing. Start the runs as soon as T092's three smoke gates pass; this card is on the critical path.

## UPDATE 2026-12-15 02:45 — production set is batch 3
Build with Basilisk `grid/tree.h` switched to `memindex/range.h` (the mmap index crashes under MSYS2), crown.c at b50c887a+, run under `D:\sim_runs\T094\range\<id>` with `CROWN_FIELDS=2` (field windows only at the figure times). Earlier batches are kept for the record only.

## Inputs
- Build: Basilisk `crown` from T092 (MSYS2), compiled from **spatter/crown.c at eaafe4c3 or later** (astra round-2 wall fix; T092 gates must be rerun with this version). Record the hash.
- Drives: `results/T091/drive_x.npz` and `drive_F.npz` → `.bin`. Either regenerate with `scripts/spatter_drive.py face` exactly as in T091, or reuse `D:\...\T091\drive_x.bin` / `drive_F.bin` if they match the SHA-256 values in results/T091/T091.md.
- Melt history: `results/T091/melt_history_it15.csv` (used for both X and F: "F-pressure | X-pool").

## Steps

1. **Run matrix.** All mode A, 800 ns, field dumps on (default). Each run in its own directory under `D:\sim_runs\T094\<id>`:

   | id | drive | maxlevel (dx) | extra args | threads |
   |---|---|---|---|---|
   | X_L11 | x | 11 (0.25 µm) | — | 12 |
   | F_L11 | F | 11 | — | 12 |
   | X_L12 | x | 12 (0.125 µm) | — | 16 |
   | X_L10 | x | 10 (0.5 µm) | — | 4 |
   | X_L11_HA1 | x | 11 | `A 1` | 8 |
   | X_L11_HA4 | x | 11 | `A 4` | 8 |
   | X_L11_rg05 | x | 11 | `A 2 0.5` | 8 |
   | X_L11_rg2 | x | 11 | `A 2 2` | 8 |

   - **Command:** `OMP_NUM_THREADS=<n> ./crown drive_<x|F>.bin melt_history_it15.csv <maxlevel> 800 <extra>`.
   - **Disk:** each run writes about 42 MB per 10 ns, about 3.4 GB per run.
   - **Progress:** every 2 h, append each run's last `crown.log` line to `results/T094/progress.md` and push. Claude watches these.
   - **If X_L12 cannot reach 800 ns** by Wednesday 08:00 Beijing, leave it running and report the time it reached.

2. **As soon as X_L11 and F_L11 finish**, run in the lipsim env:
   ```
   python scripts/spatter_occlusion.py --vof D:\sim_runs\T094\X_L11 --out results/T094/occl_X.csv
   python scripts/spatter_occlusion.py --vof D:\sim_runs\T094\F_L11 --out results/T094/occl_F.csv
   python scripts/spatter_render.py --vof D:\sim_runs\T094\X_L11 --vof2 D:\sim_runs\T094\F_L11 --label "X (it15 input pressure)" --label2 "F (it15 feedback pressure | X pool)" --fields results/T091/fields_x_v2.npz --export D:\sim_runs\T091\export\it15_fields.npz --out results/T094/figs
   ```
   Use only the `_v2` replay (fixed hook). If it is not available yet, run the command without `--fields` and add F2a later. Figures go to `results/T094/figs/X/` and `/F/`, with F3 at the top level.

3. **Camera C2 re-imaging** of it15. Same command as T093/C0, with `--scenarios configs/imaging/v3_kz_C2X.yaml` (out `image_C2X_t28`), then `v3_kz_C2F.yaml` (out `image_C2F_t28`). Then:
   - the same metrics and frame figures as T093, named `frames_T078it15_C2X_*.png` / `_C2F_*`;
   - append C2X and C2F columns to the T093 comparison table in `results/T094/camera_C0_C1_C2.md`.

4. **Small preview pack for Claude**, committed: `results/T094/preview/`, containing:
   - all `crown.log` files;
   - `pieces_*.dat` and `facets_*.dat` of X_L11 and F_L11 every 10 ns;
   - the near-window `fields_near_*.bin` of X_L11 at solver 78, 108, 128, 158, 178, 228, 328 and 528 ns (nearest 10 ns file).
   - Do **not** commit the far-window bins or the full run directories.

5. **Handoffs:**
   - `handoff/to_claude/T094a.md` as soon as X_L11 and F_L11 plus step 2 are done;
   - `T094b.md` after C2;
   - `T094c.md` for the remaining matrix members.

## Not allowed
- Physics edits to crown.c or the scripts. Engineering-only compile or path fixes are allowed if listed in the report.
- Any choice of scenario by agreement with the experiment.
