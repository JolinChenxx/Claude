# T094 batch 3 (range.h, production): end state at 800 ns (solver clock), from progress.md 2026-12-15 03:22
Columns are from crown.log. M_above = liquid above the original face, M_det = detached liquid, H = highest liquid (f > 0.5), H_conn = top of the pool-connected liquid, R_conn = its radial extent above the face.

| run | dx (µm) | variation | M_above (ng) | M_det (ng) | H (µm) | H_conn (µm) | crater (µm) | R_conn (µm) | pieces |
|---|---|---|---|---|---|---|---|---|---|
| X_L10 | 0.5 | — | 9.85 | 0.79 | 0.25 | 0.25 | 9.75 | 11.3 | 2 |
| **X_L11** | 0.25 | primary | **9.64** | **1.23** | 1.1 | 1.1 | **10.6** | 36.9 | 5 |
| X_L11_HA1 | 0.25 | cut 1 µm | 10.01 | 1.27 | 0.9 | 0.9 | 10.6 | 35.6 | 7 |
| X_L11_HA4 | 0.25 | cut 4 µm | 9.63 | 1.23 | 1.1 | 1.1 | 10.6 | 37.1 | 5 |
| X_L11_rg05 | 0.25 | ρ_gas 0.5 | 9.87 | 1.82 | 1.1 | 1.1 | 10.6 | 38.1 | 12 |
| X_L11_rg2 | 0.25 | ρ_gas 2 | 9.74 | 1.59 | 1.1 | 1.1 | 10.6 | 38.1 | 7 |
| **F_L11** | 0.25 | F pressure | **10.42** | **8.14** | 280.6 | 0.9 | **11.1** | 27.1 | 32 |
| X_L12 | 0.125 | convergence | running | | | | | | |

**Reading (label C, one-way, not fitted):**
- The mass of liquid pushed above the face is robust: 9.6–10.4 ng across the cut, gas-density and pressure scenarios, against the old assumed DROP_M of 5.43 ng.
- The crater is robust: 10.6–11.1 µm.
- The detached mass depends strongly on the pressure history: about 1.2–1.8 ng for X, 8.1 ng for F.
- At 800 ns X has no high liquid: the drops have left the window or landed. Its H(t) history is in crown.log.
- The two independent workstation builds (virtual.h batch 2 and range.h batch 3) and the Linux cloud build agree. Batch 3 X_L11 equals the cloud run to all printed digits at 800 ns.
