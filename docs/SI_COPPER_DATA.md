# Sensitivity to copper properties

**Question.** Do the shock wave and the energy partition of the main run hold when the copper data are replaced and the plume responds?

**Calculations.** Two calculations repeat the main case from 0 to 800 ns solver time with the same code, grid and exchange interval (0.00625 ns). The independent changes were to the copper data. We rebuilt droplet mass and radius from each first target solution and used the repeats for comparison.
- *Tabulated data* using tabulated heat capacity, liquid heat capacity 516.9 J/(kg K), absorptivity at room temperature 0.0274, resistivity based on Matula’s table and liquid fit.
- *Low absorption* using absorptivity at room temperature 0.015, the lower end of the adopted range, and liquid resistivity reduced by an adopted 10%.

The tabulated calculation uses solid heat capacities of 385, 416.7, 441.4, 480.3, 505.8 and 524.5 J kg⁻¹ K⁻¹ at 300, 600, 900, 1200, 1300 and 1357 K. We interpolated the last solid value between 1300 and 1358 K in NIST-JANAF table Cu-001 [@JANAFcu]. Dividing the liquid heat capacity of 32.844 J mol⁻¹ K⁻¹ by the molar mass of 63.546 g mol⁻¹ gives 516.9 J kg⁻¹ K⁻¹. The main calculation used 470 J kg⁻¹ K⁻¹ at 1357 K and 495 J kg⁻¹ K⁻¹ in the liquid, respectively 10.4% and 4.2% below the JANAF values.

Electrical resistivities at 293, 600, 900, 1200, 1357, 1357.01 and 2000 K are 1.678, 3.792, 6.041, 8.626, 10.16, 21.01 and 27.39 in units of 10⁻⁸ Ω m [@Matula]. We interpolated the solid value at 1357 K and placed the liquid value at 1357.01 K to represent the jump that Matula tabulates at 1357.6 K. The 2000 K value comes from extrapolating Matula’s Eq. (17) beyond the last tabulated point at 1700 K. The model interpolates linearly between the listed values and extends the last segment above 2000 K. The main calculation used an approximate resistivity curve ending at 26.7 × 10⁻⁸ Ω m at 2000 K and a room-temperature absorptivity of 0.021.

For both data sets the first run missed the 5% limit (mass 5.1% and 7.5%, radius 8.2% and 9.7%) and was repeated once with the rebuilt values. In each repeat the prescribed mass and radius differ by less than 0.04% from the values inferred from its own target history.

**Table S12. Response to the copper data.** Cumulative quantities end at 800 ns solver time. The last column uses the main properties at half the exchange interval.

| Quantity | Main | Tabulated | Low absorption | Finer exchange |
|---|---|---|---|---|
| Late shock error, 15 markers | 0.018 | 0.034 | 0.018 | 0.017 |
| Absorbed in gas (% of incident) | 46.2 | 48.8 | 42.6 | 45.0 |
| Absorbed in target (%) | 7.7 | 8.6 | 6.5 | 8.0 |
| Not absorbed (%) | 46.1 | 42.6 | 50.8 | 47.0 |
| Heat to wall (µJ) | 64.9 | 68.2 | 64.1 | 62.2 |
| Radiated (µJ) | 35.5 | 38.2 | 30.3 | 34.0 |
| Gross evaporation including droplets (ng) | 0.40 | 0.44 | 0.28 | 0.42 |
| Copper from phase explosion (ng) | 1.33 | 1.57 | 1.03 | 1.44 |

**Result.** The rms logarithmic shock error remains below the limit of 0.10 in both repeats, changing by +0.0159 and +0.0004. Both preserve the three qualitative relations specified beforehand. Gas absorption and escaped light each exceed target absorption, and wall heat exceeds radiation. The relative order of gas absorption and escaped light changes. Neither repeat meets the quantitative energy criterion. All five measures change by more than 5% with the tabulated data (5.03–11.60%). Four change by more than 5% with low absorption (7.71–15.53%), while heat to the wall changes by 1.35%. The largest change among copper masses was 28.4% in the final gas copper inventory of the low-absorption repeat. No mass tolerance was prescribed.

Evaporation from the target surface alone (Knight) is 0.390, 0.433 and 0.279 ng for the main run, the tabulated data and low absorption. In the measures of Table S3, the two data sets differ from the main run by 0.159 and 0.218 (wall pressure), 0.0089 and 0.0153 (transmission), 0.106 and 0.159 (ring impulse), 0.164 and 0.238 (ordinary plus rapid release, excluding droplets) and 0.056 and 0.077 (gas absorption). These differences measure sensitivity to properties.

**Limits of this test.** Two data sets give a spread without establishing an error bound. The effects of gas conduction and of stepwise coupling were not tested again with other copper data. At 200 ns the other copper data give 494 and 514 pixels at level 250 or above, against 944 in the main run. Changing the exchange interval with the main data gives 568, 632, 944 and 942 pixels (0.025 to 0.003125 ns). For this measure the sensitivity to the copper data is comparable to the numerical one, so it cannot reliably separate the data sets. The early excess in signal relative to 300 ns persists with both replacements.
