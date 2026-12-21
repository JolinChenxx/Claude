# T095 progress

- WSL2 Ubuntu-24.04 is running with 64 vCPU and about 196 GiB available; kernel `5.10.16.3-microsoft-standard-WSL2`.
- Basilisk tarball SHA-256: `ab82d30e2825e9632580b7870e6be390fab656962a1667ccc0baac27d36261a5`. GCC 13.2.0; qcc-built executable uses `qcc -O2 -Wall -fopenmp crown.c -o crown -lm`. Source SHA-256: `3f0dcbe4cb37c938621216b95c4471de075d189ab77584dad8e67f8636055cf6`.
- WSL-built smoke gates (OMP=1, level 10, 100 ns): A PASS (`max |V_up|=0`, `max |V_fix|=0`); B PASS (`max |V_up|=0`, `V_liq(99 ns)=1284.91`); C PASS (`V_up=300.366`, `M_ej=2.40292`, both equal to reference at recorded precision).
- Sequential F_L11 60 ns scaling completed: OMP 1 = 62.946 s / 57.19 ns/min; 8 = 58.484 s / 61.55 ns/min; 16 = 88.376 s / 40.73 ns/min; 32 = 137.881 s / 26.11 ns/min. Best: 8 threads.
- X_L13 and F_L13 launched at 2026-12-15 20:19:50 +08, OMP=8, `CROWN_FIELDS=2`, maxlevel 13, mode A, 800 ns; PIDs 1201 and 1202. At 20:21:45 both were at 23 ns; linear initial estimate is about 65 minutes remaining, provisional.

## T098 partial launch — 2026-12-16 08:48:52 +08:00 (Asia/Shanghai)

- crown_as5 built successfully from spatter/crown.c with qcc -O2 -Wall -fopenmp -DALPHA_SOLID=1e-5 crown.c -o crown_as5 -lm.
- The existing synthetic smoke-C fixture with crown_as5 reached 100 ns and gave V_up=300.365 um^3 (reference 300.366). The registered production-input L12 gate is still running at 65 ns with no Poisson warnings; it must reach 100 ns to verify the expected V_up≈286.399 um^3 before the as5 members launch.
- Detached default-build members launched OMP=8, CROWN_FIELDS=2, maxlevel 12, 800 ns, mode A, using the same it15 source/melt_history.csv and X drive as X_L13:
  - X_L12_rg05: PID 3201, 
ho_gas=0.5, /home/linuxuser/runs/T095/X_L12_rg05; current row 26 0.392004 0 0.00313603 0 0 0 0.0625 62.9853 9.44331e-05 0.
  - X_L12_rg2: PID 3208, 
ho_gas=2, /home/linuxuser/runs/T095/X_L12_rg2; current row 28 1.29797 0 0.0103837 0 0 0 0.0625 79.6077 0.000195585 0.
- Protected L13 runs remain live and untouched: X row 209 1042.54 23.7812 8.34028 17 12.2812 2.80195 8.59375 1351.05 0.00385139 21.2812 (188 warnings); F row 195 996.342 58.4688 7.97074 37 12.9062 3.53558 7.96875 1327.38 0.00301818 18.7188 (8 warnings).
## T098: all four additional WSL members launched — 2026-12-16 08:58:48 +08:00 (Asia/Shanghai)

- Production-input alpha-solid gate: X drive, L12, OMP=1, t=100 ns; crown_as5 gave V_up=281.465 um^3, 1.72% below the preregistered 286.399 um^3, with 0 u.x Poisson warnings. The synthetic smoke-C fixture also passed its reference check (V_up=300.365 vs 300.366 at 100 ns).
- All four additional members are detached, OMP=8, CROWN_FIELDS=2, L12, t_end=800 ns, mode A, sharing the existing it15 source/melt_history.csv. No L13 job was touched.

| Run | PID | Run directory | Latest crown.log row | u.x Poisson warnings |
|---|---:|---|---|---:|
| X_L13 | 1201 | /home/linuxuser/runs/T095/X_L13 | 210 1045.45 23.9688 8.36364 17 12.4062 2.80196 8.59375 1351.05 0.00385139 21.4062 | 190 |
| F_L13 | 1202 | /home/linuxuser/runs/T095/F_L13 | 195 996.342 58.4688 7.97074 37 12.9062 3.53558 7.96875 1327.38 0.00301818 18.7188 | 8 |
| X_L12_rg05 | 3201 | /home/linuxuser/runs/T095/X_L12_rg05 | 87 249.842 7.0625 1.99873 3 0.6875 1.42173 1.8125 825.113 0.00265065 13.5625 | 0 |
| X_L12_rg2 | 3208 | /home/linuxuser/runs/T095/X_L12_rg2 | 114 356.424 10.9375 2.85139 18 1.5625 2.03924 2.9375 1027.5 0.00288798 13.1875 | 0 |
| X_L12_as5 | 3334 | /home/linuxuser/runs/T095/X_L12_as5 | 10 0 0 0 0 0 0 -0 0 0 0 | 0 |
| F_L12_as5 | 3341 | /home/linuxuser/runs/T095/F_L12_as5 | 9 0 0 0 0 0 0 -0 0 0 0 | 0 |

All six crowns were live at the check; aggregate measured process CPU was about 45/64 core-equivalents.

## T098 progress — 2026-12-16 09:01:57 +08:00

Read-only progress snapshot; all six WSL crowns are still live. Per-process CPU sample sums to about 45.9 core-equivalents out of 64. Warning counts are exact occurrences of `warning: convergence for u.x not reached` in each run's `run.err`.

