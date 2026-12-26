# T071 it3: B and C G0wr finished

Both solvers exited 0 at 800 ns. Neither met both convergence criteria; both are running it4. C G0wrr remains deferred after its abort (37.49886 ns last saved); no 800 ns results or imaging for that member.

| G0wr | Wall time (s) | Target-model absorption (J) | PLUTO target absorption (J) | Absolute difference / target | Vaporised mass (kg) | Change vs it2 |
|---|---:|---:|---:|---:|---:|---:|
| B | 21861.5 | 3.1310838647e-05 | 4.3712003407e-05 | 39.61% | 2.6675270060e-13 | -69.47% |
| C | 21642.7 | 3.1310838647e-05 | 4.3702696927e-05 | 39.58% | 2.6675270060e-13 | -69.47% |

| G0wr at 800 ns | E_gas_abs (J) | E_inc (J) | E_esc (J) |
|---|---:|---:|---:|
| B | 7.6508208970e-05 | 3.9361862611e-04 | 2.7339841374e-04 |
| C | 7.6573235205e-05 | 3.9361887515e-04 | 2.7334294302e-04 |

Nearest saved frame; no interpolation. Axial shock: outermost first-column cell with pressure above 1.2 times the median in the outer 5x5 corner (scripts/shock_track.py). Peak T: maximum of the saved 2-D T field, not the lip vmax cell. Coordinates and shock positions are in micrometres.

| Requested ns | Frame | B saved ns | B shock | B peak T (K); (r,z) | C saved ns | C shock | C peak T (K); (r,z) |
|---:|---:|---:|---:|---|---:|---:|---|
| 60 | 24 | 59.99915 | - | 131604.31; (0.25,90.5) | 59.99904 | - | 131593.82; (0.25,90.5) |
| 100 | 40 | 99.99833 | 192.19203 | 100922.96; (0.25,150.23727) | 99.99947 | 192.19203 | 106870.30; (3.25,147.48303) |
| 200 | 80 | 199.99820 | 317.34136 | - | 199.98680 | 317.34136 | - |
| 300 | 120 | 299.98660 | 398.24192 | - | 299.97450 | 398.24192 | - |

Evidence: D:/sim_runs/T071_P1/high_xg4bd_{B,C}_G0wr_it3_result.json and corresponding D:/sim_runs/T071/high_xg4bd_{B,C}_G0wr/it3/ budgets, grid and dbl frames. The common it2 seed mass was 8.7377489880e-13 kg.
