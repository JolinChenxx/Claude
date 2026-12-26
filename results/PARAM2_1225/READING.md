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