| Run | PID | Latest crown.log row | Warning count | State |
|---|---:|---|---:|---|
| X_L13 | 1201 | `210 1045.45 23.9688 8.36364 17 12.4062 2.80196 8.59375 1351.05 0.00385139 21.4062` | 190 | running |
| F_L13 | 1202 | `195 996.342 58.4688 7.97074 37 12.9062 3.53558 7.96875 1327.38 0.00301818 18.7188` | 8 | running |
| X_L12_rg05 | 3201 | `91 259.908 7.5625 2.07926 5 0.5625 1.44691 1.9375 865.277 0.00265066 14.1875` | 0 | running |
| X_L12_rg2 | 3208 | `118 387.117 11.5625 3.09694 21 1.9375 2.18751 3.1875 1055.91 0.002888 11.5625` | 0 | running |
| X_L12_as5 | 3334 | `30 3.08519 0.0625 0.0246815 0 0.0625 0 0.1875 128.131 0.000351696 4.9375` | 0 | running |
| F_L12_as5 | 3341 | `30 2.83973 0.0625 0.0227179 0 0.0625 0 0.1875 128.131 0.000373346 4.9375` | 0 | running |

## Snapshot 2026-12-16 09:22:32 +08:00 (Asia/Shanghai)

Read-only WSL snapshot. Warning counts are exact counts of `warning: convergence for u.x not reached` in each `run.err`. Process PID and state are from `ps -eo pid,stat,comm,args`; all six remain present.

| Run | PID | `ps` state | Latest `crown.log` row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | `210 1045.45 23.9688 8.36364 17 12.4062 2.80196 8.59375 1351.05 0.00385139 21.4062` | 2026-12-16 08:54:44 | 191 |
| F_L13 | 1202 | Ssl (running) | `195 996.342 58.4688 7.97074 37 12.9062 3.53558 7.96875 1327.38 0.00301818 18.7188` | 2026-12-16 08:38:35 | 10 |
| X_L12_rg05 | 3201 | Rl (running) | `98 276.42 8.4375 2.21136 10 0.3125 1.91867 2.1875 917.916 0.00265088 11.6875` | 2026-12-16 09:20:17 | 0 |
| X_L12_rg2 | 3208 | Rl (running) | `175 871.302 18.9375 6.97042 17 7.1875 2.39032 8.0625 1275.04 0.00288909 23.6875` | 2026-12-16 09:21:37 | 0 |
| X_L12_as5 | 3334 | Rl (running) | `96 271.744 8.0625 2.17395 7 0.6875 1.78347 2.1875 908.572 0.00247384 12.6875` | 2026-12-16 09:21:38 | 0 |
| F_L12_as5 | 3341 | Rl (running) | `104 384.168 9.5625 3.07334 16 4.0625 1.94818 -0 960.605 0.000977399 13.9375` | 2026-12-16 09:21:39 | 0 |

## Scheduled read-only progress snapshot 2026-12-16 11:22:09 +08:00

Read-only check of all six WSL2 Ubuntu-24.04 runs. Warning counts are exact occurrences of warning: convergence for u.x not reached in 
un.err. Log timestamps are local time (+08:00). Process states and PIDs come from WSL ps.

| Run | PID | ps state | Current final crown.log row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | 212 1051.12 24.2188 8.40897 17 12.6562 2.80199 8.65625 1364.26 0.0038514 21.5938 | 2026-12-16 10:29:10 | 213 |
| F_L13 | 1202 | Rsl (running) | 197 1005.54 59.6562 8.04431 38 13.2188 3.56135 8.03125 1339.86 0.00301818 18.7188 | 2026-12-16 11:20:57 | 23 |
| X_L12_rg05 | 3201 | Rl (running) | 198 993.803 20.6875 7.95043 21 10.1875 2.90764 8.4375 1340.44 0.00265237 24.1875 | 2026-12-16 11:17:11 | 0 |
| X_L12_rg2 | 3208 | Rl (running) | 684 1263.41 64.4375 10.1073 33 0.5625 8.71997 10.6875 1649.73 0.00288962 15.0625 | 2026-12-16 11:20:50 | 0 |
| X_L12_as5 | 3334 | Rl (running) | 225 1073.28 23.0625 8.58624 17 13.3125 2.6489 8.8125 1380.58 0.00249363 24.9375 | 2026-12-16 11:19:05 | 0 |
| F_L12_as5 | 3341 | Rl (running) | 274 1181.02 93.3125 9.44815 30 22.4375 5.72267 9.9375 1446.89 0.000982604 18.6875 | 2026-12-16 11:19:40 | 0 |

No run directories or simulation processes were modified.
## T098 completion update — 2026-12-16 12:10:20 +08:00 (Asia/Shanghai)

- X_L12_rg2 (PID 3208, `/home/linuxuser/runs/T095/X_L12_rg2`) exited successfully. Detached-run metadata `run.out` reports `finished at 800 ns, V_fix 0.00288965 um^3`; `run.err` contains 0 exact occurrences of `warning: convergence for u.x not reached`. Final `crown.log` row: `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875`.
- Copied only `crown.log`, `facets_*.dat`, and `pieces_*.dat` to `results/T095/X_L12_rg2/`. SHA-256 verification passed for every copied file against the WSL source.
- Render command: `python scripts/spatter_render.py --vof results/T095/X_L12_rg2 --label "X_L12_rg2 (0.125 um)" --tag X_L12_rg2 --out results/T095/figs`. It generated `F1_morphology.png` and `F1b_crater_zoom.png`, then failed in `f2b` because `results/T095/X_L12_rg2/fields_near_0110.bin` is absent. The requested copy set excludes fields files, so no fields were copied.
- Metrics command: `python scripts/spatter_metrics.py 'X_L12_rg2 0.125=results/T095/X_L12_rg2/crown.log'`. Output: digitised Fig. 4e1 OLS 130–440 ns = 293.3 m/s; X_L12_rg2 rise = 84.7 m/s, RMSE = 55.3 um, plateau slope = 104.1 m/s, plateau residual = -105.7 um, log end = 772 ns (experiment clock).

