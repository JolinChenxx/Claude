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

## Change 08:25 (before launch), after T084
The it16 replay is replaced by a tiny-step sensitivity run. If it16_obs has already started, stop it (superseded; keep its data) and launch this instead.
- `D:\sim_runs\T083\it15_eps`:
  - a build.py continuation from it15 with `picard_relax = 0.0009765625` (2^-10), exactly as the T081 trials but with this α;
  - v1x9o build, `LIP_OBS_SOURCE=1`, 16 ranks, 800 ns;
  - run `p2sr_merit.py dispatch` first and save the manifest to results/T083/manifest_eps.json.
- This is a DIAGNOSTIC. It is not a P2-SR trial and does not count towards the chain.
- After it finishes, report the same gain and correlation table as T084 for it15 → it15_eps (all, early, late), plus ‖F_eps − F_15‖_w / ‖F_15 − x_15‖_w for pwall and trans.
- Keep it15_obs (the determinism replay) as specified.
