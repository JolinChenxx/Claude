
## 2026-12-24 14:06 UTC+8 continuation

The sync-wall W-off check is running in `D:\sim_runs\SYNC_1223\S4W_off_syncwall_30_retry4` and has reached 29.499 ns in `budget.csv`; its independent prefix/dump verdict is still pending. It uses executable SHA-256 `1cbfffe66c55cdd3e7993c2681ea06fce9971baa9243346b293a5d09cdcbd1bf` and `parabolic_update.o` SHA-256 `99304cd7035422640e5e7d45fe60d3e16a28cd4d7bb6381478b02714b235cb6d`.

Per the updated instruction, S4W-lo and S4W-hi were launched concurrently with the W-off check through one-shot Task Scheduler tasks `SYNC_1223_S4W_lo_syncwall_1350b` and `SYNC_1223_S4W_hi_syncwall_1350b`. Output folders are `D:\sim_runs\SYNC_1223\S4W_lo_syncwall_1350b` and `D:\sim_runs\SYNC_1223\S4W_hi_syncwall_1350b`. Both have active target-server and PLUTO processes. They use S4 rebuilt DROP values, side-table SHA-256 `69e9233ef5eb5252163535de4fd67f224423968aad39f45afdf8ffc9f763e311`, and wall-jump alphas 0.698 and 0.823. CPU samples remained below 25% during launch. A prior launch attempt failed before solver start because it referenced a missing launcher path. Those failed folders and logs are retained.
