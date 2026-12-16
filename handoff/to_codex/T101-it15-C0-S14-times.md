# T101: it15 C0 band-b frames at the S14 composite times (owner: codex) — status: ready
For the synthetic Fig. 4e2 composite (docs/analysis_1216_synthesis.md, W1). Run this after T100 or in parallel; it is independent.

1. Run the same imaging as T093 C0: strict v3, band b, SA, high defocus, +28 ns alignment, the same tables and LUT. Add the experiment times 150, 210, 330 and 500 ns (solver 178, 238, 358 and 528 ns), together with the usual S4 frame list. Use the native dbl nearest to each solver time (2.5 ns cadence); record the dbl actually used.
2. Save `results/T101/C0/frames_b_sa.npz`, with the same keys as results/T094/camera/C2X/frames_b_sa.npz (t_ns, radiance, um_per_px), and `metrics_b_sa_high.csv`. Also copy the T093 C0 `frames_b_sa.npz` to `results/T101/C0_T093/`, so that it is archived in the repo.
3. Push, and write `handoff/to_claude/T101.md` listing the times and the dbl indices used.
