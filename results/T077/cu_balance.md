# T077 Cu / mass / energy balance check

Read-only audit requested by `handoff/to_codex/T077-cu-balance.md`. Solver runs were not stopped or modified; T077 it12 and it12b remained running. Values use the nearest budget row to each requested time.

## Definition

`gross Cu source = M_src + M_pe`; `net Cu source = gross source - M_recondensed - M_drop_condensed`; `missing Cu = net Cu source - M_Cu`. Percent missing is relative to gross source. For T060, absent PE/condensed columns are treated as zero. Total-mass and energy checks are diagnostic residuals: `delta M_total = M_total(t)-M_total(0)` and `delta E_fluid = [E_internal+E_kinetic](t)-[...](0)`; energy RHS is `E_gas_abs + E_src - E_rad - E_wall - E_esc`.

## Cu balance

| run | target / actual ns | M_Cu kg | gross source kg | net source kg | missing kg | missing % of gross |
|---|---:|---:|---:|---:|---:|---:|
| T077 it11 | 30 / 29.99958 | 3.63528629e-14 | 7.13683250e-14 | 6.90779228e-14 | 3.27250599e-14 | 45.8538% |
| T077 it11 | 100 / 99.99692 | 2.26168150e-12 | 5.46012804e-12 | 4.53044024e-12 | 2.26875874e-12 | 41.5514% |
| T077 it11 | 300 / 299.98810 | 2.70594719e-12 | 6.50351098e-12 | 5.09972768e-12 | 2.39378048e-12 | 36.8075% |
| T077 it11 | 800 / 800.00000 | 2.43042288e-12 | 6.22800675e-12 | 4.51847496e-12 | 2.08805207e-12 | 33.5268% |
| T075 it10 | 30 / 29.99994 | 1.00843129e-14 | 1.68493181e-14 | 1.55084978e-14 | 5.42418483e-15 | 32.1923% |
| T075 it10 | 100 / 99.99947 | 3.77385500e-13 | 7.70525305e-13 | 7.06315582e-13 | 3.28930082e-13 | 42.6891% |
| T075 it10 | 300 / 299.98580 | 5.68569663e-13 | 9.93967187e-13 | 8.66991374e-13 | 2.98421712e-13 | 30.0233% |
| T075 it10 | 800 / 800.00000 | 4.75322562e-13 | 9.00722443e-13 | 6.79034349e-13 | 2.03711787e-13 | 22.6165% |
| T060 | 30 / 29.99948 | 1.71409589e-14 | 1.71412396e-14 | 1.42937760e-14 | -2.84718295e-15 | -16.6101% |
| T060 | 100 / 99.99925 | 5.02671268e-13 | 5.02759769e-13 | 3.45180045e-13 | -1.57491222e-13 | -31.3253% |
| T060 | 300 / 299.99590 | 6.34054099e-13 | 6.34406884e-13 | 3.57385790e-13 | -2.76668310e-13 | -43.6105% |
| T060 | 800 / 800.00000 | 5.51498999e-13 | 5.51860496e-13 | 1.76483325e-13 | -3.75015673e-13 | -67.9548% |

## Total-mass and energy diagnostics

| run | target ns | delta M_total kg | net-source minus delta-M kg | delta E_fluid J | energy RHS J | residual J |
|---|---:|---:|---:|---:|---:|---:|
| T077 it11 | 30 | 3.64494000e-14 | 3.26285228e-14 | 4.23588381e-06 | -4.81701583e-05 | 5.24060421e-05 |
| T077 it11 | 100 | 2.26223000e-12 | 2.26821024e-12 | 2.39155250e-04 | 1.48791044e-04 | 9.03642061e-05 |
| T077 it11 | 300 | 2.70647060e-12 | 2.39325708e-12 | 1.91865043e-04 | 9.63770302e-05 | 9.54880127e-05 |
| T077 it11 | 800 | 2.43033500e-12 | 2.08813996e-12 | 1.72864737e-04 | 7.73770223e-05 | 9.54877144e-05 |
| T075 it10 | 30 | 1.01741000e-14 | 5.33439778e-15 | 1.58751394e-06 | -5.30477542e-05 | 5.46352682e-05 |
| T075 it10 | 100 | 3.77897900e-13 | 3.28417682e-13 | 7.41252427e-05 | -1.57629278e-04 | 2.31754520e-04 |
| T075 it10 | 300 | 5.69013400e-13 | 2.97977974e-13 | 6.13754407e-05 | -1.80000406e-04 | 2.41375847e-04 |
| T075 it10 | 800 | 4.75760800e-13 | 2.03273549e-13 | 5.52954340e-05 | -1.86080359e-04 | 2.41375792e-04 |
| T060 | 30 | 1.72631000e-14 | -2.96932401e-15 | 2.56058559e-06 | -5.13484565e-05 | 5.39090421e-05 |
| T060 | 100 | 5.03768800e-13 | -1.58588755e-13 | 1.31202433e-04 | -4.87824416e-05 | 1.79984874e-04 |
| T060 | 300 | 6.35546800e-13 | -2.78161010e-13 | 1.16249081e-04 | -7.41063600e-05 | 1.90355441e-04 |
| T060 | 800 | 5.53161600e-13 | -3.76678275e-13 | 9.86761308e-05 | -9.16792480e-05 | 1.90355379e-04 |

