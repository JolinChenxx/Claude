# T094 progress

- Updated: 
2026-12-15 01:13:29 +08:00
 (Asia/Shanghai).
- Build: MSYS2 Basilisk crown, source `spatter/crown.c` from ws `8fee0e7c`, binary `D:\sim_runs\T092\crown_eaafe4c3.exe` (SHA-256 `29ed96443ddba2c2852bc2c877f1f727111bba0542062c4bc2817dd5efba6906`).
- Smoke gates (a)/(b)/(c) passed on current MSYS2 build; c matched reference exactly at 100 ns (`V_up=300.366`, `M_ej=2.40292`). T094 matrix launched with OMP_NUM_THREADS=1 per Claude directive.

| Run | Current crown.log last row | Job state |
|---|---|---|
| X_L11 | `29 1.93312 0 0.015465 0 0 0 0.125 96.2131 0.0017981 0` | running |
| F_L11 | `28 1.20842 0 0.00966734 0 0 0 0.125 79.2775 0.00144803 0` | running |
| X_L12 | `22 0.00179441 0 1.43553e-05 0 0 0 0.0625 27.0349 1.26052e-05 0` | running |
| X_L10 | `40 22.616 0.25 0.180928 0 0.25 0 0.25 250.158 0.0088507 6.75` | running |
| X_L11_HA1 | `28 1.19759 0 0.0095807 0 0 0 0.125 79.2772 0.00117697 0` | running |
| X_L11_HA4 | `29 1.93312 0 0.015465 0 0 0 0.125 96.2131 0.0017981 0` | running |
| X_L11_rg05 | `27 0.690274 0 0.00552219 0 0 0 0.125 70.4902 0.000837987 0` | running |
| X_L11_rg2 | `28 1.20228 0 0.00961821 0 0 0 0.125 79.2771 0.00113832 0` | running |

## Snapshot 
2026-12-15 01:20:20 +08:00
 (Asia/Shanghai)

| Run | Last crown.log line | State |
|---|---|---|
| X_L11 | `70 181.542 3.875 1.45233 0 3.875 0 1.375 655.673 0.00324203 14.625` | running |
| F_L11 | `75 226.974 4.625 1.81579 2 0.625 1.44541 1.125 718.831 0.00324325 12.125` | running |
| X_L12 | `36 15.5961 0.3125 0.124769 0 0.3125 0 0.4375 220.147 0.00256981 6.6875` | running |
| X_L10 | `147 618.598 0.75 4.94878 2 0.75 0.774224 6.25 1189.91 0.00885121 24.75` | running |
| X_L11_HA1 | `71 185.485 5.625 1.48388 0 5.625 0 1.375 671.339 0.00324203 13.875` | running |
| X_L11_HA4 | `70 181.533 3.625 1.45227 0 3.625 0 1.375 655.664 0.00324203 14.875` | running |
| X_L11_rg05 | `61 143.795 2.875 1.15036 0 2.875 0 1.125 549.043 0.0052772 12.125` | running |
| X_L11_rg2 | `80 220.907 5.125 1.76726 2 0.875 1.15786 1.625 767.628 0.00334907 12.875` | running |

## 2026-12-15 02:17 +08:00 — corrected-source matrix launch
Verified source `spatter/crown.c` SHA-256 `6b654bf424a5bcd609ff69bb59cc87bd1ba531ee99a93a65bfa4c390f3a9e392`; T092 smoke binary `D:\sim_runs\T092\smoke_dc08\crown.exe` SHA-256 `b9bd1db7e57b8f91dcfb65a2e953614d587de1dbdf93a8978a1087ccbb9764bcd`; gates a/b/c passed (T092 report). New corrected-source matrix launched in `D:\sim_runs\T094\corrected_eaafe4c3`, OMP_NUM_THREADS=1 per earlier explicit commander instruction. Original run directories/processes remain untouched; their older executable hash is `29ed96443ddba2c2852bc2c877f1f727111bba0542062c4bc2817dd5efba6906`.
| Run | Latest crown.log line | State |
|---|---|---|
| F_L11 | `27 0.734087 0 0.0058727 0 0 0 0.125 70.4905 0.00113372 0` | running |
| X_L10 | `37 13.8222 0 0.110578 0 0 0 0.25 244.267 0.0088507 0` | running |
| X_L11 | `36 14.6678 0.125 0.117342 0 0.125 0 0.375 216.822 0.00324203 6.375` | running |
| X_L11_HA1 | `27 0.693125 0 0.005545 0 0 0 0.125 70.4902 0.000824432 0` | running |
| X_L11_HA4 | `27 0.693125 0 0.005545 0 0 0 0.125 70.4902 0.000824432 0` | running |
| X_L11_rg05 | `26 0.352726 0 0.00282181 0 0 0 0.125 62.1942 0.00053068 0` | running |
| X_L11_rg2 | `27 0.696521 0 0.00557217 0 0 0 0.125 70.4901 0.000783645 0` | running |
| X_L12 | `20 0.000178067 0 1.42453e-06 0 0 0 0.0625 10.5906 1.01053e-05 0` | running |

## 2026-12-15 02:24 +08:00 — original attempt exit status

Original matrix (older executable hash `29ed96443ddba2c2852bc2c877f1f727111bba0542062c4bc2817dd5efba6906`): F_L11 exit 134 at 381 ns; X_L10 exit 139 at 608 ns; X_L11 exit 139 at 420 ns; HA1 exit 139 at 421 ns; HA4 exit 134 at 410 ns; rg05 exit 139 at 365 ns; rg2 exit 139 at 430 ns. No cause inferred; data retained. Original X_L12 remains running at 172 ns. Corrected-source matrix remains active under `corrected_eaafe4c3`; see following latest status table above.

## Matched-time reproducibility check — first vs corrected batch (2026-12-15 02:44 +08:00)

Compared all 11 numeric `crown.log` columns at equal integer `t_ns` values between `D:\sim_runs\T094\<id>` (first batch) and `D:\sim_runs\T094\corrected_eaafe4c3\<id>`. The `Δ vs other batch` column is the maximum absolute numeric difference over every shared row from `t_ns=0` through the listed shared endpoint. All shared rows match exactly in parsed numeric values (`Δ=0`).

| Run | First batch last `t_ns` | Corrected batch last `t_ns` | Shared endpoint `t_ns` | Shared rows | Δ vs other batch (max abs, all fields) |
|---|---:|---:|---:|---:|---:|
| X_L11 | 420 | 213 | 213 | 214 | 0 |
| F_L11 | 381 | 217 | 217 | 218 | 0 |
| X_L12 | 180 | 87 | 87 | 88 | 0 |
| X_L10 | 608 | 486 | 486 | 487 | 0 |
| X_L11_HA1 | 421 | 202 | 202 | 203 | 0 |
| X_L11_HA4 | 410 | 201 | 201 | 202 | 0 |
| X_L11_rg05 | 365 | 171 | 171 | 172 | 0 |
| X_L11_rg2 | 430 | 244 | 244 | 245 | 0 |


