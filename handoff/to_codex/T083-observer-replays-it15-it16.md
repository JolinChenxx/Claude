# T083: observer-on replays of it15 and it16 (owner: codex) — status: ready

Purpose: diagnostic only (P2-SR Stage 0 extended to the actual chain states; review 1211-M). No Picard update and no physics change. This uses the 32 idle cores.

1. Using the v1x9o build (from T080), make two fresh 16-rank runs with `LIP_OBS_SOURCE=1`:
   - `D:\sim_runs\T083\it15_obs`: exactly the inputs of `d:/sim_runs/t078/pe2_thin_g0wr_v1x9_r3/it15` (same source/, lip_tables, ini, grid, crater; copy the source/ directory so the run keeps its own NPZ);
   - `D:\sim_runs\T083\it16_obs`: likewise from it16.

   Run each to 800 ns.
2. **Determinism check.** Compare `budget.csv` and `surftrans_*.txt` with the original it15 and it16, byte for byte. Report the first differing row if any. Identical outputs prove the map F is deterministic and the observer read-only at production length.
3. Then run `python scripts/p2sr_stage0.py <run> --out results/T083/stage0_<it>.md` on each run. The run keeps its own NPZ, so no --source is needed.
4. Hand off `T083.md` with both trigger verdict lines, the tables and the determinism result.

Do not touch the T081 round-1 runs.
