# P2-SR wall-pressure defect split

Projection, support fill, and score norm follow `scripts/p2sr_merit.py` A7 `score()` exactly. The score-style norm is unweighted; the separate spatially annulus-area and trapezoid-time weighted ratio is also reported. Time ranges are t < 30 ns and t >= 30 ns. `N(t)=sum_r(Fp-xp)^2`; `D(t)=sum_r Fp^2`.

## it15

- Grid: 16001 time nodes x 24 radial nodes; projected pwall support-fill nodes: 264 (set to 0 Pa, same as score).
- Score-style unweighted pwall_rel_l2: all `0.456986706`; early `0.320359871`; late `0.458735358`.
- Annulus-area x trapezoid-time weighted defect ratio: all `0.442879346`; early `0.326120212`; late `0.443634842`.
- Time-integrated fractions: N early/late `0.729939%` / `99.270061%`; D early/late `1.485311%` / `98.514689%`.

| Top ring | r_um | fraction of weighted N |
|---:|---:|---:|
| 4 | 4.782609 | 18.700916% |
| 3 | 3.586957 | 18.130617% |
| 6 | 7.173913 | 17.797656% |
| 2 | 2.391304 | 14.882171% |
| 5 | 5.978261 | 13.208792% |

| Time region | integral N dt | integral D dt | sqrt(N/D) |
|---|---:|---:|---:|
| t<30 ns | 1.922007183e+08 | 1.872745604e+09 | 0.320359871 |
| t>=30 ns | 2.613887483e+10 | 1.242116861e+11 | 0.458735358 |
| all | 2.633107555e+10 | 1.260844317e+11 | 0.456986706 |

## it16

- Grid: 16001 time nodes x 24 radial nodes; projected pwall support-fill nodes: 264 (set to 0 Pa, same as score).
- Score-style unweighted pwall_rel_l2: all `0.460086475`; early `0.407300377`; late `0.461280915`.
- Annulus-area x trapezoid-time weighted defect ratio: all `0.437212712`; early `0.337633565`; late `0.438198346`.
- Time-integrated fractions: N early/late `1.839501%` / `98.160499%`; D early/late `2.347196%` / `97.652804%`.

| Top ring | r_um | fraction of weighted N |
|---:|---:|---:|
| 5 | 5.978261 | 20.228452% |
| 4 | 4.782609 | 16.575292% |
| 2 | 2.391304 | 16.255151% |
| 3 | 3.586957 | 15.123730% |
| 1 | 1.195652 | 12.708860% |

| Time region | integral N dt | integral D dt | sqrt(N/D) |
|---|---:|---:|---:|
| t<30 ns | 4.739971021e+08 | 2.857235663e+09 | 0.407300377 |
| t>=30 ns | 2.529369872e+10 | 1.188724925e+11 | 0.461280915 |
| all | 2.576769582e+10 | 1.217297282e+11 | 0.460086475 |