## Scheduled read-only progress snapshot 2026-12-16 13:21:24 +08:00

Read-only WSL2 Ubuntu-24.04 snapshot. Warning counts are exact occurrences of `warning: convergence for u.x not reached` in each run's `run.err`. Process state and PID are from `ps`.

| Run | PID | ps state | Current final `crown.log` row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | `215 1059.21 24.5938 8.47369 17 13.0312 2.80208 8.65625 1364.27 0.0038514 21.9062` | 2026-12-16 12:50:17 | 240 |
| F_L13 | 1202 | Rsl (running) | `199 1014.55 60.8438 8.11642 39 13.5312 3.57055 8.09375 1339.85 0.00301818 18.7812` | 2026-12-16 12:51:08 | 23 |
| X_L12_rg05 | 3201 | Rl (running) | `230 1083.82 24.3125 8.67057 21 14.9375 2.90885 8.8125 1390.93 0.00265241 22.8125` | 2026-12-16 13:18:26 | 1 |
| X_L12_rg2 | 3208 | absent (finished) | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 | 0 |
| X_L12_as5 | 3334 | Rl (running) | `271 1143.72 27.6875 9.14975 21 15.8125 4.18305 9.3125 1443.13 0.00249399 25.0625` | 2026-12-16 13:19:17 | 0 |
| F_L12_as5 | 3341 | Rl (running) | `477 1311.81 169.562 10.4945 72 3.0625 9.01987 10.9375 1588.76 0.000983294 18.9375` | 2026-12-16 13:20:32 | 1 |

No simulation or run directory was modified.

## Scheduled read-only progress snapshot 2026-12-16 15:21:37 +08:00

Read-only check of all six WSL2 Ubuntu-24.04 runs. Warning counts are exact occurrences of warning: convergence for u.x not reached in each run's run.err. Log timestamps are local time (+08:00). PID and process state are from WSL ps. X_L12_rg2 has exited and is absent from ps; the others remain present. No simulation or run directory was changed.

| Run | PID | ps state | Current final crown.log row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | 219 1069.3 25.1562 8.5544 17 13.5312 2.80217 8.71875 1381.78 0.00385141 22.3438 | 2026-12-16 14:57:06 | 255 |
| F_L13 | 1202 | Rsl (running) | 202 1027.57 62.5938 8.22057 37 14.0312 3.56501 8.21875 1344.19 0.00301818 18.7812 | 2026-12-16 14:52:57 | 24 |
| X_L12_rg05 | 3201 | Rl (running) | 251 1119.76 26.6875 8.9581 25 13.6875 4.03737 9.0625 1422.51 0.00265279 22.8125 | 2026-12-16 15:17:49 | 2 |
| X_L12_rg2 | none | absent (finished) | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 | 0 |
| X_L12_as5 | 3334 | Rl (running) | 313 1180 31.4375 9.43997 25 8.4375 7.27634 9.6875 1494.69 0.0024941 25.0625 | 2026-12-16 15:19:03 | 0 |
| F_L12_as5 | 3341 | Rl (running) | 782 1313.85 279.062 10.5108 67 0.0625 9.61761 11.0625 1666.5 0.000983626 19.0625 | 2026-12-16 15:19:21 | 2 |

## T098 completion update — 2026-12-16 16:10 +08:00

- F_L12_as5 (PID 3341, `/home/linuxuser/runs/T095/F_L12_as5`) is absent from WSL `ps`. Its `run.err` ends with `finished at 800 ns, V_fix 0.000983831 um^3`, and its final `crown.log` row is `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625`. Exact warning count for `warning: convergence for u.x not reached` in `run.err`: 2. Retained detached-run files do not include a numeric process exit code.
- Copied only `crown.log`, `facets_*.dat`, and `pieces_*.dat` to `results/T095/F_L12_as5/`. Byte comparisons passed for every copied file.
- Render command, run with the activated `D:\sim_tools\envs\lipsim` environment and all msys64 PATH entries removed: `python scripts/spatter_render.py --vof results/T095/F_L12_as5 --label "F_L12_as5 (0.125 um)" --tag F_L12_as5 --out results/T095/figs`. It wrote `F1_morphology.png` and `F1b_crater_zoom.png`, then failed in `f2b` with `FileNotFoundError: results\\T095\\F_L12_as5\\fields_near_0110.bin`. No fields files were copied.
- Metrics command: `python scripts/spatter_metrics.py "F_L12_as5 0.125=results/T095/F_L12_as5/crown.log"`. Output: digitised Fig. 4e1 OLS 130–440 ns = 293.3 m/s; F_L12_as5 rise = 399.1 m/s, RMSE = 36.2 um, plateau slope = 366.6 m/s, plateau residual = +51.3 um, log end = 772 ns (experiment clock).
- X_L12_rg05 (PID 3201) and X_L12_as5 (PID 3334) remain live. X_L12_rg2 (PID 3208) remains absent and its completed result was recorded earlier. F_L12_as5 is terminal; T098 remains in progress.

## T098 completion update — 2026-12-16 17:17 +08:00

