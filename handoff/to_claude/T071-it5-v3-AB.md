# T071 it5 band-b comparison

[Early frames](../../results/figures/frames_T071it5_v3_AB_early.png) and [late frames](../../results/figures/frames_T071it5_v3_AB_late.png) compare the experiment, T060 v3r, T071 B it5 (NIST) and T071 C it5 (NIST plus Kurucz). Each model uses its own 300 ns gain.

Both jobs exited 0. Each member has 29 finite SA and thin frames. B has 80 pixels with SA/thin above 1 (max 1.0010264). C has 144 (max 1.0009064). Both pass the 1.01 tolerance with zero positive SA pixels at zero thin radiance.

[Scorecard](../../results/P1/scorecard_T071it5_v3_AB.md) and [B shock track](../../results/T071/v3_B_G0wr_it5/shock_track.csv).

| Plume time (ns) | Experiment L/L300 | Experiment n_sat | B L/L300 | B n_sat | C L/L300 | C n_sat |
|---|---|---|---|---|---|---|
| 20 | 0.8296 | 0 | 0.7982 | 0 | 1.1848 | 562 |
| 50 | 1.2330 | 68 | 1.5194 | 718 | 1.7211 | 958 |
| 80 | 1.2601 | 29 | 1.8011 | 866 | 2.0327 | 1142 |
| 150 | 1.2913 | 17 | 1.7582 | 696 | 1.9514 | 914 |
| 180 | 1.2837 | 0 | 1.9507 | 742 | 2.0948 | 950 |
