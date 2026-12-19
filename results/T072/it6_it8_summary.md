# T072 G0wr it6–it8 Picard and budget summary

All six final budget rows are at 800 ns. Both it6 runs have `> Done` in all 16 rank logs. Their MPI return codes were unrecorded after the wrapper exited 1 on the root-log receipt check. The registry records rc=0 for both members at it7 and it8.

## Target and PLUTO absorption

Absorption difference is `100 × (PLUTO / target − 1)`. Mass change uses the sum of Knight vapour and PE mass relative to the preceding iteration of the same member. it6 used the T071 seed.

| Member | Iteration | MPI rc | Target abs (J) | PLUTO target abs (J) | Abs diff (%) | Knight (kg) | PE (kg) | Total (kg) | Total mass change (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PE | 6 | unrecorded | 4.29307768e-05 | 4.09846038e-05 | -4.533 | 3.87721985e-12 | 3.20900369e-12 | 7.08622353e-12 | n/a |
| PE | 7 | 0 | 4.20030610e-05 | 4.29053002e-05 | +2.148 | 5.69429150e-13 | 2.63927385e-13 | 8.33356535e-13 | -88.240 |
| PE | 8 | 0 | 4.25560671e-05 | 4.10797843e-05 | -3.469 | 3.61563499e-12 | 3.09589193e-12 | 6.71152692e-12 | +705.361 |
| BDPE | 6 | unrecorded | 4.29307768e-05 | 4.09846059e-05 | -4.533 | 3.87721985e-12 | 3.20900369e-12 | 7.08622353e-12 | n/a |
| BDPE | 7 | 0 | 4.20040012e-05 | 4.30197476e-05 | +2.418 | 5.57957646e-13 | 2.52884031e-13 | 8.10841677e-13 | -88.557 |
| BDPE | 8 | 0 | 4.26459202e-05 | 4.10716062e-05 | -3.692 | 3.66385440e-12 | 3.13873500e-12 | 6.80258940e-12 | +738.954 |

## PLUTO final budget

| Member | Iteration | E_inc (J) | E_gas_abs (J) | E_esc (J) | E_rad (J) | E_wall (J) | M_Cu (kg) | M_pe (kg) | M_pe_suppressed (kg) | E_gas_abs / E_inc (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PE | 6 | 3.93621074e-04 | 1.11867441e-04 | 2.40769030e-04 | 2.60618462e-05 | 3.07137155e-05 | 4.89891338e-13 | 4.16839789e-13 | 2.80402267e-12 | 28.42008 |
| PE | 7 | 3.93618932e-04 | 9.63483812e-05 | 2.54365250e-04 | 2.08062550e-05 | 2.82247591e-05 | 4.37550804e-13 | 1.58390172e-13 | 1.07099704e-13 | 24.47758 |
| PE | 8 | 3.93621017e-04 | 1.10997776e-04 | 2.41543457e-04 | 2.36705071e-05 | 2.96156252e-05 | 5.07850132e-13 | 4.12628177e-13 | 2.69386567e-12 | 28.19915 |
| BDPE | 6 | 3.93620199e-04 | 1.11869922e-04 | 2.40765671e-04 | 2.51886295e-05 | 3.06472315e-05 | 4.70597948e-13 | 4.16832363e-13 | 2.80403064e-12 | 28.42078 |
| BDPE | 7 | 3.93620863e-04 | 9.54061411e-05 | 2.55194974e-04 | 2.18159700e-05 | 2.70484202e-05 | 4.62174810e-13 | 1.55428586e-13 | 9.88196819e-14 | 24.23808 |
| BDPE | 8 | 3.93620631e-04 | 1.11276143e-04 | 2.41272882e-04 | 2.48587349e-05 | 3.01650829e-05 | 4.71115251e-13 | 4.14993521e-13 | 2.73482198e-12 | 28.26990 |

## Snapshot and axis-wall diagnostics

Snapshot entries give the value and actual solver time in parentheses. Shock uses the outermost axial cell above 1.2 times the ambient pressure from the median of the outer 5 × 5 cells. Peak T is the grid maximum. Axis wall pressure uses the innermost radial ring in the same iteration's `surface_transmission.npz`. The percentage is duration-weighted over 20–120 ns and counts intervals with both target-temperature endpoints at 7020 K. Pressure is interpolated to each interval midpoint.

| Member | Iteration | Shock 100 (µm) | Shock 200 (µm) | Shock 300 (µm) | Peak T 60 (K) | Peak T 100 (K) | Peak p_wall, 20–120 ns (MPa) | Cap plateau, 20–120 ns (ns) | Plateau with p_wall ≥ 202.85 MPa (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PE | 6 | 205.79 (99.99875) | 345.02 (199.98490) | 422.32 (299.98400) | 1.3933e+05 (59.99997) | 1.0841e+05 (99.99875) | 412.71490 | 90.6000 | 89.8455 |
| PE | 7 | 201.09 (99.99868) | 335.46 (199.98880) | 410.07 (299.97850) | 1.3588e+05 (59.99965) | 1.2821e+05 (99.99868) | 375.34650 | 91.1500 | 5.5952 |
| PE | 8 | 205.79 (99.99774) | 345.02 (199.99910) | 422.32 (299.97960) | 1.3936e+05 (59.99995) | 1.1904e+05 (99.99774) | 319.05340 | 91.0500 | 84.6238 |
| BDPE | 6 | 205.79 (99.99743) | 345.02 (199.98470) | 422.32 (299.98330) | 1.3932e+05 (59.99970) | 1.0768e+05 (99.99743) | 389.78230 | 90.6000 | 88.7417 |
| BDPE | 7 | 196.56 (99.99747) | 326.24 (199.98500) | 410.07 (300.00000) | 1.3696e+05 (59.99951) | 1.1573e+05 (99.99747) | 234.09870 | 91.1500 | 6.1986 |
| BDPE | 8 | 205.79 (99.99943) | 345.02 (199.99910) | 422.32 (299.97920) | 1.3942e+05 (59.99928) | 1.1287e+05 (99.99943) | 344.01830 | 91.0500 | 85.9418 |

## G0wrr retry2 it6 (BDPE, 32 ranks)

Final budget at 800 ns. All 32 rank logs end with `> Done` at 21:22:59 UTC+8. MPI rc was not recorded. The run has no job exit-code record and the checked launcher requires a receipt in the empty root `pluto.log`. Registry entry remains pending verification of rc.

| Target abs (J) | PLUTO target abs (J) | Abs diff (%) | Knight (kg) | PE (kg) | Total (kg) |
| --- | --- | --- | --- | --- | --- |
| 4.29307768e-05 | 4.08825971e-05 | -4.771 | 3.87721985e-12 | 3.20900369e-12 | 7.08622353e-12 |

| E_inc | E_gas_abs | E_esc | E_rad | E_wall | M_Cu | M_pe | M_pe_suppressed | E_gas_abs / E_inc (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3.93551300e-04 | 1.12275823e-04 | 2.40392880e-04 | 2.56322720e-05 | 3.21922249e-05 | 4.87728343e-13 | 4.11025348e-13 | 2.80532747e-12 | 28.52889 |

| Shock 100 (um) | Shock 200 (um) | Shock 300 (um) | Peak T 60 (K) | Peak T 100 (K) |
| --- | --- | --- | --- | --- |
| 210.652 (99.99819 ns) | 345.019 (199.99770 ns) | 422.324 (299.98690 ns) | 146139 (59.99952 ns) | 117996 (99.99819 ns) |
