# C1W paper export checkpoint

Checked 2026-12-24 05:35 UTC+8. Both W members ended at 800 ns with scheduler exit code 0. Their output remains under `D:\sim_runs\SYNC_1223\C1W_lo` and `D:\sim_runs\SYNC_1223\C1W_hi`.

| Item | C1W_lo | C1W_hi |
|---|---|---|
| `budget.csv` | copied, 1,003,508 bytes | copied, 1,004,977 bytes |
| `shock_track.csv` | copied, 12,974 bytes | copied, 12,974 bytes |
| scheduler exit | 0 | 0 |
| alpha | 0.698 | 0.823 |
| exterior molecular heat | 14.7564229061 µJ | 15.7498 µJ |
| exterior other heat | 8.0447666386 µJ | 6.47414 µJ |
| exterior split vs wall ledger relative residual | -6.08e-12 | -5.99e-12 |

The complete per-class splits are in each member's `exterior_heat_split.json`. Imaging uses the registered `configs/imaging/v3_kz_C0.yaml`, `D:\sim_runs\tables\v1d_kz`, offset 28 ns and band b. The full image jobs completed all 154 solver snapshots and wrote `frames_b_sa.npz` and `metrics_b_sa_high.csv` for both W members. The frame arrays contain the 29 registered high-series experiment times on an 81×84 pixel grid at 10.72 µm/px.

Files above 5 MB remain on D:. All committed files in this export checkpoint are below 5 MB.

## S1/S2 score checkpoint

The raw scorer JSON and 1223-N close adjudications are in `S1/` and `S2/`. S1 is raw FAIL because `drop_m=0.0816980478` exceeds 0.05 and `drop_a0=0.2442051804` exceeds 0.05. Its close check passes under 1223-N with 16 ranks done, PLUTO rc 0, 16,000 advances, 16,001 served rows and exactly one acknowledged FINAL at 800.0000000000002 ns. S2's raw score fails only the recorded Windows close-text item. Its 1223-N close check passes. Both members ended at 800 ns. The raw scorer outcomes are preserved without alteration.

S1 and S2 full image jobs both completed all 154 solver snapshots. Each has `frames_b_sa.npz`, `metrics_b_sa_high.csv`, and `shock_track.csv` copied beside the budget and score records. The input experimental metadata has no exact 600 ns or 700 ns frames. The complete 29-frame series includes 610 ns and 730 ns. The requested eight-time fallback was not used because the full jobs completed.

| Run | Frame bytes | SHA-256 | Metrics bytes | Shock bytes |
|---|---:|---|---:|---:|
| C1W_lo | 505,513 | `34191cd34bb0d632c14de03a01e10772ca0fd7e362bbfbba921e85a9a06cab9d` | 3,732 | 12,974 |
| C1W_hi | 513,461 | `b6bea98ef4994b1079c4f9d127f905570f138c3e816883f14a8096597a21da4c` | 3,605 | 12,978 |
| S1 | 498,049 | `c1553bcff3f94ec0b18c8f5e41296f78474320f1597b305170131756b0bc94d3` | 3,643 | 13,005 |
| S2 | 494,010 | `2576c32ed3778d2447b761d0bbff88972e8ca724edcef010d362a9562f42dd81` | 3,681 | 12,999 |

The S1r input check compared S1's generated `pluto.ini` against the requested override values in memory. Exactly two lines differ, `DROP_M` from `5.434793325e-12` to `5.87881e-12` kg and `DROP_A0` from `5.501596089e-06` to `4.15808e-06` m. The solver, case YAML, tables, mesh and all other `pluto.ini` entries remain the S1 values in this candidate comparison. S1r is not launched while the E1 three-member preflight is outstanding.