## Snapshot 2026-12-15 03:22:28 +08:00 — read-only scheduled progress

Inspected run metadata (job.json/exitcode.txt) and each available crown.log; no simulation directories or jobs were modified. Crown-log file timestamps are shown in Asia/Shanghai.

| Batch | Matrix member | Final crown.log line | Log timestamp | Job state |
|---|---|---|---|---|
| corrected_eaafe4c3 | F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 +08:00 | finished (exit 134) |
| corrected_eaafe4c3 | X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 +08:00 | finished (exit 134) |
| corrected_eaafe4c3 | X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L12 | `169 833.446 17.6875 6.66757 19 7.8125 2.74564 7.8125 1256.05 0.00267335 15.6875` | 2026-12-15 03:20:33 +08:00 | running |
| F_L11 | F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 +08:00 | finished (exit 134) |
| range | F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| range | X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| range | X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| range | X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| range | X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| range | X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| range | X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| range | X_L12 | `197 990.039 21.1875 7.92031 20 11.1875 2.74671 8.4375 1340.5 0.00267357 19.0625` | 2026-12-15 03:22:24 +08:00 | running |
| X_L10 | X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 +08:00 | finished (exit 139) |
| X_L11 | X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 +08:00 | finished (exit 139) |
| X_L11_HA1 | X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 +08:00 | finished (exit 139) |
| X_L11_HA4 | X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 +08:00 | finished (exit 134) |
| X_L11_rg05 | X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 +08:00 | finished (exit 139) |
| X_L11_rg2 | X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 +08:00 | finished (exit 139) |
| X_L12 | X_L12 | `207 1025.46 22.3125 8.2037 25 12.4375 2.74672 8.5625 1351.09 0.00267362 20.0625` | 2026-12-15 03:21:54 +08:00 | running |



## Snapshot 2026-12-15 05:20:48 +08:00 — scheduled read-only progress

Read-only inspection of T094 run metadata and crown.log files; no simulation/run directory was modified. Log timestamps are Asia/Shanghai.

| Batch | Matrix member | Current final crown.log line | Log timestamp | Job state |
|---|---|---|---|---|
| original | F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 +08:00 | finished (exit 134) |
| original | X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 +08:00 | finished (exit 139) |
| original | X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 +08:00 | finished (exit 139) |
| original | X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 +08:00 | finished (exit 139) |
| original | X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 +08:00 | finished (exit 134) |
| original | X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 +08:00 | finished (exit 139) |
| original | X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 +08:00 | finished (exit 139) |
| original | X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 +08:00 | finished (exit 134) |
| corrected_eaafe4c3 | X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 +08:00 | finished (exit 134) |
| corrected_eaafe4c3 | X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 +08:00 | finished (exit 139) |
| corrected_eaafe4c3 | X_L12 | `229 1081.8 24.9375 8.65436 25 15.0625 2.74716 8.8125 1391 0.00267369 22.3125` | 2026-12-15 05:17:44 +08:00 | running |
| range | F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| range | X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| range | X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| range | X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| range | X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| range | X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| range | X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| range | X_L12 | `265 1137.87 28.9375 9.10298 25 15.4375 4.98662 9.1875 1440.08 0.00267375 19.9375` | 2026-12-15 05:20:17 +08:00 | running |


## Scheduled read-only snapshot — 2026-12-15 07:21:00 +08:00 (Asia/Shanghai)

| Run | Current final `crown.log` line | Log mtime (+08:00) | Job state |
|---|---|---|---|
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) |
| range | F_L12 | launched 2026-12-15 08:25 +08:00, maxlevel 12, drive_F, CROWN_FIELDS=2, OMP_NUM_THREADS=1 | running |

## Scheduled read-only snapshot — 2026-12-15 09:20:29 +08:00 (Asia/Shanghai)

| Batch | Run | Current final `crown.log` line | Log mtime (+08:00) | Job state |
|---|---|---|---|---|
| range | F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| range | F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 +08:00 | running |
| range | X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| range | X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| range | X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| range | X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| range | X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| range | X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| range | X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 +08:00 | finished (exit 0) |
| range | F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | stopped (exit 134, 2026-12-15 09:21 +08:00) |
| range | F_L12_retry | launched 2026-12-15 09:30 +08:00, maxlevel 12, drive_F, CROWN_FIELDS=2, OMP_NUM_THREADS=1, stdout/stderr redirected to run.out/run.err | running |

### F_L12 workstation retry

| Batch | Run | Final crown.log row | Exit recorded | Status |
|---|---|---|---|---|
| range | F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:02:23 +08:00 | aborted (exit 134) |

## Scheduled read-only snapshot — 2026-12-15 11:22:03 +08:00 (Asia/Shanghai)

| Batch | Run | Current final `crown.log` line | Log mtime (+08:00) | Job state |
|---|---|---|---|---|
| range | F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| range | F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 +08:00 | finished (exit 134) |
| range | F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 +08:00 | finished (exit 134) |
| range | X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| range | X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| range | X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| range | X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| range | X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| range | X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| range | X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 +08:00 | finished (exit 0) |

## Scheduled read-only snapshot — 2026-12-15 13:23:34 +08:00 (Asia/Shanghai)

Inspected only D:\sim_runs\T094\range run metadata (job.json/exitcode.txt) and each matrix member's crown.log; no simulation/run directory was modified. All listed runs have finished; the F_L12 retry is included as the replacement attempt and also finished with exit 134.

| Batch | Matrix member | Final crown.log line | Log timestamp | Job state |
|---|---|---|---|---|
| range | F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| range | F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 +08:00 | finished (exit 134) |
| range | F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 +08:00 | finished (exit 134) |
| range | X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| range | X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| range | X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| range | X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| range | X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| range | X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| range | X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 +08:00 | finished (exit 0) |

## Scheduled read-only snapshot — 2026-12-15 15:24:02 +08:00 (Asia/Shanghai)

Inspected only T094 run metadata and each matrix member's crown.log. No simulation/run directory was modified. This snapshot covers the production ange matrix; all runs are finished (exit 0 except F_L12 and F_L12_retry, exit 134).

| Batch | Matrix member | Final crown.log line | Log timestamp | Job state |
|---|---|---|---|---|
| range | F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| range | F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 +08:00 | finished (exit 134) |
| range | F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 +08:00 | finished (exit 134) |
| range | X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| range | X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| range | X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| range | X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| range | X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| range | X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| range | X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 +08:00 | finished (exit 0) |

