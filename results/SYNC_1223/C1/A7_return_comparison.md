# C1 returned pressure and transmission

Both members use the same target input arrays. The v1x9 interpolation maps the two returns to the shared target grid, with transmission 1 and wall pressure 0 outside support. Weights use annular cell area and trapezoidal time.

| Window | Field | RMS C1 minus it15 | RMS relative to it15 return | RMS it15 return minus drive | RMS C1 return minus drive |
|---|---|---:|---:|---:|---:|
| Below 30 ns | trans | 0.00104037 | 0.00104189 | 0.00521039 | 0.00505643 |
| Below 30 ns | pwall | 383494 Pa | 0.0230563 | 5.42432e+06 Pa | 5.40893e+06 Pa |
| 30 ns onward | trans | 0.00434323 | 0.00437053 | 0.0270995 | 0.0270038 |
| 30 ns onward | pwall | 1.13833e+06 Pa | 0.0299586 | 1.68566e+07 Pa | 1.70206e+07 Pa |

Divide the pressure RMS values by 3.3791e+08 Pa for the registered pressure scale. An A7 perturbation gain is undefined because the drive difference is zero.