## Imaging-channel confirmation

- Existing T077 it11 quick-look is under `results/T077/pe2_thin_G0wr/it11/image_v2r_t28`; it is **not** the same imaging configuration as the fixed T075 it10 `v3_rim_kz` run.
- A replacement T077 it11 run was started as `T077_it11_v3r_forwardfix`, using `configs/imaging/v3_rim_kz.yaml`, tables `D:/sim_runs/tables/v1d_kz`, `--filters b`, `--t-offset-ns 28`, 16 workers, output `D:/sim_runs/T077/pe2_thin_G0wr/it11/image_v3r_t28_forwardfix`. It is running alongside the two 16-rank T077 it12 solvers and was not used in the tables above.
- The T075 fixed imaging was generated from the forward-fix-capable ws code/config path; the T077 v2 quick-look therefore must not be used for same-channel comparison until the replacement completes.

## Correction: cumulative Cu source definition

The earlier table above is retained for audit history but its interpretation is withdrawn. In the v1x7 budget writer, `M_src` already includes admitted PE mass and is already net of recondensation; adding `M_pe` and subtracting recondensation again was incorrect. The requested corrected comparison is `missing = M_src - M_Cu`. `M_drop_airborne` is shown separately because Cu held in airborne droplets is outside the gas-domain `M_Cu` value.

| run | target / actual ns | M_Cu kg | M_src kg | M_src ? M_Cu kg | difference / M_src | M_drop_airborne kg |
|---|---:|---:|---:|---:|---:|---:|
| T060 | 30 / 29.99948 | 1.71409589e-14 | 1.71412396e-14 | 2.80633000e-19 | 0.00164% | 0 |
| T060 | 100 / 99.99925 | 5.02671268e-13 | 5.02759769e-13 | 8.85016400e-17 | 0.01760% | 4.45296590e-13 |
| T060 | 300 / 299.99590 | 6.34054099e-13 | 6.34406884e-13 | 3.52785160e-16 | 0.05561% | 6.27937604e-12 |
| T060 | 800 / 800.00000 | 5.51498999e-13 | 5.51860496e-13 | 3.61496810e-16 | 0.06551% | 6.26384326e-12 |
| T075 it10 | 30 / 29.99994 | 1.00843129e-14 | 1.00865693e-14 | 2.25631700e-18 | 0.02237% | 0 |
| T075 it10 | 100 / 99.99947 | 3.77385500e-13 | 3.77459040e-13 | 7.35405200e-17 | 0.01948% | 2.58481812e-13 |
| T075 it10 | 300 / 299.98580 | 5.68569663e-13 | 5.68757748e-13 | 1.88085670e-16 | 0.03307% | 3.64394441e-12 |
| T075 it10 | 800 / 800.00000 | 4.75322562e-13 | 4.75513004e-13 | 1.90441560e-16 | 0.04005% | 3.64278365e-12 |
| T077 it11 | 30 / 29.99958 | 3.63528629e-14 | 3.63552914e-14 | 2.42850700e-18 | 0.00668% | 0 |
| T077 it11 | 100 / 99.99692 | 2.26168150e-12 | 2.26859502e-12 | 6.91352210e-15 | 0.30475% | 1.93922761e-13 |
| T077 it11 | 300 / 299.98810 | 2.70594719e-12 | 2.71384065e-12 | 7.89345260e-15 | 0.29086% | 2.72449547e-12 |
| T077 it11 | 800 / 800.00000 | 2.43042288e-12 | 2.43833642e-12 | 7.91353800e-15 | 0.32455% | 2.72055174e-12 |

These corrected differences are much smaller than the withdrawn 40?49% estimates. They do not by themselves account for `M_drop_airborne`; the separate column is not to be added to the requested `M_src - M_Cu` metric without a budget-definition review. This correction does not constitute a claim that all conservation concerns are resolved.
