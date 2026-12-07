# T071 it5 quick-look frames (frame-first handoff)

T071 C G0wr it5 reached 800 ns. The v2 quick-look completed and the requested `T071it5` frame figures are generated. No interpretation is added here; the quick-look setup is deliberately v2_rim.

- Figures: `results/figures/frames_T071it5_early.png`, `results/figures/frames_T071it5_late.png`
- T071 it5 metrics: `results/T071/quicklook_C_G0wr_it5/image_v2r_t28_retry4/metrics_b_sa_high.csv`
- Quick-look summary: `results/T071/quicklook_C_G0wr_it5/image_v2r_t28_retry4/image_summary.json`

Camera high-band `L(t)/L(300)` and `n_sat` (experiment and T071 C G0wr it5 model):

| t (ns) | Experiment L/L300 | Experiment n_sat | T071 it5 L/L300 | T071 it5 n_sat |
|---:|---:|---:|---:|---:|
| 20 | 0.8296 | 0 | 1.1552 | 520 |
| 50 | 1.2330 | 68 | 1.6737 | 902 |
| 80 | 1.2601 | 29 | 1.9055 | 990 |
| 150 | 1.2913 | 17 | 1.8624 | 820 |
| 180 | 1.2837 | 0 | 2.0962 | 956 |

Definitions: `L` is the camera metric column; each series is normalized by its own interpolated `L(300)`; `n_sat` is read directly from each metrics CSV.

Scorecard and shock-track remain pending and will follow this frame-first handoff.
