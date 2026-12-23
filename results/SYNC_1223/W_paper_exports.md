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

The complete per-class splits are in each member's `exterior_heat_split.json`. Imaging uses the registered `configs/imaging/v3_kz_C0.yaml`, `D:\sim_runs\tables\v1d_kz`, offset 28 ns and band b. At this checkpoint, C1W_lo has 39/154 snapshots and C1W_hi has 40/154. Their imaging processes remain active. `frames_b_sa.npz` and `metrics_b_sa_high.csv` are pending. No partial image products were copied into the repository.

Files above 5 MB remain on D:. All committed files in this export checkpoint are below 5 MB.

## S1/S2 score checkpoint

The raw scorer JSON and 1223-N close adjudications are in `S1/` and `S2/`. S1 is raw FAIL because `drop_m=0.0816980478` exceeds 0.05 and `drop_a0=0.2442051804` exceeds 0.05. Its close check passes under 1223-N with 16 ranks done, PLUTO rc 0, 16,000 advances, 16,001 served rows and exactly one acknowledged FINAL at 800.0000000000002 ns. S2's raw score fails only the recorded Windows close-text item. Its 1223-N close check passes. Both members ended at 800 ns. The raw scorer outcomes are preserved without alteration.

S1/S2 `frames_b_sa.npz` and metrics are still processing on D:. At the checkpoint each imaging task had completed 32/154 snapshots.
