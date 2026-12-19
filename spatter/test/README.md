Smoke fixture for spatter/crown.c (T092).
- drive_test.bin: synthetic mode-A drive. p = 1e5 + 3e8 exp(-((t-60 ns)/36 ns)^2) exp(-(r/10 um)^2) Pa on t = 0..800 ns
  (0.05 ns), r = 0..28.7 um (25 rings), resampled by scripts/spatter_drive.py face (0.25 ns, excess over 1 atm).
  SHA-256 c6e93455c6f1740177df33062415bea3b52349d8671f9860e551764c21eb8575. Tracked with `git add -f` (*.bin is ignored).
- melt_test.csv: synthetic melt history (t_ns, D_m, R_m).
- crown_ref_*.log: Claude's Linux reference logs (regenerated whenever crown.c changes).