## 2026-12-15 21:10:18 +08:00 — WSL X_L13 / F_L13 progress

| Run | Last `crown.log` row | stderr Poisson / convergence warnings | Process state |
|---|---|---|---|
| X_L13 | `82 241.562 6.96875 1.9325 0 6.96875 0 1.71875 787.636 0.00385114 18.0312` | none; startup banner only | running, PID 1201, OMP=8 |
| F_L13 | `100 364.818 9.65625 2.91854 12 2.71875 2.02226 -0 937.229 0.00301776 12.4688` | none; startup banner only | running, PID 1202, OMP=8 |

Per Claude request, include both runs' latest log rows and a Poisson/convergence scan of their stderr in every two-hourly progress entry.
## Scheduled read-only snapshot — 2026-12-15 21:26:30 +08:00 (Asia/Shanghai)

Inspected only T094 range production metadata and each matrix member's crown.log. No simulation/run directory was modified.

| Matrix member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

## Snapshot 2026-12-15 23:21:16 +08:00 (Asia/Shanghai)

T094 matrix crown.log metadata snapshot. No T094 simulation process was present at inspection; recorded job state is finished/inactive.

| Run | Current final crown.log line | Job state |
|---|---|---|
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | finished/inactive |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | finished/inactive |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | finished/inactive |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | finished/inactive |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | finished/inactive |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | finished/inactive |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | finished/inactive |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | finished/inactive |


## 2026-12-16 00:20 +08:00 — WSL L13 progress (event update)

| Run | Last `crown.log` row | stderr Poisson / convergence warnings | Process state |
|---|---|---|---|
| X_L13 | `149 673.191 15.7812 5.38553 17 5.46875 2.29181 6.59375 1193.67 0.00385122 16.4688` | 4 occurrences: `src/poisson.h:219: warning: convergence for u.x not reached after 100 iterations`; residuals 0.0198305, 1.17364, 0.00156096, 0.0429377 (tolerance 0.001) | running, PID 1201, OMP=8 |
| F_L13 | `149 712.786 29.9688 5.70229 27 24.2812 2.31414 -0 1193.54 0.00301817 18.7188` | none; startup banner only | running, PID 1202, OMP=8 |

The 2026-12-15 19:52 Windows monitor heartbeat predates these WSL runs and does not enumerate WSL processes. Future two-hour updates will include each L13 log row and stderr warning scan.
## 2026-12-16 00:54 +08:00 — WSL L13 warning update

| Run | Last `crown.log` row | stderr Poisson warnings | State |
|---|---|---:|---|
| X_L13 | `157 737.366 16.8438 5.89893 17 6.21875 2.29206 7.28125 1225.08 0.00385124 17.5938` | 6 total; newest residuals 0.0115385 and 0.00284694, both after 100 relaxations at tolerance 0.001 | running, PID 1201, OMP=8 |
| F_L13 | `153 742.444 32.8438 5.93956 28 26.7188 2.31999 -0 1202.92 0.00301817 19.0938` | 0 | running, PID 1202, OMP=8 |

Neither run has finished. No tuning or stop action taken.
## Snapshot 2026-12-16 01:20:41 +08:00 (Asia/Shanghai)

Read-only snapshot of the production matrix in D:\sim_runs\T094\range. Job state comes from each member's run metadata (exitcode.txt); crown-log timestamps are local time.

| Matrix member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 +08:00 | finished (exit 0) |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |

## 2026-12-16 02:53 +08:00 — WSL L13 two-hour progress

| Run | Last `crown.log` row | stderr Poisson warnings | State |
|---|---|---:|---|
| X_L13 | `174 875.811 19.1562 7.00649 20 8.15625 2.80095 8.03125 1273.63 0.0038513 16.7812` | 38 occurrences of `src/poisson.h:219: warning: convergence for u.x not reached after 100 iterations`; latest residuals 0.00585478, 0.00136783, 0.0221435, 0.00169733, 0.00101486, 0.00991369 (tolerance 0.001) | running, PID 1201, OMP=8 |
| F_L13 | `165 815.691 40.2812 6.52553 27 33.7812 2.30904 3.46875 1244.12 0.00301818 18.2812` | 0 | running, PID 1202, OMP=8 |

Direct WSL process inspection confirms both are live; the Windows monitor process summary does not include them. No tuning/stopping performed.## Snapshot 2026-12-16 03:20:34 +08:00 (Asia/Shanghai)

Read-only snapshot of the T094 range matrix metadata and crown.log files. Log timestamps are local time.

| Matrix member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) |

## Snapshot 2026-12-16 05:22:44 +08:00 (Asia/Shanghai)

Read-only snapshot of the T094 range matrix metadata and crown.log files. Job state comes from each member's run metadata (`exitcode.txt`); crown-log timestamps are local time.

| Matrix member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 +08:00 | finished (exit 0) |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 +08:00 | finished (exit 134) |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 +08:00 | finished (exit 134) |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 +08:00 | finished (exit 0) |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 +08:00 | finished (exit 0) |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 +08:00 | finished (exit 0) |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 +08:00 | finished (exit 0) |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 +08:00 | finished (exit 0) |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 +08:00 | finished (exit 0) |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 +08:00 | finished (exit 0) |

## Snapshot 2026-12-16 07:21:43 +08:00 (Asia/Shanghai)

Read-only snapshot of T094 run metadata and `crown.log` files. No simulation/run directory or job was modified. All listed members are inactive according to `exitcode.txt`.

| Matrix path/member | Current final `crown.log` line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| direct/F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) |
| direct/X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) |
| direct/X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) |
| direct/X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) |
| direct/X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) |
| direct/X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) |
| direct/X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) |
| direct/X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) |
| range/F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) |
| range/F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) |
| range/F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) |
| range/X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) |
| range/X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) |
| range/X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) |
| range/X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) |
| range/X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) |
| range/X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) |
| range/X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) |

## Snapshot 2026-12-16 08:08:14 +08:00 (Asia/Shanghai) — WSL L13 partial logs and geometry

Read-only snapshot of the live WSL runs. Copied and SHA-256 verified crown.log plus all currently present acets_*.dat and pieces_*.dat files: X_L13 43 files (494,889 bytes), F_L13 41 files (783,620 bytes). No run fields or run-directory files were changed.

| Run | Latest crown.log row | un.err u.x Poisson nonconvergence warnings | State |
|---|---|---:|---|
| X_L13 | 206 1033.39 23.4062 8.26708 17 11.9062 2.80189 8.59375 1351.05 0.00385139 20.9688 | 166 (latest residual 0.00488424; tolerance 0.001) | running, PID 1201, OMP=8 |
| F_L13 | 192 983.059 56.6562 7.86447 34 12.4062 3.51579 7.84375 1310.82 0.00301818 18.7188 | 4 (latest residual 0.00117514; tolerance 0.001) | running, PID 1202, OMP=8 |

