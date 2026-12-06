---
id: T069
title: P1 polish Stage A, re-image T060 xg4 G0wr and T061 xg4 G0wrr (it2) with the corrected imaging chain v3_rim
owner: codex
status: running
started: 2026-12-06T14:24:58.1337159+08:00
depends: []
milestone: D2
est_time: 2-4 h with ~8 workers (runs next to T070, which uses 64 cores)
priority: high (PREREG_v0 'P1 polish', review_1206; the user approved restarting the workstation on 2026-12-06)
---

## Background
Review 1206 (docs/review_1206.md) found real bugs in the forward imaging (I1–I6). Examples:
- **I1:** the Voigt wavelength grid was set by the row's broadest Stark profile, and line wings were integrated outside the filter. On the T060 frames, the self-absorbed image is brighter than the thin one by up to ×1.62 at 50 ns, which is impossible.
- **I2:** lines and continuum were transferred separately.
- **I3:** populations were log-interpolated in Y, which removes the dilute halo.
- **I4:** the 10 ns gate integrated only ~7.5 ns.
- **I5:** the imaging used the pre-RKL uservar T.

The fixes are switched on by `configs/imaging/v3_rim.yaml` (identical to `v2_rim.yaml` plus `spectral: v3`, `trace_linear`, `gate_exact`, `T_from_p`). The legacy path is unchanged. 73 cloud tests pass.

## Steps
1. Pull ws. `git rm handoff/to_codex/PAUSE-1205b.md` (the user lifted the pause on 2026-12-06), then commit and push. Run the full pytest.
2. Re-image both runs exactly as their production primary rim (`image_v2r_t28`), with the same tables `D:/sim_runs/tables/v1d`, `--series high`, `--t-offset-ns 28`. Change only `--scenarios configs/imaging/v3_rim.yaml` and the output directory:
   - T060 `high_xg4_G0wr/it2` → `results/T069/T060_xg4/image_v3r_t28`;
   - T061 `high_xg4_G0wrr/it2` → `results/T069/T061_xg4rr/image_v3r_t28`.
   Use ~8 workers in total, because T070 runs at the same time. If one snapshot takes far longer than about 10× a v2r snapshot, report it before going on.
3. Run peak_lift on both, as for T060.
4. Check that all 29 frames are finite and gain t_ref = 300 ns.
   - **Acceptance check:** for each frame, the unblurred self-absorbed radiance ≤ thin radiance pixelwise (frames_b_sa.npz vs frames_b_thin.npz). Report the max ratio.
5. Report b_sa_high for both runs, side by side with the v2r numbers:
   - the 8 primary frames (80, 150, 160, 180, 200, 250, 260, 300 ns): σx, σz, zc, L;
   - L730/L300;
   - the decay time 300–630 ns;
   - the peak-lift table 150–630 ns;
   - the 20/30/50 ns sa/thin radiance ratios.
6. Archive and write tasks/T069.report.md. Hand off with handoff/to_claude/T069.md. Do not interpret.

## Acceptance
- All frames finite, sa ≤ thin (ratio ≤ 1 + 1e-9).
- Numbers come from the archived files (SHA-256).