- X_L12_as5 (PID 3334, `/home/linuxuser/runs/T095/X_L12_as5`) is absent from WSL `ps`. Its detached output `run.err` ends with `finished at 800 ns, V_fix 0.00249448 um^3`; the final `crown.log` row is `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625`. Exact warning count for `warning: convergence for u.x not reached` in `run.err`: 0. The retained detached-run files do not record a numeric process exit code.
- Copied only `crown.log`, `facets_*.dat`, and `pieces_*.dat` into `results/T095/X_L12_as5/`. All 163 copied files passed SHA-256 comparison against their WSL sources. Total copied size: 1,963,992 bytes.
- Render command, run with the activated `D:\sim_tools\envs\lipsim` environment after removing all msys64 PATH entries: `python scripts/spatter_render.py --vof results/T095/X_L12_as5 --label "X_L12_as5 (0.125 um)" --tag X_L12_as5 --out results/T095/figs`. It created `F1_morphology.png` and `F1b_crater_zoom.png`, then exited 1 with `FileNotFoundError: results\\T095\\X_L12_as5\\fields_near_0110.bin` in `f2b`. No fields files were copied.
- Metrics command, in the same activated and PATH-cleaned environment: `python scripts/spatter_metrics.py "X_L12_as5 0.125=results/T095/X_L12_as5/crown.log"`. Results: digitised Fig. 4e1 OLS 130-440 ns = 293.3 m/s; X_L12_as5 rise = 88.8 m/s, RMSE = 55.2 um, plateau slope = 117.3 m/s, plateau residual = -102.8 um, log end = 772 ns (experiment clock). Full stdout is saved in `results/T095/X_L12_as5/metrics.txt`.
- X_L12_rg05 (PID 3201) remains live. At 17:17 +08:00 its latest row is `298 1168.71 31.3125 9.34967 25 18.1875 4.03862 9.5625 1479.9 0.00265305 22.8125`; exact warning count is 71. X_L12_rg2 and F_L12_as5 are terminal and already recorded above. T098 remains in progress.

## Scheduled read-only progress snapshot 2026-12-16 17:22:58 +08:00

Read-only snapshot of all six WSL2 Ubuntu-24.04 runs. Warning counts are exact occurrences of warning: convergence for u.x not reached in each run.err. Log timestamps are local time (+08:00); PID and state come from ps -eo pid,stat,comm,args. X_L13, F_L13, and X_L12_rg05 remain present in ps; the other three are absent.

| Run | PID | ps state | Current final crown.log row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | 230 1093.43 26.5938 8.7474 17 14.7188 2.80241 8.84375 1389.07 0.00385142 23.5312 | 2026-12-16 17:13:42 | 320 |
| F_L13 | 1202 | Rsl (running) | 211 1062.39 67.7812 8.49915 44 12.9062 4.07626 7.71875 1363.51 0.00301818 18.7812 | 2026-12-16 17:19:11 | 38 |
| X_L12_rg05 | 3201 | Rl (running) | 300 1170.28 31.5625 9.36223 25 18.4375 4.03875 9.5625 1479.91 0.00265305 22.8125 | 2026-12-16 17:21:58 | 74 |
| X_L12_rg2 | none | absent (finished) | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 | 0 |
| X_L12_as5 | none | absent (finished) | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 | 0 |
| F_L12_as5 | none | absent (finished) | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 | 2 |

No simulation, process, or run directory was changed.


## T098 completion update - 2026-12-17 03:49 +08:00

- X_L12_rg05 (PID 3201, `/home/linuxuser/runs/T095/X_L12_rg05`) is absent from WSL `ps`. Detached `run.out` ends with `# Quadtree, 8085 steps, 540928 CPU, 6.833e+04 real, 5.86e+03 points.step/s, 41 var`, and final `crown.log` row is `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875`. Exact count of `warning: convergence for u.x not reached` in `run.err`: 104. The retained detached-run metadata has no numeric exit-code field.
- Copied only `crown.log`, `facets_*.dat`, and `pieces_*.dat` to `results/T095/X_L12_rg05/`. Every copied file passed byte comparison against its WSL source. `crown.log` SHA-256 on source and copy: `eac165e1623a1f640974ae8171e0f5c559f77743edc87f96b9b1e9c4f1e479f5`.
- Render command, using `D:\sim_tools\envs\lipsim\python.exe` with msys64 entries removed from PATH: `D:\sim_tools\envs\lipsim\python.exe scripts/spatter_render.py --vof results/T095/X_L12_rg05 --label "X_L12_rg05 (0.125 um)" --tag X_L12_rg05 --out results/T095/figs`. It generated the morphology and crater-zoom figures, then exited 1 at `f2b` because `results\T095\X_L12_rg05\fields_near_0110.bin` is absent. No fields were copied.
- Metrics command, in the same environment: `D:\sim_tools\envs\lipsim\python.exe scripts/spatter_metrics.py 'X_L12_rg05 0.125=results/T095/X_L12_rg05/crown.log'`. Results: digitised Fig. 4e1 OLS 130-440 ns = 293.3 m/s; rise = 95.5 m/s; RMSE = 52.6 um; plateau slope = 151.4 m/s; plateau residual = -96.1 um; log end = 772 ns (experiment clock). Full stdout is saved in `results/T095/X_L12_rg05/metrics.txt`.
- All four T098 members are terminal and reported. X_L12_rg2 completed at 800 ns with 0 warnings; X_L12_as5 completed at 800 ns with 0 warnings; F_L12_as5 completed at 800 ns with 2 warnings. Their completion rows, outputs, metrics, and render failures are recorded in earlier T098 updates above. No L13 run was accessed or changed.


## Scheduled read-only progress snapshot - 2026-12-17 03:57:27 +08:00

Read-only snapshot of all six requested WSL2 Ubuntu-24.04 runs. Warning counts are exact occurrences of warning: convergence for u.x not reached in each run.err. PID and process state are from WSL ps. Log timestamps are local time (+08:00).

| Run | PID | ps state | Current final crown.log row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | 290 1169.66 34.2812 9.35728 18 18.2812 5.06677 9.46875 1475.32 0.0038515 23.6562 | 2026-12-17 03:53:16 | 702 |
| F_L13 | 1202 | Rsl (running) | 255 1161.19 90.7812 9.28954 48 9.34375 6.45556 9.71875 1431.53 0.00301818 18.9062 | 2026-12-17 03:42:53 | 165 |
| X_L12_rg05 | none | absent (finished) | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 | 104 |
| X_L12_rg2 | none | absent (finished) | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 | 0 |
| X_L12_as5 | none | absent (finished) | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 | 0 |
| F_L12_as5 | none | absent (finished) | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 | 2 |

No simulation, process, or run directory was changed.



## T103 mode-C launch ? 2026-12-17 04:02 +08:00

- Built `/home/linuxuser/src/T095/crown_mc` from `spatter/crown.c` with `/home/linuxuser/basilisk/src/qcc -O2 -Wall -fopenmp`; source SHA-256 `ce34aeabef575879c2a6a6fdddb687991d890d9171b7584e0787a7335b758033`.
- Mode-C gas table: `/mnt/d/sim_tools/T095/gas_it15.bin`, SHA-256 `99987255a482038fdf5d68e7c91150d8e070a0deadb834a5f25eb2c047d0ed78`. Inputs: T100 window SHA-256 `ac3bfa016b1c8b478b0b984befa1acb89ca1e8bfd133a870fcedd272a771dfb5`; crater SHA-256 `047c9731eaf750ea9274e81ee5c4875579234154e30fe4b49cad3bc2ebed957f`.
- Launched detached with OMP_NUM_THREADS=8, CROWN_FIELDS=2, CROWN_POOLGEOM=2, CROWN_GAS and CROWN_CRATER set. Both use the existing L13 drive and it15 melt history.

| Run | PID | Run directory | Latest crown.log row | Latest modeC.log row | u.x warning count |
|---|---:|---|---|---|---:|
| X_L13_mC | 6980 | `/home/linuxuser/runs/T095/X_L13_mC` | `22 0.00182654 0 1.46123e-05 0 0 0 0.03125 26.8738 1.40262e-06 0` | `21.9000 0.3735 0 0 -1 0 -1 10.4746 0` | 0 |
| F_L13_mC | 6982 | `/home/linuxuser/runs/T095/F_L13_mC` | `21 0.00019103 0 1.52824e-06 0 0 0 0.03125 17.8532 1.12413e-06 0` | `20.9333 0.359773 0 0 -1 0 -1 5.99805 0` | 0 |

Both modeC.log files contain rows; neither run.err contains a `load_gas` error. The pre-existing X_L13 and F_L13 were not touched.

## Scheduled read-only progress snapshot - 2026-12-17 05:21:56 +08:00

Read-only snapshot of all six requested WSL2 Ubuntu-24.04 runs. Warning counts are exact occurrences of warning: convergence for u.x not reached in each run.err. PID and process state are from WSL ps. Log timestamps are local time (+08:00). The separate mode-C runs X_L13_mC and F_L13_mC (PIDs 6980 and 6982) are not members of this requested set.

| Run | PID | ps state | Current final crown.log row | Log timestamp (+08:00) | Warning count |
|---|---:|---|---|---|---:|
| X_L13 | 1201 | Rsl (running) | 296 1174.49 35.0312 9.3959 18 18.7812 5.06689 9.53125 1476.71 0.00385151 24.0938 | 2026-12-17 05:09:52 | 746 |
| F_L13 | 1202 | Rsl (running) | 259 1164.99 92.7188 9.31993 47 9.65625 6.46126 9.78125 1438.5 0.00301818 18.9062 | 2026-12-17 04:59:40 | 188 |
| X_L12_rg05 | none | absent (finished) | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 | 104 |
| X_L12_rg2 | none | absent (finished) | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 | 0 |
| X_L12_as5 | none | absent (finished) | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 | 0 |
| F_L12_as5 | none | absent (finished) | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 | 2 |

No simulation, process, or run directory was changed.

## T098 final verification — 2026-12-17 06:12 +08:00

All four additional L12 members are absent from WSL ps, and each run.out contains the normal completion line at 800 ns. Detached-run files retain the launch PID and stdout/stderr but no numeric exit-code record, so numeric exit codes cannot be independently confirmed. No retry was made.

| Run | Final crown.log row | Exact u.x warning count | run.out summary |
|---|---|---:|---|
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 104 | 8085 steps, 540928 CPU, 6.833e+04 real, 5.86e+03 points.step/s |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 0 | 8055 steps, 81854.2 CPU, 1.089e+04 real, 3.76e+04 points.step/s |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 0 | 8159 steps, 206946 CPU, 2.66e+04 real, 1.52e+04 points.step/s |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2 | 8395 steps, 189233 CPU, 2.456e+04 real, 2.06e+04 points.step/s |

Existing copies of crown.log, facets_*.dat, and pieces_*.dat for all four were retained. Earlier T098 progress entries document byte/hash verification. No fields were copied. Existing renders produced both PNGs per member and failed at the later f2b panel because fields_near_0110.bin is absent. Metrics were run for all four members. The two missing metrics output files were generated in this pass with D:\sim_tools\envs\lipsim\python.exe after prepending that environment's directories and removing all msys64 PATH entries.