Snapshot files: esults/T095/X_L13_partial/ and esults/T095/F_L13_partial/. The 05:22 and 07:21 snapshot headings did not include L13 rows; no contemporaneous row copies were archived, so those historical rows are not reconstructed. Include both L13 rows and warning counts in each subsequent two-hour progress update; repeat the file snapshot at 11:00 +08:00 for the noon check.
## Snapshot 2026-12-16 09:22:32 +08:00 (Asia/Shanghai)

Read-only snapshot of all T094 range runs. Job state is from each run's `exitcode.txt`; log timestamps are the `crown.log` modification times.

| Range member | Current final `crown.log` line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885251 11.25` | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) |


## T095 WSL L13 snapshot — 2026-12-16 11:02:16 +08:00

| Run | Current crown.log last row | Exact run.err warning count |
|---|---|---:|
| X_L13 | `212 1051.12 24.2188 8.40897 17 12.6562 2.80199 8.65625 1364.26 0.0038514 21.5938` | 209 |
| F_L13 | `196 1001.17 59.0938 8.00937 38 13.0938 3.59898 8.03125 1339.87 0.00301818 18.7188` | 23 |

Copied each crown.log and all present facets_*.dat / pieces_*.dat files to its results/T095/*_partial/ directory. SHA-256 matched source and destination for every file, and source hashes were stable during the copy. No fields or run state files were copied, and neither source run directory was modified.

## Scheduled read-only progress snapshot 2026-12-16 11:22:09 +08:00

Range run metadata checked under D:\sim_runs\T094\range (10 members). No new rows since the previous range snapshot. crown.log timestamps below are local time (+08:00); completion state is from run exit metadata.

| Range member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Related T094 imaging job metadata checked: T094_C2X PID 20968, exit 0; T094_C2F PID 17820, exit 0. No simulation was started, stopped, or modified.
## Scheduled read-only progress snapshot 2026-12-16 13:21:24 +08:00

Read-only T094 range snapshot. All 10 range members retain the same final crown.log rows, timestamps, and exit states recorded in the 2026-12-16 11:22:09 snapshot above. Each run's exitcode.txt and crown.log were checked again. No new rows or metadata changes were observed.

## Scheduled read-only progress snapshot 2026-12-16 15:21:37 +08:00

Read-only check of all T094 range runs. The same 10 range rows, log modification timestamps, and exit states remain as in the previous snapshot. No new crown.log rows or metadata changes were observed. Log timestamps are local time (+08:00); state comes from each run's exitcode.txt.

| Range member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |
## Scheduled read-only progress snapshot 2026-12-16 17:22:58 +08:00

Read-only T094 range snapshot. All 10 range members retain the same final crown.log rows, timestamps, and exit states as the 2026-12-16 15:21:37 snapshot; each crown.log and exitcode.txt was rechecked. No new rows or metadata changes were observed.

| Range member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |


## Scheduled read-only progress snapshot - 2026-12-17 03:57:27 +08:00

No new rows or metadata changes since the previous snapshot. Read-only check of all 10 T094 range members under D:\sim_runs\T094\range. Log timestamps are local time (+08:00); job state is from exitcode.txt.

| Range member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885251 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

No simulation or run directory was modified.


## Scheduled read-only progress snapshot - 2026-12-17 05:21:56 +08:00

No new rows or metadata changes since the previous snapshot. Read-only check of all 10 T094 range members under D:\sim_runs\T094\range. Log timestamps are local time (+08:00); job state is from exitcode.txt.

| Range member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

No simulation or run directory was modified.

## Snapshot 2026-12-17 07:20:32 +08:00

Read-only inspection of D:\sim_runs\T094\range run metadata, exit-code files, and crown logs. All listed range processes have exit-code records, so their current state is finished (exit 0 or 134). Crown-log timestamps are local time.

| Run | Final crown.log row | Log timestamp | State / exit |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 +08:00 | finished / 0 |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 +08:00 | finished / 134 |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 +08:00 | finished / 134 |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 +08:00 | finished / 0 |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 +08:00 | finished / 0 |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 +08:00 | finished / 0 |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 +08:00 | finished / 0 |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 +08:00 | finished / 0 |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 +08:00 | finished / 0 |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 +08:00 | finished / 0 |
## Scheduled read-only progress snapshot 2026-12-17 09:21:47 +08:00

Read-only inspection of all 10 T094 range members under D:\\sim_runs\\T094\\range. Crown log timestamps are local time (+08:00); job state is from each run's exitcode.txt.

| Range member | Current final crown.log line | Log timestamp (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

No new rows or metadata changes since the previous snapshot. No simulation or run directory was modified.


## Scheduled read-only progress snapshot - 2026-12-17 11:22:00 +08:00

Range runs under D:\sim_runs\T094\range. Job states come from exitcode.txt. All 10 range rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related job exit metadata checked for T094_C2F (exit 0), T094_C2X (exit 0), T094_render (exit 0).

See the companion T095 progress entry for the six WSL runs sampled in this pass.


## Scheduled read-only progress snapshot - 2026-12-17 13:21:20 +08:00

Range runs under D:\sim_runs\T094\range. Job states come from each run's exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related job exit metadata checked for T094_C2F (exit 0), T094_C2X (exit 0), T094_render (exit 0).

See the T095 progress entry for the six WSL runs sampled in this pass.


## Scheduled read-only progress snapshot - 2026-12-17 15:21:01 +08:00

Range runs under D:\sim_runs\T094\range. Job states come from each run's exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related job exit metadata checked for T094_C2F (exit 0), T094_C2X (exit 0), T094_render (exit 0).

See [T095 progress](../T095/progress.md) for the six WSL runs sampled at the same time.


## Scheduled read-only progress snapshot - 2026-12-17 17:21:43 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

See [T095 progress](../T095/progress.md) for the six WSL runs sampled at the same time.


## Scheduled read-only progress snapshot - 2026-12-17 19:21:21 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

See [T095 progress](../T095/progress.md) for the six WSL runs sampled at the same time.


## Scheduled read-only progress snapshot - 2026-12-17 21:21:23 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

See [T095 progress](../T095/progress.md) for the six WSL runs sampled at the same time.


## Scheduled read-only progress snapshot - 2026-12-17 23:21:05 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

See [T095 progress](../T095/progress.md) for the six WSL runs sampled at the same time.


## Scheduled read-only progress snapshot - 2026-12-18 01:21:37 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

See [T095 progress](../T095/progress.md) for the six WSL runs sampled at the same time.


## Scheduled read-only progress snapshot - 2026-12-18 03:21:34 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

WSL2 Ubuntu-24.04. Warning counts are the number of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 375 1220.57 44.4688 9.76459 29 0.34375 8.97353 10.0312 1536.32 0.00385162 13.8438 | 2026-12-18 03:16:15 +0800 | 1265 | Rsl / 1201 |
| F_L13 | 309 1211.29 114.531 9.69036 51 13.5312 6.43975 10.1562 1493.18 0.00301821 21.3438 | 2026-12-18 03:18:52 +0800 | 516 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 05:22:11 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 384 1224.4 45.5312 9.79523 30 0.34375 8.97379 10.0938 1544.99 0.00385162 13.9688 | 2026-12-18 05:16:34 +0800 | 1287 | Rsl / 1201 |
| F_L13 | 314 1215.92 116.531 9.72737 52 13.9062 6.43947 10.1562 1493.21 0.00301821 21.7188 | 2026-12-18 04:57:51 +0800 | 520 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 07:21:44 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 391 1227.24 46.2812 9.81791 32 0.34375 8.97403 10.0938 1552.76 0.00385162 14.0312 | 2026-12-18 07:06:52 +0800 | 1303 | Rsl / 1201 |
| F_L13 | 318 1219.73 118.094 9.75783 54 14.2188 6.4394 10.1562 1494.86 0.00301821 21.9688 | 2026-12-18 07:11:25 +0800 | 545 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 09:21:31 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 399 1230.32 47.1562 9.84259 32 0.34375 8.97421 10.1562 1557.4 0.00385162 14.0938 | 2026-12-18 09:18:22 +0800 | 1323 | Rsl / 1201 |
| F_L13 | 322 1223.51 119.594 9.78808 56 14.4688 6.44292 10.2188 1494.99 0.00301821 22.2812 | 2026-12-18 09:14:09 +0800 | 555 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 11:22:09 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 408 1233.62 48.1562 9.869 31 0.40625 8.97468 10.1562 1557.73 0.00385162 14.1562 | 2026-12-18 11:15:37 +0800 | 1338 | Rsl / 1201 |
| F_L13 | 326 1227.09 121.156 9.8167 55 3.15625 8.38282 10.2188 1499.41 0.00301821 18.9688 | 2026-12-18 11:05:01 +0800 | 567 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 13:22:20 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-18 15:22:09 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json where present and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-18 17:22:23 +08:00

Range runs under D:\sim_runs\T094\range. Job states use job.json and exitcode.txt. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-18 19:21:54 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-18 21:22:25 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-18 23:22:21 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-19 01:25:07 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).



## Scheduled read-only progress snapshot - 2026-12-19 07:22:37 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).


## Scheduled read-only progress snapshot - 2026-12-19 09:22:06 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

## Scheduled read-only progress snapshot - 2026-12-19 11:22:06 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

## Scheduled read-only progress snapshot - 2026-12-19 13:23:08 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

## Scheduled read-only progress snapshot - 2026-12-19 15:23:10 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished, exit 0), T094_C2X (finished, exit 0), T094_render (finished, exit 0).

## Scheduled read-only progress snapshot - 2026-12-19 17:22:52 +08:00

Range runs under D:\sim_runs\T094\range. Job states use available job.json and exitcode.txt metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under D:\sim_runs\T094

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished, exit 0), T094_C2X (finished, exit 0), T094_render (finished, exit 0).

## Scheduled read-only progress snapshot - 2026-12-19 19:22:28 +08:00

Range runs under `D:\sim_runs\T094\range`. Job states use `job.json` and `exitcode.txt` metadata. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished, exit 0), T094_C2X (finished, exit 0), T094_render (finished, exit 0).

## Scheduled read-only progress snapshot - 2026-12-19 21:23:32 +08:00

Range runs under `D:\sim_runs\T094\range`. Job states use `job.json` where present and `exitcode.txt`. All 18 final rows, timestamps, and exit states match the previous snapshot.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished, exit 0), T094_C2X (finished, exit 0), T094_render (finished, exit 0).

## Scheduled read-only progress snapshot - 2026-12-19 23:23:10 +08:00

Range runs under `D:\sim_runs\T094\range`. Job states use `job.json` where present and `exitcode.txt`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished, exit 0), T094_C2X (finished, exit 0), T094_render (finished, exit 0).

## Scheduled read-only progress snapshot - 2026-12-20 01:22:45 +08:00

Range runs under `D:\sim_runs\T094\range`. Job states use `job.json` where present and `exitcode.txt`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished, exit 0), T094_C2X (finished, exit 0), T094_render (finished, exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 573 1268.38 62.9062 10.147 33 0.53125 8.97714 10.5938 1624.77 0.00385162 14.7812 | 2026-12-20 01:18:49 +0800 | 1730 | Rsl / 1201 |
| F_L13 | 442 1298.47 162.906 10.3878 71 0.46875 8.54605 10.4062 1577.43 0.00301821 19.0312 | 2026-12-20 01:15:07 +0800 | 656 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 03:23:05 +08:00

Range runs under `D:\sim_runs\T094\range`. Job states use `job.json` where present and `exitcode.txt`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Related jobs: T094_C2F (finished (exit 0)), T094_C2X (finished (exit 0)), T094_render (finished (exit 0)).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every run.err line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL ps, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 579 1269.22 63.3438 10.1538 33 0.53125 8.97721 10.6562 1624.78 0.00385162 14.8438 | 2026-12-20 03:12:48 +0800 | 1757 | Rsl / 1201 |
| F_L13 | 449 1300.55 165.406 10.4044 73 0.46875 8.54562 10.7812 1577.38 0.00301821 19.0312 | 2026-12-20 03:21:04 +0800 | 662 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 05:23:00 +08:00

Log modification times are local. Job states use `job.json` where present and `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F (exit 0), T094_C2X (exit 0), T094_render (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 589 1270.58 63.9062 10.1646 33 0.53125 8.97737 10.6562 1627.27 0.00385162 14.8438 | 2026-12-20 05:20:02 +0800 | 1773 | Rsl / 1201 |
| F_L13 | 455 1302.15 167.531 10.4172 73 0.46875 8.54528 10.8438 1577.9 0.00301821 19.0312 | 2026-12-20 05:19:24 +0800 | 670 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 07:23:20 +08:00

Log modification times are local. Job states use `job.json` where present and `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (+08:00) | Job state |
|---|---|---|---|
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 596 1271.49 64.3438 10.1719 33 0.53125 8.9774 10.6562 1627.28 0.00385162 14.9062 | 2026-12-20 07:08:04 +0800 | 1796 | Rsl / 1201 |
| F_L13 | 461 1303.59 169.656 10.4287 74 0.46875 8.545 10.7812 1577.86 0.00301821 19.0312 | 2026-12-20 07:11:34 +0800 | 675 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 09:22:52 +08:00

Job states use `job.json` where present and `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | --- | --- |
| X_L13 | 603 1272.36 64.7188 10.1789 33 0.53125 8.97752 10.6562 1627.29 0.00385162 14.9062 | 2026-12-20 09:15:07 +0800 | 1830 | Rsl / 1201 |
| F_L13 | 468 1305.09 172.094 10.4407 76 0.46875 8.54472 10.7812 1586.37 0.00301821 19.0312 | 2026-12-20 09:21:29 +0800 | 682 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-20 11:23:11 +08:00

Job states use `job.json` where present and `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | 611 1273.3 65.1562 10.1864 33 0.53125 8.97752 10.6562 1636.34 0.00385162 14.9688 | 2026-12-20 11:13:37 +0800 | 1865 | Rsl / 1201 |
| F_L13 | 472 1305.87 173.469 10.4469 73 0.46875 8.54448 10.7812 1586.35 0.00301821 19.0312 | 2026-12-20 11:00:49 +0800 | 712 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 13:23:01 +08:00

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | 620 1274.31 65.5938 10.1945 33 0.53125 8.97772 10.7188 1643.08 0.00385162 14.9688 | 2026-12-20 13:12:01 +0800 | 1888 | Rsl / 1201 |
| F_L13 | 480 1307.3 176.219 10.4584 79 0.46875 8.54421 10.7812 1586.31 0.00301821 19.0312 | 2026-12-20 13:15:13 +0800 | 728 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 15:23:21 +08:00

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | 630 1275.33 66.0938 10.2027 33 0.53125 8.9778 10.7188 1647.83 0.00385162 15.0312 | 2026-12-20 15:17:08 +0800 | 1906 | Rsl / 1201 |
| F_L13 | 487 1308.4 178.656 10.4672 80 0.46875 8.54383 10.7188 1594.45 0.00301821 19.0312 | 2026-12-20 15:23:12 +0800 | 729 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 17:22:55 +08:00

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs: T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | 639 1276.18 66.4688 10.2095 33 0.53125 8.97791 10.7188 1648.36 0.00385162 15.0312 | 2026-12-20 17:12:21 +0800 | 1931 | Rsl / 1201 |
| F_L13 | 494 1309.38 181.031 10.475 79 0.53125 8.54343 10.7188 1599.91 0.00301821 19.0312 | 2026-12-20 17:13:08 +0800 | 729 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 21:24:12 +08:00

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125 | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | 195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375 | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | 800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25 | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | 800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875 | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | 800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625 | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | 800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125 | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | 800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125 | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | 800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125 | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | 800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875 | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | 381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625 | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | 608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25 | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | 420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625 | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | 421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375 | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | 410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625 | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | 365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375 | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | 430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625 | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | 238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875 | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | 661 1277.95 67.8438 10.2236 33 0.53125 8.97819 10.7812 1649.17 0.00385162 15.0938 | 2026-12-20 21:17:52 +0800 | 1976 | Rsl / 1201 |
| F_L13 | 507 1310.9 185.344 10.4872 77 0.53125 8.54287 10.7812 1607.78 0.00301821 19.0312 | 2026-12-20 21:04:30 +0800 | 735 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 23:24:13 +08:00

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | [object Object] | 2026-12-15 03:21:43 | finished (exit 0) |
| F_L12 | [object Object] | 2026-12-15 09:19:52 | finished (exit 134) |
| F_L12_retry | [object Object] | 2026-12-15 10:00:45 | finished (exit 134) |
| X_L10 | [object Object] | 2026-12-15 02:47:01 | finished (exit 0) |
| X_L11 | [object Object] | 2026-12-15 03:04:44 | finished (exit 0) |
| X_L11_HA1 | [object Object] | 2026-12-15 03:06:17 | finished (exit 0) |
| X_L11_HA4 | [object Object] | 2026-12-15 03:10:35 | finished (exit 0) |
| X_L11_rg05 | [object Object] | 2026-12-15 03:20:56 | finished (exit 0) |
| X_L11_rg2 | [object Object] | 2026-12-15 03:08:40 | finished (exit 0) |
| X_L12 | [object Object] | 2026-12-15 08:45:43 | finished (exit 0) |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | [object Object] | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | [object Object] | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | [object Object] | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | [object Object] | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | [object Object] | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | [object Object] | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | [object Object] | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | [object Object] | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | [object Object] | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | [object Object] | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | [object Object] | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | [object Object] | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | [object Object] | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | [object Object] | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | [object Object] | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | [object Object] | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts include every `run.err` line containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | 671 1278.6 68.7812 10.2288 33 0.59375 8.97822 10.7812 1651.14 0.00385162 15.1562 | 2026-12-20 23:08:52 +0800 | 1993 | Rsl / 1201 |
| F_L13 | 514 1311.56 187.656 10.4925 77 0.53125 8.54244 10.7812 1607.74 0.00301821 19.0312 | 2026-12-20 23:22:47 +0800 | 741 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 01:23:44 +08:00

Range runs under `D:\sim_runs\T094\range`. Recorded PIDs and start times come from `job.json` where present.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `681 1279.17 69.6562 10.2333 33 0.59375 8.97829 10.7812 1651.15 0.00385162 15.1562` | 2026-12-21 01:21:53 +0800 | 2011 | Rsl / 1201 |
| F_L13 | `520 1312.07 189.594 10.4965 79 0.53125 8.54219 10.7812 1610.23 0.00301821 19.0312` | 2026-12-21 01:04:06 +0800 | 743 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-21 03:24:17 +08:00

Range runs under `D:\sim_runs\T094\range`. Recorded PIDs and start times come from `job.json` where present.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `[object Object]` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `[object Object]` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `[object Object]` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `[object Object]` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `[object Object]` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `[object Object]` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `[object Object]` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `[object Object]` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `[object Object]` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `[object Object]` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | `[object Object]` | 2026-12-15 02:03:07 | finished (exit 134) |
| X_L10 | `[object Object]` | 2026-12-15 01:45:36 | finished (exit 139) |
| X_L11 | `[object Object]` | 2026-12-15 02:12:19 | finished (exit 139) |
| X_L11_HA1 | `[object Object]` | 2026-12-15 02:13:34 | finished (exit 139) |
| X_L11_HA4 | `[object Object]` | 2026-12-15 02:14:06 | finished (exit 134) |
| X_L11_rg05 | `[object Object]` | 2026-12-15 02:14:50 | finished (exit 139) |
| X_L11_rg2 | `[object Object]` | 2026-12-15 02:02:58 | finished (exit 139) |
| X_L12 | `[object Object]` | 2026-12-15 05:00:00 | finished (exit 139) |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state |
| --- | --- | --- | --- |
| F_L11 | `[object Object]` | 2026-12-15 03:06:19 | finished (exit 134) |
| X_L10 | `[object Object]` | 2026-12-15 02:50:38 | finished (exit 139) |
| X_L11 | `[object Object]` | 2026-12-15 03:17:52 | finished (exit 139) |
| X_L11_HA1 | `[object Object]` | 2026-12-15 03:20:49 | finished (exit 139) |
| X_L11_HA4 | `[object Object]` | 2026-12-15 03:18:35 | finished (exit 134) |
| X_L11_rg05 | `[object Object]` | 2026-12-15 03:19:36 | finished (exit 139) |
| X_L11_rg2 | `[object Object]` | 2026-12-15 03:09:55 | finished (exit 139) |
| X_L12 | `[object Object]` | 2026-12-15 06:00:35 | finished (exit 139) |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `691 1279.64 70.5938 10.2371 33 0.59375 8.97833 10.7812 1651.15 0.00385162 15.2188` | 2026-12-21 03:23:02 +0800 | 2036 | Rsl / 1201 |
| F_L13 | `526 1312.54 191.594 10.5003 78 0.53125 8.54208 10.7812 1610.2 0.00301821 19.0312` | 2026-12-21 03:01:59 +0800 | 750 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-21 05:23:05 +08:00

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `698 1279.92 71.2188 10.2394 33 0.59375 8.97841 10.7812 1651.16 0.00385162 15.2188` | 2026-12-21 05:15:39 +0800 | 2069 | Rsl / 1201 |
| F_L13 | `534 1313.09 194.156 10.5047 77 0.53125 8.54173 10.7812 1617.02 0.00301821 19.0312` | 2026-12-21 05:19:06 +0800 | 756 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 07:23:19 +08:00

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `707 1280.21 71.9688 10.2417 35 0.59375 8.97824 10.7812 1651.15 0.00385162 15.2188` | 2026-12-21 07:15:57 +0800 | 2079 | Rsl / 1201 |
| F_L13 | `547 1313.83 198.281 10.5106 78 0.53125 8.5412 10.7812 1616.96 0.00301821 19.0312` | 2026-12-21 07:18:06 +0800 | 760 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 09:24:28 +08:00

### T094 Windows runs

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Run directories directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `716 1280.43 72.7812 10.2435 36 0.59375 8.97818 10.7812 1651.14 0.00385162 15.2812` | 2026-12-21 09:22:19 +0800 | 2091 | Rsl / 1201 |
| F_L13 | `555 1314.19 200.781 10.5135 78 0.53125 8.54087 10.8438 1621.46 0.00301821 19.0312` | 2026-12-21 09:20:36 +0800 | 764 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 11:24:03 +08:00

### T094 Windows runs

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `728 1280.65 73.8438 10.2452 39 0.59375 8.97829 10.7812 1663.38 0.00385162 15.2812` | 2026-12-21 11:17:17 +0800 | 2100 | Rsl / 1201 |
| F_L13 | `561 1314.43 203.031 10.5155 78 0.53125 8.54064 10.8438 1621.43 0.00301821 19.0312` | 2026-12-21 11:06:17 +0800 | 769 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 13:23:49 +08:00

### T094 Windows runs

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs directly under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `737 1280.73 74.5938 10.2458 40 0.59375 8.97822 10.7812 1663.38 0.00385162 15.3438` | 2026-12-21 13:17:36 +0800 | 2133 | Rsl / 1201 |
| F_L13 | `569 1314.72 206.406 10.5177 75 0.53125 8.5404 10.8438 1621.53 0.00301821 19.0312` | 2026-12-21 13:15:23 +0800 | 774 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 15:23:46 +08:00

### T094 Windows runs

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `748 1280.74 75.5312 10.2459 40 0.59375 8.97829 10.7812 1663.38 0.00385162 15.3438` | 2026-12-21 15:21:40 +0800 | 2154 | Rsl / 1201 |
| F_L13 | `575 1314.88 208.969 10.519 77 0.53125 8.54009 10.8438 1621.5 0.00301821 19.0312` | 2026-12-21 15:01:15 +0800 | 798 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 17:23:26 +08:00

### T094 Windows runs

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\\sim_runs\\T094\\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\\sim_runs\\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\\sim_runs\\T094\\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `758 1280.67 76.3438 10.2454 40 0.59375 8.97811 10.8438 1666.64 0.00385163 15.4062` | 2026-12-21 17:18:30 +0800 | 2170 | Rsl / 1201 |
| F_L13 | `581 1315.01 211.719 10.5201 76 0.53125 8.53986 10.8438 1621.48 0.00301821 19.0312` | 2026-12-21 17:01:17 +0800 | 802 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-21 19:24:12 +08:00

### T094 Windows runs

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `767 1280.55 77.1562 10.2444 40 0.59375 8.97815 10.8438 1666.63 0.00385163 15.4062` | 2026-12-21 19:15:24 +0800 | 2180 | Rsl / 1201 |
| F_L13 | `587 1315.13 214.406 10.521 76 0.53125 8.5395 10.9062 1623.91 0.00301821 19.0312` | 2026-12-21 19:10:45 +0800 | 815 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-21 21:24:15 +08:00

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `775 1280.39 77.7812 10.2432 41 0.59375 8.97814 10.8438 1666.64 0.00385163 15.4062` | 2026-12-21 21:08:14 +0800 | 2209 | Rsl / 1201 |
| F_L13 | `593 1315.22 217.031 10.5217 71 0.53125 8.53913 10.9062 1623.86 0.00301821 19.0312` | 2026-12-21 21:18:26 +0800 | 826 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-21 23:23:50 +08:00

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `784 1280.17 78.5312 10.2414 38 0.59375 8.97813 10.8438 1666.64 0.00385163 15.4688` | 2026-12-21 23:08:27 +0800 | 2238 | Rsl / 1201 |
| F_L13 | `597 1315.26 218.781 10.5221 72 0.53125 8.53885 10.9062 1623.82 0.00301821 19.0312` | 2026-12-21 23:08:47 +0800 | 851 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-22 01:23:45 +08:00

Recorded PIDs and start times come from `job.json` where present. Finished states come from `exitcode.txt`.

Range runs under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `792 1279.93 79.1562 10.2394 37 0.59375 8.9781 10.8438 1666.64 0.00385163 15.4688` | 2026-12-22 01:19:26 +0800 | 2271 | Rsl / 1201 |
| F_L13 | `608 1315.44 223.594 10.5235 84 0.53125 8.53878 10.9062 1632.87 0.00301821 19.0312` | 2026-12-22 01:17:04 +0800 | 856 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-22 03:24:22 +08:00

Range production batch under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `800 1279.65 79.8438 10.2372 36 0.59375 8.97812 10.8438 1675.49 0.00385163 15.4688` | 2026-12-22 02:49:19 +0800 | 2280 | absent |
| F_L13 | `621 1315.55 229.219 10.5244 89 0.53125 8.5386 10.9062 1639.56 0.00301821 19.0312` | 2026-12-22 03:15:41 +0800 | 858 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-22 05:23:40 +08:00

Range production batch under `D:\sim_runs\T094\range`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `800 1302.52 280.625 10.4202 32 0.875 8.13672 11.125 1675.84 0.00324387 27.125` | 2026-12-15 03:21:43 | finished (exit 0) | 37480 | 2026-12-15 02:37:56 |
| F_L12 | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 09:19:52 | finished (exit 134) | unrecorded | unrecorded |
| F_L12_retry | `195 995.065 57.4375 7.96052 32 41.4375 2.7818 7.6875 1327.32 0.00100771 22.4375` | 2026-12-15 10:00:45 | finished (exit 134) | unrecorded | unrecorded |
| X_L10 | `800 1231.19 0.25 9.84956 2 0.25 0.785765 9.75 1696.42 0.00885252 11.25` | 2026-12-15 02:47:01 | finished (exit 0) | 27644 | 2026-12-15 02:37:56 |
| X_L11 | `800 1205.04 1.125 9.64028 5 1.125 1.22557 10.625 1676.85 0.00324958 36.875` | 2026-12-15 03:04:44 | finished (exit 0) | 24148 | 2026-12-15 02:37:56 |
| X_L11_HA1 | `800 1251.14 0.875 10.0091 7 0.875 1.26648 10.625 1676.97 0.00324948 35.625` | 2026-12-15 03:06:17 | finished (exit 0) | 52096 | 2026-12-15 02:37:57 |
| X_L11_HA4 | `800 1204.29 1.125 9.63434 5 1.125 1.22647 10.625 1676.97 0.00324966 37.125` | 2026-12-15 03:10:35 | finished (exit 0) | 15256 | 2026-12-15 02:37:57 |
| X_L11_rg05 | `800 1233.58 1.125 9.86867 12 1.125 1.81584 10.625 1679.48 0.00528055 38.125` | 2026-12-15 03:20:56 | finished (exit 0) | 46792 | 2026-12-15 02:37:57 |
| X_L11_rg2 | `800 1217.68 1.125 9.74146 7 1.125 1.58844 10.625 1677.27 0.00335341 38.125` | 2026-12-15 03:08:40 | finished (exit 0) | 18132 | 2026-12-15 02:37:57 |
| X_L12 | `800 1191.55 81.8125 9.53237 28 0.4375 9.0435 10.6875 1674.19 0.00267396 11.6875` | 2026-12-15 08:45:43 | finished (exit 0) | 23860 | 2026-12-15 02:37:56 |

Original runs under `D:\sim_runs\T094`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 02:03:07 | finished (exit 134) | 16556 | 2026-12-15 01:11:32 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 01:45:36 | finished (exit 139) | 53560 | 2026-12-15 01:11:32 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 02:12:19 | finished (exit 139) | 9204 | 2026-12-15 01:11:32 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 02:13:34 | finished (exit 139) | 49524 | 2026-12-15 01:11:32 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 02:14:06 | finished (exit 134) | 40080 | 2026-12-15 01:11:32 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 02:14:50 | finished (exit 139) | 19188 | 2026-12-15 01:11:32 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 02:02:58 | finished (exit 139) | 46292 | 2026-12-15 01:11:33 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 05:00:00 | finished (exit 139) | 31716 | 2026-12-15 01:11:32 |

Earlier corrected batch under `D:\sim_runs\T094\corrected_eaafe4c3`.

| Run | Final crown.log row | Log modified (UTC+8) | Job state | Recorded PID | Started (UTC+8) |
| --- | --- | --- | --- | ---: | --- |
| F_L11 | `381 1237.39 134.625 9.8991 34 2.125 9.30326 10.125 1543.95 0.00324379 10.625` | 2026-12-15 03:06:19 | finished (exit 134) | 38672 | 2026-12-15 02:15:59 |
| X_L10 | `608 1218.57 0.25 9.74858 2 0.25 0.785337 9.75 1637.84 0.00885251 47.25` | 2026-12-15 02:50:38 | finished (exit 139) | 11808 | 2026-12-15 02:15:59 |
| X_L11 | `420 1225.51 44.375 9.80407 4 1.625 1.16253 10.125 1565.37 0.00324911 78.625` | 2026-12-15 03:17:52 | finished (exit 139) | 43336 | 2026-12-15 02:14:36 |
| X_L11_HA1 | `421 1226.25 64.875 9.81002 5 1.625 1.16956 10.125 1565.34 0.00324906 60.375` | 2026-12-15 03:20:49 | finished (exit 139) | 52144 | 2026-12-15 02:15:59 |
| X_L11_HA4 | `410 1221.16 39.375 9.76931 4 1.625 1.16359 10.125 1561.26 0.00324897 47.625` | 2026-12-15 03:18:35 | finished (exit 134) | 41516 | 2026-12-15 02:15:59 |
| X_L11_rg05 | `365 1200.05 44.375 9.60043 11 1.375 1.80586 9.875 1536.91 0.00527972 52.375` | 2026-12-15 03:19:36 | finished (exit 139) | 46548 | 2026-12-15 02:16:00 |
| X_L11_rg2 | `430 1230.3 35.625 9.8424 8 1.625 1.42297 10.125 1565.95 0.00335295 60.625` | 2026-12-15 03:09:55 | finished (exit 139) | 43104 | 2026-12-15 02:16:00 |
| X_L12 | `238 1099.09 25.9375 8.79271 24 16.0625 2.74732 8.9375 1406.86 0.00267371 23.1875` | 2026-12-15 06:00:35 | finished (exit 139) | 48976 | 2026-12-15 02:15:59 |

Related jobs T094_C2F finished (exit 0), T094_C2X finished (exit 0), T094_render finished (exit 0).

### T095 WSL2 runs

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `800 1279.65 79.8438 10.2372 36 0.59375 8.97812 10.8438 1675.49 0.00385163 15.4688` | 2026-12-22 02:49:19 +0800 | 2280 | absent |
| F_L13 | `632 1315.62 233.969 10.5249 92 0.53125 8.53873 10.9062 1644.31 0.00301821 19.0312` | 2026-12-22 05:17:56 +0800 | 862 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |
