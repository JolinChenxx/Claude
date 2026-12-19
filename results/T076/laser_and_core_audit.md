# Laser-closure and core-energy audit

All integrals below are independently reconstructed through 300 ns and compared with the saved cumulative budget at the nearest solver time. Core metrics use `core_energy.py --every 2`; tables show nearest saved sample to each 50 ns mark. SI powers/energies are shown as W and µJ respectively. No solver or physical inputs were changed.

## Run and table mapping

| Alias | Role | Actual run path | NEC | Table path |
|---|---|---|---|---|
| A | T060 baseline | `D:/sim_runs/T060/high_xg4_G0wr/it2` | thin | `D:\sim_runs\T060\high_xg4_G0wr\it2\lip_tables` |
| B | PE reference | `D:/sim_runs/T072/high_xg4pe_C_G0wr/it8` | thin | `D:\sim_runs\T072\high_xg4pe_C_G0wr\it8\lip_tables` |
| C | relaxed comparison | `D:/sim_runs/T075/high_xg4pe_pr_C_G0wr/it10` | thin | `D:\sim_runs\T075\high_xg4pe_pr_C_G0wr\it10\lip_tables` |
| D | PE radius 100 | `D:/sim_runs/T076/PE_it8_R100/it8` | trap | `D:\sim_runs\tables\v1e_kz_R100` |
| E | PE radius 50 | `D:/sim_runs/T076/PE_it8_R50/it8` | trap | `D:\sim_runs\tables\v1e_kz_R50` |
| F | C radius 100 | `D:/sim_runs/T076/C_it5_R100/it5` | trap | `D:\sim_runs\tables\v1e_kz_R100` |

## Closure and opacity through 300 ns

| Alias | E_inc budget (µJ) | E_gas independent (µJ) | ∫P_qlas dt (µJ) | E_gas budget (µJ) | (qlas−budget)/budget (%) | (independent−budget)/budget (%) | max r_opaque (µm) | max f_beam_opaque(τ≥1) | max M_Cu,spot (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 393.6 | 124.7 | 170.2 | 171.8 | -0.9018 | -27.39 | 9.25 | 0.2337 | 8.145e-14 |
| B | 393.6 | 69.98 | 111 | 111 | 0.003604 | -36.95 | 0 | 0 | 6.408e-14 |
| C | 393.6 | 70.48 | 111.7 | 111.3 | 0.4305 | -36.65 | 0 | 0 | 6.308e-14 |
| D | 393.6 | 69.87 | 110.9 | 110.8 | 0.03429 | -36.96 | 0 | 0 | 6.37e-14 |
| E | 393.6 | 69.89 | 110.8 | 110.9 | -0.04149 | -36.96 | 0 | 0 | 6.372e-14 |
| F | 393.6 | 54.81 | 88.99 | 88.23 | 0.8573 | -37.88 | 3.75 | 0.1343 | 6.53e-14 |

## Core Cu-mass-weighted temperature (K)

| Alias | 50 | 100 | 150 | 200 | 250 | 300 | 350 | 400 | 450 | 500 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 52753 | 45065 | 27120 | 22698 | 20273 | 17930 | 16267 | 14755 | 13780 | 12956 |
| B | 49230 | 35844 | 17730 | 12897 | 10982 | 9837 | 9425 | 9094 | 8946 | 9165 |
| C | 49631 | 35671 | 17631 | 13432 | 11847 | 10252 | 9067 | 8565 | 7919 | 7045 |
| D | 49800 | 37449 | 19807 | 15628 | 13883 | 12630 | 12118 | 12036 | 11905 | 12432 |
| E | 49723 | 37214 | 19243 | 15448 | 13188 | 12197 | 11591 | 11652 | 11630 | 12031 |
| F | 48495 | 35213 | 16728 | 13655 | 12336 | 11415 | 11206 | 10986 | 10831 | 10790 |

## Core internal energy (µJ)

| Alias | 50 | 100 | 150 | 200 | 250 | 300 | 350 | 400 | 450 | 500 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 16.8 | 63.2 | 50.1 | 41.6 | 33.5 | 28.3 | 21.9 | 16.7 | 13 | 9.69 |
| B | 9.94 | 33.7 | 21.7 | 14.7 | 10.5 | 7.3 | 6.41 | 5.65 | 4.19 | 2.55 |
| C | 9.84 | 34 | 22.1 | 16.5 | 12.1 | 8.66 | 7.18 | 4.51 | 2.83 | 1.47 |
| D | 10 | 35.6 | 25.4 | 20.4 | 16.4 | 14.3 | 11.8 | 9.55 | 7.63 | 6.32 |
| E | 10 | 35.2 | 25.6 | 18.7 | 14.1 | 11.9 | 9.07 | 6.99 | 5.39 | 4.03 |
| F | 7.38 | 27.8 | 20.8 | 16.3 | 13.3 | 11.3 | 9.16 | 7.4 | 6 | 4.55 |

## Core radiative power (W)

| Alias | 50 | 100 | 150 | 200 | 250 | 300 | 350 | 400 | 450 | 500 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 61.2 | 104 | 63.4 | 61.3 | 52.9 | 48.1 | 36.7 | 25.8 | 18.3 | 12.5 |
| B | 64.4 | 187 | 89.9 | 44.3 | 26 | 10.6 | 6.08 | 3.9 | 2.34 | 1.27 |
| C | 64.7 | 188 | 96.1 | 56.7 | 34.3 | 15.3 | 8.24 | 4.35 | 2.05 | 0.713 |
| D | 41 | 110 | 63.5 | 39.4 | 20.7 | 12.3 | 8.02 | 5.44 | 3.67 | 2.82 |
| E | 45.1 | 124 | 65.5 | 42.4 | 19.9 | 11 | 6.03 | 4.18 | 3.03 | 2.17 |
| F | 30.5 | 83.7 | 44.7 | 27.9 | 12.4 | 7.3 | 4.94 | 3.5 | 2.55 | 1.82 |

## Interpretation limited to measured diagnostics

- At 300 ns the budgeted absorbed fractions are 43.6% for A (171.8/393.6 µJ), 28.2% for B (111.0/393.6 µJ), 28.3% for C (111.3/393.6 µJ), and 28.2% for D/E (110.8/393.6 µJ). The shift is also present in the independent optical reconstruction (124.7 µJ for A versus about 70.0 µJ for B–E), but that reconstruction underpredicts the budget by 27.4% for A and 37.0% for B–E; it is directionally informative, not a closed energy account.
- The integrated solver `qlas` agrees with the gas-absorption budget within 0.9% at 300 ns for all six runs (largest absolute difference is under 0.9%). This is the stronger numerical closure check. A differs from B–E in both table/input path and state history; the audit alone does not isolate a single causal contribution. The opacity diagnostics provide a measurable contrast: max beam-weighted τ≥1 fraction is 0.234 and max opaque radius 9.25 µm for A; B–E are zero through 300 ns. A also has a larger maximum spot Cu mass (8.15e−14 kg versus 6.31–6.41e−14 kg for B–E).
- For the PE radius runs, the 150–200 ns camera signal forms a shoulder (R50 L rises 327,654→359,264; R100 is nearly level 316,926→319,420). Yet the core diagnostic does not show reheating over that interval: R50 T_mw falls 19,243→15,448 K and P_rad 65.5→42.4 W; R100 falls 19,807→15,628 K and 63.5→39.4 W. Simultaneously the imaged widths redistribute (sigma_z grows while sigma_x contracts) and saturation counts fall. These observations rule out a rise in the reported core-average temperature/radiative power as the direct explanation; they do not by themselves identify which spatial/opacity component produces the camera shoulder.

Raw generated CSVs are `A-F_laser.csv` and `A-F_core.csv` in this directory. Alias mapping above is retained so the comparisons are reproducible.
