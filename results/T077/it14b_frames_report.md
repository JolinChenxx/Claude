# T077 it14b frames-first report

- Solver completed at 800 ns, rc 0. Image and shock jobs also exited 0; 29 unique SA frames validated.
- Early/late PNGs use the it13b row layout, with matched T060 and fixed T075 it10 references, band-b SA, +28 ns, registered 500 um defocus (218 um disk radius), and each member's own 300 ns gain.
- See `scorecard_it14b.md`: shock log-RMSE 0.071 (21 points; limit 0.10); light trend log-RMSE 80-250 ns 0.24 (6 frames); L730/L300 0.222 (experiment 0.107).
- Convergence gate not met. Target absorbed-energy mismatch +7.90%; corrected source-mass change +6.53%; wall-pressure relative L2 0.523 and transmission relative L2 0.0591 measure the it13b feedback defect.
- Corrected convergence record: `pe2_thin_G0wr_r25/it14/convergence_check.json`.
