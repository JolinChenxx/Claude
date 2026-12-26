# T120 it0 | First calibrated partial

G0wr 16x1, MPI PID 38364. Complete DBL 128 covers solver 319.9708 ns. Twelve C0 band-b self-absorbed low-series exposures are complete through experiment 280 ns. The registered 280 ns experiment gate uses solver 308-318 ns. Its pre-gain signal was 70863267.00224961. The experiment's interpolated L at 300 ns was 221416.33333333334, using 280 and 340 ns. The resulting fixed gain is 0.003124557231129413 at 0 um defocus.

[Comparison PNG](low_C0_vs_S3.png) shows matched S3 times with missing frame labels. [Metrics](comparison.csv) include the supported calibrated frames. The collector initially stopped when Pillow rejected a float-mode PNG. The existing validated radiance and gain were retained. Export now converts the rounded camera values to uint8 before PNG encoding. No solver or radiance run was repeated.
