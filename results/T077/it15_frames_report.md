# T077 it15 frames-first report

- Solver it15 reached 800 ns and exited successfully; shock-track extraction exited 0 through 800 ns.
- Strict v3 rim imaging (Stark strict, subpixel 1, band b, +28 ns, 500 um defocus) exited 0; `metrics_b_sa_high.csv` has 29 unique frames (0–740 ns), matching 29 radiance frames.
- Figures use the matched T060 row, fixed T075 it10 row, and T077 it15; each simulated member is normalized with its own 300 ns gain.
- Scorecard: shock log-RMSE 0.093 (21 points); 80–250 ns light-trend log-RMSE 0.26 (6 frames); >=150 ns / all-frame trend 0.27 / 0.26; L730/L300 0.090; decay time 300–630 ns 168 ns.
- `n_sat` at 150/160/180/200/250 ns: 532 / 362 / 0 / 0 / 0. T077 it15 imaging metadata: strict / 1 / revision 00d6a528.
- The T075 it10 reference scorecard row reports imaging provenance unknown; T060 matched and T077 it15 are strict / subpix 1.
- Outputs: `scorecard_it15.md`, early/late PNGs, copied SA metrics, image summary and shock track. No raw hydro fields included.