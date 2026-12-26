# S1/S2 pair scoring

The 2126881a registered scorer was run directly from `D:\sim_tools\SYNC_1223_score_2126881a\scripts\score_sync.py` with the workstation Lipsim environment on `PATH`. The scorer source SHA-256 is `1c394905bdae6db1a7ecf9f2cc9a0f9a071efecca229f76f758d795a74a9f3dc`, matching the registered commit. Command:

```text
python scripts/score_sync.py pair D:\sim_runs\SYNC_1223\S1_TDM51 D:\sim_runs\SYNC_1223\S2_TDM51 --out D:\sim_runs\SYNC_1223\S1_S2_pair_2126881a.json
```

The committed `S1_S2_pair.json` is that raw output, SHA-256 `bd7ede9692b37970e4d3b4812841e210be8d6cf0274818f96c9eaf9008241fe0`. The earlier note about a process-local norm workaround is superseded. No scorer file was modified.

| Solver horizon | Wall pressure L2 / 0.10 | Transmission RMS / 0.05 | Ring impulse / 0.10 | Vapour max / 0.10 (gas signed, target signed) | Gas absorption / 0.05 signed |
|---:|---:|---:|---:|---:|---:|
| 60 ns | 0.182663 FAIL | 0.012466 PASS | 0.063511 PASS | 0.034055 PASS (+3.182%, +3.405%) | +3.129% PASS |
| 200 ns | 0.206817 FAIL | 0.015570 PASS | 0.018277 PASS | 0.085230 PASS (-8.523%, -8.522%) | +1.427% PASS |
| 400 ns | 0.207047 FAIL | 0.011018 PASS | 0.019229 PASS | 0.091997 PASS (-9.200%, -9.200%) | +1.427% PASS |
| 800 ns | 0.207050 FAIL | 0.007791 PASS | 0.019310 PASS | 0.092525 PASS (-9.252%, -9.252%) | +1.427% PASS |

At 60, 200 and 400 ns, the registered `norms` calculation was applied to the included 0.5 ns bin prefix. Signed gas vapour and gas absorption use the corresponding budget prefix. Signed target vapour uses the cumulative `target_knight_kg + target_pe_kg + settled_kg` ledger through each horizon. The earlier checkpoint table is replaced by these calculations. The full 800 ns row and all per-run gates are the exact scorer output.

At 800 ns, S1 fails its independent DROP checks. Used `DROP_M=5.434793325e-12 kg`, rebuilt `5.87881e-12 kg`, relative error 0.0816980. Used `DROP_A0=5.501596089e-06 m`, rebuilt `4.15808e-06 m`, relative error 0.244205. Both limits are 0.05. The pair fails wall-pressure L2 at 0.207050 versus 0.10. Its vapour measure, 0.0925246, triggers the registered finer-member margin because it is at or above 0.10/1.5. S1 and S2 have raw `WinError 10054` text, adjudicated under 1223-N as passing close checks because both runs have rc 0, complete rank output and one acknowledged FINAL.