Metrics command for X_L12_rg2: D:\sim_tools\envs\lipsim\python.exe scripts/spatter_metrics.py "X_L12_rg2 0.125=results/T095/X_L12_rg2/crown.log". Results: digitised Fig. 4e1 OLS 130-440 ns 293.3 m/s; rise 84.7 m/s; RMSE 55.3 um; plateau slope 104.1 m/s; plateau residual -105.7 um; log end 772 ns.

Metrics command for F_L12_as5: D:\sim_tools\envs\lipsim\python.exe scripts/spatter_metrics.py "F_L12_as5 0.125=results/T095/F_L12_as5/crown.log". Results: digitised Fig. 4e1 OLS 130-440 ns 293.3 m/s; rise 399.1 m/s; RMSE 36.2 um; plateau slope 366.6 m/s; plateau residual +51.3 um; log end 772 ns.

## T103 progress ? 2026-12-17 06:15 +08:00

Read-only two-hourly check. All four L13 processes remain present in WSL. Existing X_L13 (PID 1201) and F_L13 (PID 1202) remain untouched. Warning counts are occurrences of `warning: convergence for u.x not reached` in each run.err.

| Run | PID | Latest crown.log row | Latest modeC.log row | u.x warnings | State |
|---|---:|---|---|---:|---|
| X_L13_mC | 6980 | `84 254.235 10.4688 2.03388 4 0.34375 1.42463 1.78125 800.92 0.00247381 14.0938` | `83.9412 2.78835 449.984 1.01101 0.00224676 0 0 68.7513 0.250329` | 0 | running |
| F_L13_mC | 6982 | `79 258.7 10.5312 2.0696 1 9.21875 0.0686061 1.03125 756.819 0.00526761 15.9688` | `78.9505 2.63452 448.405 9.23895 0.020604 0 0 56.6267 0.25` | 0 | running |

Both jobs continue with mode-C log rows. The required partial snapshot remains scheduled for 2026-12-18 08:00 +08:00.

## Snapshot 2026-12-17 07:20:32 +08:00

Read-only WSL2 inspection of all six requested T095 runs. Warning counts are exact line counts in each un.err matching warning: convergence for u.x not reached. Process state/PID comes from WSL ps; no process was present for completed L12 runs.

| Run | Final crown.log row | Log timestamp | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 304 1180.56 36.0312 9.44446 18 19.5312 5.06717 9.59375 1492.38 0.00385152 24.5938 | 2026-12-17 07:12:32 +08:00 | 814 | Rsl / 1201 |
| F_L13 | 264 1170.09 95.0938 9.36076 49 10.0312 6.46518 9.84375 1438.49 0.0030182 18.9062 | 2026-12-17 07:04:25 +08:00 | 228 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +08:00 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +08:00 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +08:00 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +08:00 | 2 | absent |
## Scheduled read-only progress snapshot - 2026-12-17 09:21:47 +08:00

Read-only snapshot of all six requested WSL2 Ubuntu-24.04 runs. Warning counts are exact matching lines in run.err. PID and process state are from WSL ps -p. Log timestamps are local time (+08:00). X_L13 (PID 1201) and F_L13 (PID 1202) remain present; the four L12 processes are absent. Separate mode-C PIDs 6980 and 6982 are present but are not in this requested set.

| Run | Final crown.log row | Log timestamp | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 312 1186.22 37.0312 9.48976 19 20.2812 5.06736 9.65625 1494.48 0.00385153 25.0938 | 2026-12-17 09:12:05 +08:00 | 874 | Rsl / 1201 |
| F_L13 | 270 1177.57 97.8438 9.42055 50 10.4688 6.46506 9.90625 1438.59 0.00301821 18.9062 | 2026-12-17 09:12:48 +08:00 | 262 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +08:00 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +08:00 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +08:00 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +08:00 | 2 | absent |

No simulation, process, or run directory was changed.


## Scheduled read-only progress snapshot - 2026-12-17 11:22:00 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 319 1190.85 37.8438 9.52682 19 20.9062 5.06747 9.71875 1496.32 0.00385154 25.5312 | 2026-12-17 11:08:07 +0800 | 942 | Rsl / 1201 |
| F_L13 | 275 1182.55 100.156 9.46037 50 10.8438 6.46499 9.90625 1451.37 0.00301821 18.9062 | 2026-12-17 11:11:25 +0800 | 299 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-17 13:21:20 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 327 1195.84 38.8438 9.56673 19 21.6562 5.06765 9.78125 1500.8 0.00385156 26.0312 | 2026-12-17 13:09:54 +0800 | 1003 | Rsl / 1201 |
| F_L13 | 281 1188.1 102.781 9.50477 50 11.3438 6.44429 9.96875 1458.39 0.00301821 19.1562 | 2026-12-17 13:10:26 +0800 | 308 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-17 15:21:01 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 335 1200.54 39.7812 9.60434 20 1.71875 8.92854 9.84375 1514.02 0.00385158 13.1562 | 2026-12-17 15:05:22 +0800 | 1068 | Rsl / 1201 |
| F_L13 | 287 1195.4 105.406 9.56318 49 11.8438 6.44022 10.0312 1466.35 0.00301821 19.6562 | 2026-12-17 15:00:41 +0800 | 324 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-17 17:21:43 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 343 1204.98 40.7812 9.63984 24 1.03125 8.97187 9.84375 1521.93 0.00385159 12.9062 | 2026-12-17 17:13:29 +0800 | 1127 | Rsl / 1201 |
| F_L13 | 293 1200.17 107.969 9.60138 49 12.2812 6.44012 10.0312 1475.55 0.00301821 20.1562 | 2026-12-17 17:07:18 +0800 | 344 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-17 19:21:21 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 350 1208.68 41.5938 9.66947 28 0.78125 8.9724 9.90625 1525.1 0.0038516 12.9688 | 2026-12-17 19:04:48 +0800 | 1173 | Rsl / 1201 |
| F_L13 | 297 1201.95 109.656 9.61561 50 12.5938 6.44007 10.0938 1480.43 0.00301821 20.4688 | 2026-12-17 19:02:24 +0800 | 394 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-17 21:21:23 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 357 1212.22 42.4062 9.69777 29 0.46875 8.97291 9.96875 1529.56 0.00385161 13.0938 | 2026-12-17 21:16:56 +0800 | 1196 | Rsl / 1201 |
| F_L13 | 300 1203.36 110.906 9.62688 50 12.7812 6.44 10.0938 1480.42 0.00301821 20.7188 | 2026-12-17 21:18:56 +0800 | 437 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-17 23:21:05 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 362 1214.64 42.9688 9.71711 29 0.34375 8.97312 9.96875 1529.58 0.00385161 13.4062 | 2026-12-17 23:06:37 +0800 | 1222 | Rsl / 1201 |
| F_L13 | 302 1204.85 111.719 9.63877 49 12.9688 6.44001 10.0938 1480.42 0.00301821 20.8438 | 2026-12-17 23:09:12 +0800 | 471 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 01:21:37 +08:00

