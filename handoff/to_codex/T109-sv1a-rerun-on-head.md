# T109: S-v1a reruns on current ws HEAD (owner: codex) — status: runninstarted: 2026-12-18 07:15:14 +08:00
g
Engineering verification, not scored. Build ONE Windows MPI PVTE+TC/RKL executable from ws HEAD (this card's commit or later) with the T106/T108 recipe, `wall_move.o` in the extra objects. Record its SHA-256. **Do not touch T103.**

Why: T107 ran on c59136f3, which predates amendment D (donorless/trapped fallbacks, v2b floor-fixed tables) and the astra 1217-E fixes (runtime floor clip, thin-wall-only first order, wall_epochs.log). Its two aborts are therefore not evidence against the current code. T108 rplR aborted on a cover straddle (ctrl ring open at its step start, replay step starts after the legacy ring wall covered it); HEAD now moves a straddle amount to the first open cell above and aborts only on a non-straddle.

## Runs (archived it15 setup, -dec 16 1)
Priority order — launch as many as fit **without oversubscribing** (keep total busy logical CPUs ≤ 90% including COMSOL and T103; check before each launch; queue the rest to start when a slot frees):
1. **rplR2:** `LIP_REPLAY=read`, `LIP_REPLAY_DIR=<T108 ctrlW run dir>`, no wall.bin, tstop 40 ns, dbl at 40 ns. Compare against ctrlW at 40 ns (per-field max|Δ|/max|ref|, final budget rows M_src/E_src/M_Cu). Count `S-v1a replay: straddle` lines over all rank logs and sum their kg.
2. **dryF_pc2:** table `results/S-v1a_gates/tables/wall_F_L12_pc_v2b.bin.gz` (gunzip; check sha256 of the uncompressed file starts d598f3fa), tstop 800 ns, dbl every 2.5 ns as before.
3. **ctrlW800:** no wall.bin, `LIP_REPLAY=write`, tstop 800 ns (this becomes the control + replay source for the scored pairs later; keep its run dir and all replay_<rank>.bin).
4. **dryX_mC2:** table `wall_X_L12_mC_v2b.bin.gz` (b216a001…), tstop 800 ns.
5. **dryX_pc2:** table `wall_X_L12_pc_v2b.bin.gz` (73dc2bc8…), tstop 800 ns.

## Report (results/S-v1a_gates/T109_report.md + small logs in T109/)
- rplR2: exit, comparison table, straddle count/mass, any ConsToPrim lines (also grep the T108 **ctrlW rank 1..15** logs for ConsToPrim at or near step 3649 and say whether ctrlW had the same warning).
- Each dry run: exit, last t, wall time, and from wall_epochs.log the terminal (or last) row plus the max over the run of: created, failed, fb_cover, fb_groups, fb_maxdist, c2p failures, max_res. Any abort: the last 30 lines of every rank log that printed a `!` line.
- Interim push when rplR2 and dryF_pc2 are done or have aborted (do not wait for the 800 ns runs); final push when all finish. Write handoff/to_claude/T109.md at each push (one line: status + what's next).
