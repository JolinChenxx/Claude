# SI: sensitivity to the copper data

Draft text. Run names are internal and are removed before submission. Rules: PREREG_v0, PARAM-2 and amendment 1. Data: results/PARAM2_1225/READING.md, metrics_vs_S4r.json.

**Question.** Do the shock wave and the energy partition of the main run hold when the copper data are replaced and the plume responds?

**Runs.** Two runs repeat the main run (S4r) from 0 to 800 ns solver time with the same code, grid and coupling interval (0.00625 ns). Only the copper data differ.
- *Tabulated data* (T_r2): tabulated heat capacity, liquid heat capacity 516.9 J/(kg K), absorptivity at room temperature 0.0274, tabulated resistivity.
- *Low absorption* (Lstar_r2): absorptivity at room temperature 0.015, the lower end of the adopted range, and liquid resistivity lowered by its uncertainty of 10%.

The assumed droplet mass and radius are rebuilt from each run's own target. For both data sets the first run missed the 5% limit (mass 5.1% and 7.5%, radius 8.2% and 9.7%) and was repeated once with the rebuilt values; the repeats agree to better than 0.04%. Only the repeats are used.

| Cumulative quantities at 800 ns solver time | Main run | Tabulated data | Low absorption | Main run, half the coupling interval |
|---|---|---|---|---|
| Shock radius against experiment, rms of ln ratio, 15 points from 175 to 756 ns experimental time | 0.018 | 0.034 | 0.018 | 0.017 |
| Absorbed in gas (% of incident) | 46.2 | 48.8 | 42.6 | 45.0 |
| Absorbed in target (%) | 7.7 | 8.6 | 6.5 | 8.0 |
| Not absorbed (%) | 46.1 | 42.6 | 50.8 | 47.0 |
| Heat to wall (µJ) | 64.9 | 68.2 | 64.1 | 62.2 |
| Radiated (µJ) | 35.5 | 38.2 | 30.3 | 34.0 |
| Gross evaporation including droplets (ng) | 0.40 | 0.44 | 0.28 | 0.42 |
| Copper from phase explosion (ng) | 1.33 | 1.57 | 1.03 | 1.44 |

**Result.** Both data sets meet the shock criterion (at most 0.10; the value changes by +0.0159 and +0.0004). Both keep the three qualitative relations set beforehand: the gas and the unabsorbed part each take more than the target, and more heat goes to the wall than is radiated. The relation between gas absorption and the unabsorbed part was not among them, and it does change. Neither data set meets the quantitative energy criterion of 5%: all five quantities differ by more with the tabulated data (5.03 to 11.60%), and four of five with low absorption (7.71 to 15.53%; heat to the wall changes by 1.35%). The copper masses, for which no limit was set, change by up to 28.4%.

Evaporation from the target surface alone (Knight) is 0.390, 0.433 and 0.279 ng for the main run, the tabulated data and low absorption. In the measures of Table S-interval, the two data sets differ from the main run by 0.159 and 0.218 (wall pressure), 0.0089 and 0.0153 (transmission), 0.106 and 0.159 (ring impulse), 0.164 and 0.238 (copper vapour) and 0.056 and 0.077 (gas absorption). These numbers measure the sensitivity to the parameters, not convergence.

**Limits of this test.** Two data sets give a spread, not an error bound. The effects of gas conduction and of stepwise coupling were not tested again with other copper data. At 200 ns the other copper data give 494 and 514 pixels at level 250 or above, against 944 in the main run. Changing the coupling interval with the main data gives 568, 632, 944 and 942 pixels (0.025 to 0.003125 ns). For this measure the sensitivity to the copper data is comparable to the numerical one, so it cannot reliably separate the data sets. The plume is brighter than in the experiment before 200 ns in all runs.
