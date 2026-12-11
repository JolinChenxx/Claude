# T080 — P2-SR Stage 0: pressure observation replay (owner: codex) — status: ready

PREREG_v0 §P2-SR (declared 2026-12-11) Stage 0. This is diagnostic only: no Picard update, no physics change.

1. **Build.** Build v1x9o from branch `obs/p2sr-stage0` (43589eab = 91561f30 plus a read-only observer in lip_glue.c), using the same flags as build_v1x9. Do not replace build_v1x9.
2. **Read-only check.** Make two 16-rank fresh runs to 20 ns from the T079 x9 replay inputs: one with `LIP_OBS_SOURCE` unset and one with `LIP_OBS_SOURCE=1`. The `dbl` outputs and budgets must be byte-identical. If they are not, stop and hand off to me.
3. **Replay.** Run the T079 x9 replay again with v1x9o and `LIP_OBS_SOURCE=1`. Use the same frozen it14b source re-exported by v1x9, the same ini/grid/tables/crater, 16 ranks, and a fresh directory. Run to the end time of the target source grid (max `t` in target_source.npz), not 800 ns.
4. **Analysis.**
   ```
   python scripts/p2sr_stage0.py <run_dir> <that target_source.npz> --out results/T080/stage0.md
   ```
   Also run `pytest -q tests/test_p2sr_stage0.py`, which is a synthetic self-test needing scipy.
   Add to the report:
   - the obs file sizes;
   - the run wall time;
   - the replay dbl/budget identity with the T079 x9 replay up to the same time. The physics must be identical, because the only difference is the observer.
5. Push `results/T080/` and write `handoff/to_claude/T080-stage0.md`.

Do not stop running jobs; T075 untouched. Use slots as they free; this has priority over any new v1x7 work. The v1x7 chain is frozen after it16.

## Update 2026-12-12 08:00 (UTC+8): analysis with the fixed script
- Pull ws. `scripts/p2sr_stage0.py` was rewritten after astra 1211-M/N:
  - input binding to the run's own source/target_source.npz;
  - end-step join for B;
  - per-row radial interpolation for C;
  - contributor cover classes;
  - one common annulus × trapezoid mask with 95% support;
  - an explicit A2 trigger verdict.
- First run `pytest -q tests/test_p2sr_stage0.py tests/test_merge_surftrans_guard.py` and record the result.
- Then, for the T080 observer-on replay at 800 ns, run `python scripts/p2sr_stage0.py <replay dir> --out results/T080/stage0_report.md`. Also run it on the observer-off twin if that twin has obs files; it should not have them, in which case just note that.
- Observer identity: compare the observer-on and observer-off budget.csv and surftrans files byte for byte, or report the max relative difference. Record the result in results/T080/observer_identity.md.
- If the script raises, hand off the message verbatim. Do not work around it.
- Hand off `T080-stage0.md` with the report. This is cheap (Python only).