WSL2 Ubuntu-24.04. Counts are matching run.err lines containing `warning: convergence for u.x not reached`. Process states and PIDs are from WSL ps, matched by working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 368 1217.44 43.6562 9.73952 30 0.34375 8.97327 10.0312 1529.61 0.00385161 13.6562 | 2026-12-18 01:06:18 +0800 | 1249 | Rsl / 1201 |
| F_L13 | 305 1207.56 112.906 9.66047 51 13.2188 6.43988 10.0938 1493.19 0.00301821 21.0312 | 2026-12-18 01:19:50 +0800 | 508 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 03:21:34 +08:00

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

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 417 1236.71 49.0938 9.8937 32 0.40625 8.97479 10.2188 1564.82 0.00385162 14.1562 | 2026-12-18 13:00:22 +0800 | 1352 | Rsl / 1201 |
| F_L13 | 331 1231.15 123.031 9.84919 57 0.46875 8.53186 10.2812 1506.9 0.00301821 18.9688 | 2026-12-18 13:21:59 +0800 | 581 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 15:22:09 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 425 1239.3 49.9688 9.91438 34 0.40625 8.97492 10.2812 1566.82 0.00385162 14.1562 | 2026-12-18 15:20:49 +0800 | 1381 | Rsl / 1201 |
| F_L13 | 337 1235.55 125.219 9.88441 66 0.53125 8.53179 10.2812 1512.55 0.00301821 18.9688 | 2026-12-18 15:17:00 +0800 | 589 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 17:22:23 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 434 1242.02 50.9062 9.93619 34 0.40625 8.9751 10.2812 1566.85 0.00385162 14.2188 | 2026-12-18 17:11:47 +0800 | 1395 | Rsl / 1201 |
| F_L13 | 343 1239.74 127.344 9.91794 72 0.53125 8.53151 10.3438 1520.36 0.00301821 18.9688 | 2026-12-18 17:12:14 +0800 | 591 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 19:21:54 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 447 1245.64 52.2188 9.96508 33 0.40625 8.97519 10.3438 1579.7 0.00385162 14.2188 | 2026-12-18 19:11:54 +0800 | 1410 | Rsl / 1201 |
| F_L13 | 350 1244.52 129.781 9.95618 79 0.53125 8.53117 10.4062 1523.41 0.00301821 18.9688 | 2026-12-18 19:06:08 +0800 | 593 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 21:22:25 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 456 1247.94 53.0938 9.98352 33 0.46875 8.97527 10.3438 1580.27 0.00385162 14.2812 | 2026-12-18 21:13:56 +0800 | 1432 | Rsl / 1201 |
| F_L13 | 357 1249.26 132.219 9.99411 76 0.53125 8.53084 10.4062 1527.77 0.00301821 18.9688 | 2026-12-18 21:20:47 +0800 | 598 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-18 23:22:21 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 466 1250.33 54.0938 10.0026 33 0.46875 8.97553 10.4062 1583.13 0.00385162 14.2812 | 2026-12-18 23:12:05 +0800 | 1451 | Rsl / 1201 |
| F_L13 | 363 1253.52 134.219 10.0282 76 0.46875 8.53077 10.4062 1527.76 0.00301821 18.9688 | 2026-12-18 23:15:24 +0800 | 601 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-19 01:25:07 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 474 1252.1 54.8438 10.0168 33 0.46875 8.97569 10.4062 1588.88 0.00385162 14.3438 | 2026-12-19 01:14:32 +0800 | 1463 | Rsl / 1201 |
| F_L13 | 368 1257.25 135.906 10.058 74 0.46875 8.53065 10.3438 1527.75 0.00301821 18.9688 | 2026-12-19 01:19:25 +0800 | 604 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |



## Scheduled read-only progress snapshot - 2026-12-19 07:22:37 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 501 1257.4 57.2812 10.0592 33 0.46875 8.97623 10.4688 1602.64 0.00385162 14.4688 | 2026-12-19 07:19:23 +0800 | 1530 | Rsl / 1201 |
| F_L13 | 387 1271.39 142.219 10.1712 75 0.53125 8.53054 10.2812 1550.8 0.00301821 19.0312 | 2026-12-19 07:12:37 +0800 | 613 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |


