# T093: it15 camera branch C0, without the measured spatter mask (owner: codex) — status: ready
PREREG S-v0, camera branches. it15's archived images (`image_v3r_t28`, scenario `v3_rim_kz`) zero the native radiance below the **measured** spatter-top height (rim_occlusion). C0 is the same imaging with that mask removed. It is the clean baseline for the computed-occlusion branch C2, which follows once the VOF gives h(t).

## Steps
1. **Re-image it15.** Use exactly the command, tables, series (high), filters, workers and +28 ns offset that produced `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\image_v3r_t28`. Change only:
   - `--scenarios configs/imaging/v3_kz_C0.yaml`
   - `--out ...\it15\image_C0_t28`

   The config diff against v3_rim_kz is only the removed `rim_occlusion` line. Use up to 32 workers, but leave cores for T091 and T092 if they are still running.
2. **Metrics and frames:**
   - Run the same scorecard and metrics scripts used for it15 (`metrics_b_sa_high.csv` and friends).
   - Produce the same early and late frame figures as `results/figures/frames_T078it15_early.png` / `_late.png`, named `results/figures/frames_T078it15_C0_early.png` / `_late.png`.
3. **Comparison table** `results/T093/C0_vs_rim.md`. Per S4 frame (80–730 ns): σx, σz, centroid height, L/L300 and n_sat, for the archived v3_rim_kz and for C0. Add the 80–250 ns light log-RMSE and L730/L300 for both.
4. Commit `results/T093/`, the two figures, and the C0 metrics CSVs (copied into `results/T093/`).
5. Write `handoff/to_claude/T093.md` and push.

## Not allowed
- Any change other than the scenario file.
- Re-running hydro.
