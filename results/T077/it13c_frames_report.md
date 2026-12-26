# T077 it13c frames-first report

- Solver reached 800 ns, rc 0; imaging and shock track exited 0. Validated 29 distinct band-b SA frames.
- Early/late figures use the it14b layout: S4, matched T060, fixed T075 it10, and it13c. Each simulation uses registered 500 um defocus and its own 300 ns gain, with +28 ns alignment.
- Picard gate not met: absorbed-energy mismatch +2.66%, corrected source-mass change -14.05%. Wall-pressure relative L2 0.5562 and transmission relative L2 0.0671 measure parent it12c, not this hydro run. Total source mass is `vaporised_mass_kg` (already includes PE).
- Corrected convergence: `pe2_thin_G0wr_r36_retry1/it13/convergence_check.json`.

| Metric | T060 matched | T075 it10 fixed | T077 it13c |
|---|---|---|---|
| L trend log-RMSE 80-250 ns | 0.26 (n=6) | 0.38 (n=6) | 0.30 (n=6) |
| L730/L300 (exp 0.107) | 0.138 | 0.119 | 0.183 |
| decay time 300-630 ns (exp 182) | 221 | 202 | 239 |
| shock log-RMSE vs Fig. 3d (limit 0.10) | 0.082 (n=21) | 0.099 (n=21) | 0.082 (n=21) |

Full table: `scorecard_it13c.md`.
