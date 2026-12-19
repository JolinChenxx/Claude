# T084 - empirical gain of the Picard map

Projection and feedback loading follow `scripts/p2sr_merit.py` A7 `score()` exactly: all F fields are projected onto the common target grid, with score support fill (trans=1, pwall=0). Weights are trapezoid-time x annulus-area. Early is `t < 30 ns`; late is `t >= 30 ns`. For each row, `g=||F1-F0||_W / ||x1-x0||_W`, and `c` is the W-weighted cosine between those differences.

| Pair | Field | Window | Gain g | Correlation c |
|---|---|---|---:|---:|
| it15 -> alpha_0.5_r2 | trans | all | 3.34982358 | -0.542657418 |
| it15 -> alpha_0.5_r2 | trans | early_lt30ns | 7.13690548 | -0.662616822 |
| it15 -> alpha_0.5_r2 | trans | late_ge30ns | 3.34128237 | -0.542790774 |
| it15 -> alpha_0.5_r2 | pwall | all | 3.77361738 | -0.630624135 |
| it15 -> alpha_0.5_r2 | pwall | early_lt30ns | 5.26990916 | -0.514491733 |
| it15 -> alpha_0.5_r2 | pwall | late_ge30ns | 3.76638322 | -0.631480504 |
| it15 -> alpha_0.25_it16 | trans | all | 4.73932467 | -0.640747027 |
| it15 -> alpha_0.25_it16 | trans | early_lt30ns | 6.22800638 | -0.724659589 |
| it15 -> alpha_0.25_it16 | trans | late_ge30ns | 4.73684529 | -0.64063386 |
| it15 -> alpha_0.25_it16 | pwall | all | 5.13879582 | -0.714229735 |
| it15 -> alpha_0.25_it16 | pwall | early_lt30ns | 6.21857587 | -0.688316236 |
| it15 -> alpha_0.25_it16 | pwall | late_ge30ns | 5.13398377 | -0.714420187 |
| it15 -> alpha_0.125_r2 | trans | all | 8.19103173 | -0.659793762 |
| it15 -> alpha_0.125_r2 | trans | early_lt30ns | 6.17616554 | -0.674479987 |
| it15 -> alpha_0.125_r2 | trans | late_ge30ns | 8.19357419 | -0.65980658 |
| it15 -> alpha_0.125_r2 | pwall | all | 8.5607202 | -0.710613141 |
| it15 -> alpha_0.125_r2 | pwall | early_lt30ns | 7.31866301 | -0.835264625 |
| it15 -> alpha_0.125_r2 | pwall | late_ge30ns | 8.56536239 | -0.710214051 |
| it16 -> it17 (alpha 0.25) | trans | all | 5.45573355 | -0.498041472 |
| it16 -> it17 (alpha 0.25) | trans | early_lt30ns | 6.2684738 | -0.836995919 |
| it16 -> it17 (alpha 0.25) | trans | late_ge30ns | 5.45376614 | -0.497176408 |
| it16 -> it17 (alpha 0.25) | pwall | all | 6.40034681 | -0.597062271 |
| it16 -> it17 (alpha 0.25) | pwall | early_lt30ns | 6.26079448 | -0.768517408 |
| it16 -> it17 (alpha 0.25) | pwall | late_ge30ns | 6.40126311 | -0.595949931 |

## Late-time pwall gain on seed top-five defect rings

Rings selected by the radii listed for it15 in `results/T081/pwall_defect_split.md`: 4.782609, 3.586957, 7.173913, 2.391304, 5.978261 um.

| Pair | Late pwall gain g (top 5) | Correlation c |
|---|---:|---:|
| it15 -> alpha_0.5_r2 | 3.7974578 | -0.644800443 |
| it15 -> alpha_0.25_it16 | 5.13274336 | -0.733863318 |
| it15 -> alpha_0.125_r2 | 8.60383041 | -0.732010183 |
| it16 -> it17 (alpha 0.25) | 6.62401704 | -0.596495163 |

## Input provenance

- `seed_it15`: `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`; terminal budget `800 ns`; used `source/target_source.npz` and rank-merged `surftrans_*.txt`.
- `alpha_0.5_r2`: `D:\sim_runs\T081_a050_r2\pe2_thin_G0wr_v1x9_r3\it16`; terminal budget `800 ns`; used `source/target_source.npz` and rank-merged `surftrans_*.txt`.
- `alpha_0.25_it16`: `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16`; terminal budget `800 ns`; used `source/target_source.npz` and rank-merged `surftrans_*.txt`.
- `alpha_0.125_r2`: `D:\sim_runs\T081_a0125_r2\pe2_thin_G0wr_v1x9_r3\it16`; terminal budget `800 ns`; used `source/target_source.npz` and rank-merged `surftrans_*.txt`.
- `round1_it17`: `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it17`; terminal budget `800 ns`; used `source/target_source.npz` and rank-merged `surftrans_*.txt`.
