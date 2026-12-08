# T072 it8 Phase 0 frames

[Early](../../results/figures/frames_T072it8_early.png) and [late](../../results/figures/frames_T072it8_late.png) compare experiment, T060 v3r, T071 C it5 v2r, and T072 PE/BDPE it8 v3r band b. Each model uses its own 300 ns gain.

Both imaging jobs exited 0. All 29 SA and thin frames per member are finite. PE has 312 pixels above SA/thin = 1 (max 1.0018433), and BDPE has 216 (max 1.0016346). Neither exceeds 1.01 and neither has positive SA where thin is zero.

| Plume time (ns) | Experiment L/L300 | Experiment n_sat | PE L/L300 | PE n_sat | BDPE L/L300 | BDPE n_sat |
|---|---|---|---|---|---|---|
| 20 | 0.8296 | 0 | 1.0310 | 0 | 1.2007 | 560 |
| 50 | 1.2330 | 68 | 1.6879 | 866 | 1.7683 | 964 |
| 80 | 1.2601 | 29 | 1.9886 | 1040 | 2.0996 | 1150 |
| 150 | 1.2913 | 17 | 1.6709 | 468 | 1.8820 | 720 |
| 180 | 1.2837 | 0 | 1.4079 | 0 | 1.8145 | 598 |

[Scorecard and per-frame brightness table](../../results/P1/scorecard_T072it8.md) and [budget summary](../../results/T072/it6_it8_summary.md) are available. G0wrr it6 and T071 B/C it5 band-b comparisons are running with 20 workers each.