## Scheduled read-only progress snapshot - 2026-12-19 09:22:06 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 508 1258.62 57.9062 10.0689 33 0.46875 8.97632 10.4688 1610.59 0.00385162 14.5312 | 2026-12-19 09:10:29 +0800 | 1557 | Rsl / 1201 |
| F_L13 | 393 1275.43 144.719 10.2035 74 0.53125 8.52434 10.2812 1555.39 0.00301821 19.0312 | 2026-12-19 09:10:12 +0800 | 617 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 11:22:06 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 517 1260.1 58.6562 10.0808 33 0.46875 8.97633 10.5312 1610.6 0.00385162 14.5312 | 2026-12-19 11:14:25 +0800 | 1574 | Rsl / 1201 |
| F_L13 | 400 1279.81 147.406 10.2385 74 0.53125 8.52431 10.2812 1555.38 0.00301821 19.0312 | 2026-12-19 11:06:40 +0800 | 620 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 13:23:08 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 525 1261.36 59.3438 10.0909 33 0.46875 8.97651 10.5312 1613.14 0.00385162 14.5938 | 2026-12-19 13:03:21 +0800 | 1590 | Rsl / 1201 |
| F_L13 | 406 1283.24 149.594 10.2659 75 0.53125 8.52424 10.2812 1555.38 0.00301821 19.0312 | 2026-12-19 13:02:12 +0800 | 624 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 15:23:10 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 533 1262.56 60.0312 10.1005 33 0.46875 8.97656 10.5312 1620.01 0.00385162 14.5938 | 2026-12-19 15:18:02 +0800 | 1607 | Rsl / 1201 |
| F_L13 | 413 1286.89 152.219 10.2951 75 0.53125 8.52414 10.3438 1555.65 0.00301821 19.0312 | 2026-12-19 15:15:17 +0800 | 626 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 17:22:52 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 542 1263.88 60.7188 10.111 33 0.46875 8.97665 10.5938 1620.02 0.00385162 14.6562 | 2026-12-19 17:12:22 +0800 | 1626 | Rsl / 1201 |
| F_L13 | 418 1289.26 154.156 10.3141 74 0.53125 8.52401 10.3438 1562.71 0.00301821 19.0312 | 2026-12-19 17:16:40 +0800 | 635 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 19:22:28 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 550 1265.04 61.2812 10.1203 33 0.46875 8.97675 10.5938 1624.58 0.00385162 14.7188 | 2026-12-19 19:18:12 +0800 | 1645 | Rsl / 1201 |
| F_L13 | 424 1291.9 156.344 10.3352 73 0.53125 8.52389 10.3438 1564.68 0.00301821 19.0312 | 2026-12-19 19:14:10 +0800 | 639 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 21:23:32 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 558 1266.2 61.9062 10.1296 33 0.53125 8.97681 10.5938 1624.6 0.00385162 14.7188 | 2026-12-19 21:20:33 +0800 | 1664 | Rsl / 1201 |
| F_L13 | 430 1294.3 158.531 10.3544 71 0.53125 8.52366 10.3438 1564.65 0.00301821 19.0312 | 2026-12-19 21:21:13 +0800 | 642 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-19 23:23:10 +08:00

WSL2 Ubuntu-24.04. Warning counts are exact counts of `run.err` lines containing `warning: convergence for u.x not reached`. Process states and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
|---|---|---|---:|---|
| X_L13 | 564 1267.07 62.3438 10.1366 33 0.53125 8.97684 10.5938 1624.74 0.00385162 14.7812 | 2026-12-19 23:07:06 +0800 | 1702 | Rsl / 1201 |
| F_L13 | 435 1296.13 160.344 10.3691 72 0.46875 8.54638 10.3438 1568.5 0.00301821 19.0312 | 2026-12-19 23:05:15 +0800 | 648 | Rsl / 1202 |
| X_L12_rg05 | 800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875 | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | 800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875 | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | 800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625 | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | 800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625 | 2026-12-16 15:46:28 +0800 | 2 | absent |

## Scheduled read-only progress snapshot - 2026-12-20 01:22:45 +08:00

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

WSL2 Ubuntu-24.04. Warning counts are matching lines in `run.err` for `warning: convergence for u.x not reached`. States and PIDs come from WSL `ps`, matched by run working directory.

| Run | Final crown.log row | Log modified (UTC+8) | u.x warning lines | Process state / PID |
| --- | --- | --- | ---: | --- |
| X_L13 | `800 1279.65 79.8438 10.2372 36 0.59375 8.97812 10.8438 1675.49 0.00385163 15.4688` | 2026-12-22 02:49:19 +0800 | 2280 | absent |
| F_L13 | `632 1315.62 233.969 10.5249 92 0.53125 8.53873 10.9062 1644.31 0.00301821 19.0312` | 2026-12-22 05:17:56 +0800 | 862 | Rsl / 1202 |
| X_L12_rg05 | `800 1198.31 89.9375 9.5865 34 0.3125 8.24002 10.6875 1674.92 0.00265316 18.6875` | 2026-12-17 03:46:00 +0800 | 104 | absent |
| X_L12_rg2 | `800 1256.19 76.4375 10.0495 32 0.5625 8.72013 10.6875 1674.84 0.00288965 15.1875` | 2026-12-16 11:48:42 +0800 | 0 | absent |
| X_L12_as5 | `800 1210.85 81.5625 9.68683 30 0.3125 8.40932 10.6875 1675.24 0.00249448 25.0625` | 2026-12-16 16:20:25 +0800 | 0 | absent |
| F_L12_as5 | `800 1313.84 284.938 10.5107 66 0.0625 9.61722 11.0625 1675.27 0.000983831 19.0625` | 2026-12-16 15:46:28 +0800 | 2 | absent |
