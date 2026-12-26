# T071 it4: completed G0wr chains

B and C reached 800 ns (rc 0). Neither met both convergence criteria; it5 is running for both. C G0wrr remains deferred and has no it4 results.

| G0wr | Wall time (s) | Target-model absorption (J) | PLUTO target absorption (J) | Difference / target | Vaporised mass (kg) | Change vs it3 |
|---|---:|---:|---:|---:|---:|---:|
| B | 21952.4 | 3.8556351945e-05 | 4.3852675510e-05 | 13.74% | 7.2434156973e-13 | +171.54% |
| C | 22238.1 | 3.8550545221e-05 | 4.3842013192e-05 | 13.73% | 7.2532841012e-13 | +171.91% |

| G0wr at 800 ns | E_gas_abs (J) | E_inc (J) | E_esc (J) |
|---|---:|---:|---:|
| B | 8.5096400356e-05 | 3.9361873119e-04 | 2.6466965532e-04 |
| C | 8.5173644840e-05 | 3.9361872409e-04 | 2.6460306606e-04 |

Nearest saved frames, no interpolation. Shock: outermost first-column cell above 1.2 times the outer 5x5 median pressure. Peak T: maximum of the saved 2-D T field. Positions in micrometres; a dash means not requested.

| Requested ns | Frame | B saved ns | B axial shock | B peak T (K); (r,z) | C saved ns | C axial shock | C peak T (K); (r,z) |
|---:|---:|---:|---:|---|---:|---:|---|
| 60 | 24 | 59.99925 | - | 133874.55; (0.25,90.5) | 59.99915 | - | 134142.59; (0.25,90.5) |
| 100 | 40 | 99.99692 | 196.56395 | 115605.30; (0.75,139.78407) | 99.99738 | 192.19203 | 115065.84; (0.25,137.39485) |
| 200 | 80 | 199.97910 | 326.24147 | - | 199.99030 | 326.24147 | - |
| 300 | 120 | 299.99990 | 410.06922 | - | 299.97400 | 398.24192 | - |

Sources: `D:/sim_runs/T071_P1/high_xg4bd_{B,C}_G0wr_it4_result.json` and `D:/sim_runs/T071/high_xg4bd_{B,C}_G0wr/it4/` budgets and snapshots. Both preceding it3 masses were 2.6675270060e-13 kg.
