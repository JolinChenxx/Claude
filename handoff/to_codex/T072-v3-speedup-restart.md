# Urgent Imaging Speedup: Restart `v3_rim_kz --filters b` on Optimized `_band_image_v3` (Zero Physics Change)

Date: 2026-12-09 00:06 +08:00
Applies to: `handoff/to_codex/T072-it8-phase0-fasttrack.md` and `tasks/T075-pwall-relax.md`

## Why Restart Now
At 23:33:47, the two 30-worker `v3_rim_kz --filters b` jobs (`PE it8` and `BDPE it8`) had completed only `6/154` snapshots in ~2 hours (~50 hours projected, blocking `G0wrr it6`, `T071 B/C`, and `T075` for 2+ days).

Root cause diagnosed and fixed in `src/lipsim/image/forward.py` + `src/lipsim/image/run.py` (**zero physics change**, `< 2e-8` relative difference vs original, `check_provenance.py` 0 violations):
1. **Exact axisymmetry** on `|x|` (`2x` speedup, bit-identical).
2. **Exact active-shell & active-ray trimming** per row/line (`5–25x` speedup: skips cold ambient outer shells and rays outside the active plume radius).
3. **Exact optically-thin line shortcut** (`tau_bound < 1e-8` with wings > 1000 HWHM inside filter band: skips `_formal_chunked` on empty/ultra-thin rows & lines).
4. **BLAS/OpenMP single-thread pinning** (`OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1`) for spawned imaging workers to prevent 30×64 thread oversubscription.

Local synthetic benchmark (`G0wr`-like `180 x 140` plume, `nist+kurucz` filter `b`): **14.23 s -> 0.688 s (20.7x faster on 2 rows; 4.62 s for a full 180-row snapshot, >100x faster overall!)**.

## Immediate Action
1. Pull latest `origin/ws` and run `pytest tests/test_image.py tests/test_v3_fast_exact.py tests/test_target_pwall_relax.py` to confirm all P1 polish imaging tests pass on the workstation.
2. Cleanly stop the two slow `6/154` `PE it8` and `BDPE it8` imaging processes and relaunch them on the updated code with `configs/imaging/v3_rim_kz.yaml --filters b` (30 + 30 workers).
3. Once `PE it8` and `BDPE it8` complete (expected in minutes), immediately generate and push:
   - `results/figures/frames_T072it8_early.png`
   - `results/figures/frames_T072it8_late.png`
   - `results/P1/scorecard_T072it8.md`
4. Immediately complete `T072_retry2 G0wrr it6` (`v3_rim_kz.yaml --filters b`) and `T071 B it5` (`v3_rim.yaml --filters b`) vs `T071 C it5` (`v3_rim_kz.yaml --filters b`) frames + scorecards, then start `tasks/T075-pwall-relax.md` overnight.
