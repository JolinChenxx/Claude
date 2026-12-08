# T072 G0wrr retry2 it6 band-b imaging

[Early frames](../../results/figures/frames_T072_G0wrr_it6_early.png) and [late frames](../../results/figures/frames_T072_G0wrr_it6_late.png) compare experiment, T060 v3r, BDPE G0wr it8, and BDPE G0wrr it6. Each model uses its own 300 ns gain.

Imaging exited 0. All 29 SA and thin frames are finite. SA/thin exceeds 1 at 252 pixels (maximum 1.002070). Zero pixels exceed 1.01 or have positive SA at zero thin radiance.

| Plume time (ns) | Experiment L/L300 | Experiment n_sat | G0wrr L/L300 | G0wrr n_sat |
|---|---|---|---|---|
| 20 | 0.8296 | 0 | 1.0092 | 0 |
| 50 | 1.2330 | 68 | 1.6789 | 858 |
| 80 | 1.2601 | 29 | 2.0149 | 1066 |
| 150 | 1.2913 | 17 | 1.7270 | 616 |
| 180 | 1.2837 | 0 | 1.7214 | 448 |

[Scorecard](../../results/P1/scorecard_T072_G0wrr_it6.md) and [shock track](../../results/T072/v3_high_xg4bdpe_C_G0wrr_it6/shock_track.csv) are available. G0wrr it6 reached 800 ns with all 32 ranks reporting Done. Its MPI return code is unverified. The band-b imaging prerequisites for T075 are complete.
