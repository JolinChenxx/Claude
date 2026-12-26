# PARAM-2 reading

Written by `scripts/param2_read.py`; do not edit by hand. Valid only for members qualified in STATUS.md.

## T_r2

- Shock (15 points): **holds**, ln-RMSE 0.03388 (limit 0.1; S4r 0.01803, change +0.01586).
- Energy shares within 5% of S4r: **does not hold**.
- Qualitative partition: **holds** (gas absorption > target absorption: True; escaped > target absorption: True; wall heat > radiation: True).

| Quantity at 800 ns solver time | S4r | T_r2 | Change | Registered limit 5% |
|---|---|---|---|---|
| gas fraction | 0.46173 | 0.48772 | +5.63% | outside |
| target fraction | 0.077439 | 0.086424 | +11.60% | outside |
| escaped fraction | 0.46083 | 0.42585 | -7.59% | outside |
| wall heat (uJ) | 64.938 | 68.202 | +5.03% | outside |
| radiation (uJ) | 35.508 | 38.226 | +7.66% | outside |
| evaporation, gross, SI ledger definition (ng) | 0.39656 | 0.43816 | +10.49% |  |
| phase-explosion mass (ng) | 1.3267 | 1.565 | +17.97% |  |
| copper in gas (ng) | 1.3609 | 1.5693 | +15.32% |  |
| decay time 300-630 ns (ns) | 153.82 | 133.44 | -13.25% |  |
| image height sigma_z at 300 ns (um) | 116.83 | 119.18 | +2.01% |  |
| saturated pixels at 80 ns | 1194 | 1036 | -13.23% |  |
| saturated pixels at 200 ns | 944 | 494 | -47.67% |  |
| camera signal at 80 ns | 3.9257e+05 | 3.6972e+05 | -5.82% |  |
| camera signal at 200 ns | 4.1601e+05 | 3.5841e+05 | -13.85% |  |
| camera signal at 300 ns | 1.7896e+05 | 1.7898e+05 | +0.02% |  |

## Lstar_r2

- Shock (15 points): **holds**, ln-RMSE 0.01839 (limit 0.1; S4r 0.01803, change +0.00037).
- Energy shares within 5% of S4r: **does not hold**.
- Qualitative partition: **holds** (gas absorption > target absorption: True; escaped > target absorption: True; wall heat > radiation: True).

| Quantity at 800 ns solver time | S4r | Lstar_r2 | Change | Registered limit 5% |
|---|---|---|---|---|
| gas fraction | 0.46173 | 0.42613 | -7.71% | outside |
| target fraction | 0.077439 | 0.065415 | -15.53% | outside |
| escaped fraction | 0.46083 | 0.50845 | +10.33% | outside |
| wall heat (uJ) | 64.938 | 64.059 | -1.35% | within |
| radiation (uJ) | 35.508 | 30.336 | -14.56% | outside |
| evaporation, gross, SI ledger definition (ng) | 0.39656 | 0.28409 | -28.36% |  |
| phase-explosion mass (ng) | 1.3267 | 1.0294 | -22.41% |  |
| copper in gas (ng) | 1.3609 | 0.97414 | -28.42% |  |
| decay time 300-630 ns (ns) | 153.82 | 142.34 | -7.47% |  |
| image height sigma_z at 300 ns (um) | 116.83 | 114.9 | -1.65% |  |
| saturated pixels at 80 ns | 1194 | 1056 | -11.56% |  |
| saturated pixels at 200 ns | 944 | 514 | -45.55% |  |
| camera signal at 80 ns | 3.9257e+05 | 3.6272e+05 | -7.60% |  |
| camera signal at 200 ns | 4.1601e+05 | 3.4239e+05 | -17.70% |  |
| camera signal at 300 ns | 1.7896e+05 | 1.79e+05 | +0.02% |  |
