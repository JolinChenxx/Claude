# Handoff: Execute T076 Stage 1 (Self-Absorbed Kurucz+NIST NEC) on 48 Free Cores

- **Task card:** `tasks/T076-rad-transport.md`
- **Preregistration:** `docs/PREREG_v0.md` (`## P2-rad (T076)`)
- **Priority:** Start immediately on the 48 free physical cores alongside running 16-rank `T075` (do NOT disturb `T075`).

## Summary of Steps
1. Pull `origin/ws`, verify unit tests (`pytest tests/test_nec_esc.py tests/test_kurucz_damping.py`), and run `scripts/select_t076_radius.py` (~3 min, 32 workers) to lock `primary_R_um` and `bracket_R_um` from the frozen `T074` benchmark (`results/T076/radius_selection.{csv,md,json}`). Commit & push before hydro.
2. Run `scripts/build_t076_tables.py` (~2–4 min, 48 workers) to build and verify `v1e_kz_R{25,50,100}` (`results/T076/table_verification.md`). Commit & push verification report.
3. Run `scripts/make_t076_stage1_batch.py` and launch `python -m lipsim.batch configs/batches/T076_stage1.yaml --max-cores 48` (3 members × 16 MPI ranks = 48 cores to 800 ns).
4. Upon 800 ns completion, image all 3 members with `v3_rim_kz.yaml --filters b --t-offset-ns 28 --workers 16`, generate `results/figures/frames_T076_stage1_{early,late}.png` + `results/P1/scorecard_T076_stage1.md` + `tasks/T076.report.md` + `handoff/to_claude/T076_stage1_done.md`, and push to `origin/ws`. Do not launch Stage 2 until Stage 1 is reviewed.
