# T120 it0 terminal hydro

G0wr 16x1, MPI PID 38364, reached exactly 800 ns in 321 complete dumps and exited 0. The terminal shock collector supports 22/22 observations, with log-RMSE 0.574771. Cumulative gas absorption at solver 150 ns was 105.426 microjoules. The terminal plume image collector is still running.

The mode C pressure export completed. Its first projection attempt stopped because the registered P2-SR helper requires a run record. That record was reconstructed from the actual terminal budget, target metadata, saved launch, verifier hash and exit status. The unmodified projection helper then passed its strict feedback-history checks. The recorded same-run absorption mismatch is -55.11%; it is not a continuation pass. No it1 was launched. The dispatcher resumed on the existing gas table without rerunning hydro.
The first F mode A smoke wrapper exited 126 before crown ran because inline WSL shell arguments lost quoting. The retry uses a D:-resident shell script to preserve the argument vector and keeps the failed attempt on disk.

Terminal plume processing completed. The calibrated C0 band-b SA low series contains 22 of 22 experiment gates through 750 ns within the 800 ns solver run. The registered 280 ns exposure gives gain 0.003124557231129413. Later scheduled experiment gates remain missing because they are beyond solver coverage. See [plume metrics](comparison.csv) and [calibration metadata](plume_summary.json).
