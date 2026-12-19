
### 2026-12-18T20:09:25+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.465340e+000 ns | running, step 0 | ! lip vmax: step 0 [i,j=-1,-1] |v|=0.000e+000 m/s vr=0.000e+000 vz=0.000e+000 rho=0.000e+000 T=0.000e+000
- dryX_mC_G | t 0.000000e+000 ns | running, step 0 | ! lip vmax: step 0 [i,j=-1,-1] |v|=0.000e+000 m/s vr=0.000e+000 vz=0.000e+000 rho=0.000e+000 T=0.000e+000
- dryF_pc_G | t 0.000000e+000 ns | running, step 0 | ! lip vmax: step 0 [i,j=-1,-1] |v|=0.000e+000 m/s vr=0.000e+000 vz=0.000e+000 rho=0.000e+000 T=0.000e+000
- dryX_pc_G | t pending ns | queued

X_restart passed step 47045: False. Last reported per-rank counters follow.



F_restart passed 45.13 ns: False. Last reported per-rank counters follow.



### 2026-12-18T21:05:48+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | exit 1, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 3.999846e+001 ns | running, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [779169, 357722, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=2.998e-112 m/s vr=-2.998e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 3.899922e+001 ns | running, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [758323, 358075, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=2.428e-112 m/s vr=-2.428e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | exit 1, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-18 21:05 +08:00 operator reprioritisation

- ctrlG (MPI PID 73256) stopped at 21:05:32.93. Last budget t = 39.99989 ns. The later rank-0 step 10000 log shows t = 40.310 ns.
- dryX_pc_G (MPI PID 25520) stopped at 21:05:34.33. Last budget t = 39.49934 ns.
- Both output trees were retained. Exit 1 in the launcher records follows the requested termination.
- Neither restaged T110 restart launched. Both queued jobs were cancelled and will be repeated under T113 step 3.
- dryX_mC_G and dryF_pc_G continue. The monitor will hand off at 84.10 ns and 45.13 ns respectively, or on solver failure.


### 2026-12-18T21:43:48+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 4.699950e+001 ns | running, step 14000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [1616765, 567001, 0] | ! lip vmax: step 14000 [i,j=3,4] |v|=5.852e-094 m/s vr=5.852e-094 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 4.549977e+001 ns | running, step 13000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [1359951, 522722, 0] | ! lip vmax: step 13000 [i,j=3,11] |v|=5.368e-095 m/s vr=-5.368e-095 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-18T23:44:12+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 6.249826e+001 ns | running, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3613889, 1037242, 0] | ! lip vmax: step 24000 [i,j=3,79] |v|=2.307e-066 m/s vr=-2.307e-066 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 5.949842e+001 ns | running, step 22000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3108231, 998255, 0] | ! lip vmax: step 22000 [i,j=3,4] |v|=2.661e-091 m/s vr=2.661e-091 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T00:49:24+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.199989e+001 ns | running, step 29000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [5600005, 1378249, 0] | ! lip vmax: step 29000 [i,j=3,80] |v|=3.731e-043 m/s vr=3.731e-043 vz=-3.793e-284 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T00:58:37+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.349876e+001 ns | running, step 30000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [6166593, 1443010, 0] | ! lip vmax: step 30000 [i,j=3,102] |v|=1.607e-038 m/s vr=-1.607e-038 vz=1.606e-238 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:03:28+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.449874e+001 ns | running, step 31000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [6678441, 1508207, 0] | ! lip vmax: step 31000 [i,j=3,105] |v|=3.173e-031 m/s vr=-3.173e-031 vz=-9.631e-180 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:12:01+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.549953e+001 ns | running, step 32000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7034793, 1574348, 0] | ! lip vmax: step 32000 [i,j=3,105] |v|=1.593e-027 m/s vr=-1.593e-027 vz=1.502e-158 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:25:37+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.699849e+001 ns | running, step 33000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7290711, 1653571, 0] | ! lip vmax: step 33000 [i,j=3,99] |v|=3.259e-023 m/s vr=-3.259e-023 vz=-2.652e-117 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:27:43+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.749984e+001 ns | running, step 33000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7290711, 1653571, 0] | ! lip vmax: step 33000 [i,j=3,99] |v|=3.259e-023 m/s vr=-3.259e-023 vz=-2.652e-117 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:29:37+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.749984e+001 ns | running, step 33000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7290711, 1653571, 0] | ! lip vmax: step 33000 [i,j=3,99] |v|=3.259e-023 m/s vr=-3.259e-023 vz=-2.652e-117 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:35:28+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.849942e+001 ns | running, step 33000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7290711, 1653571, 0] | ! lip vmax: step 33000 [i,j=3,99] |v|=3.259e-023 m/s vr=-3.259e-023 vz=-2.652e-117 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:38:57+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 7.949956e+001 ns | running, step 34000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7537675, 1732335, 0] | ! lip vmax: step 34000 [i,j=3,154] |v|=5.644e-020 m/s vr=-5.644e-020 vz=3.430e-091 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:46:47+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.049890e+001 ns | running, step 34000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7537675, 1732335, 0] | ! lip vmax: step 34000 [i,j=3,154] |v|=5.644e-020 m/s vr=-5.644e-020 vz=3.430e-091 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:49:56+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.099985e+001 ns | running, step 35000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7915469, 1805804, 0] | ! lip vmax: step 35000 [i,j=3,116] |v|=6.768e-017 m/s vr=-6.768e-017 vz=-2.934e-052 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:51:44+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.099985e+001 ns | running, step 35000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7915469, 1805804, 0] | ! lip vmax: step 35000 [i,j=3,116] |v|=6.768e-017 m/s vr=-6.768e-017 vz=-2.934e-052 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:53:30+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.149858e+001 ns | running, step 35000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7915469, 1805804, 0] | ! lip vmax: step 35000 [i,j=3,116] |v|=6.768e-017 m/s vr=-6.768e-017 vz=-2.934e-052 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T01:58:19+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.199923e+001 ns | running, step 35000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [7915469, 1805804, 0] | ! lip vmax: step 35000 [i,j=3,116] |v|=6.768e-017 m/s vr=-6.768e-017 vz=-2.934e-052 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:02:46+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.249843e+001 ns | running, step 36000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8284359, 1871910, 0] | ! lip vmax: step 36000 [i,j=3,107] |v|=4.225e-011 m/s vr=4.224e-011 vz=-1.470e-013 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:10:19+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.349829e+001 ns | running, step 36000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8284359, 1871910, 0] | ! lip vmax: step 36000 [i,j=3,107] |v|=4.225e-011 m/s vr=4.224e-011 vz=-1.470e-013 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:20:52+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 36000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8284359, 1871910, 0] | ! lip vmax: step 36000 [i,j=3,107] |v|=4.225e-011 m/s vr=4.224e-011 vz=-1.470e-013 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:23:20+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 36000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8284359, 1871910, 0] | ! lip vmax: step 36000 [i,j=3,107] |v|=4.225e-011 m/s vr=4.224e-011 vz=-1.470e-013 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:35:16+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 37000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8657447, 1944606, 0] | ! lip vmax: step 37000 [i,j=3,108] |v|=1.149e-007 m/s vr=1.149e-007 vz=-6.372e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:47:52+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 37000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8657447, 1944606, 0] | ! lip vmax: step 37000 [i,j=3,108] |v|=1.149e-007 m/s vr=1.149e-007 vz=-6.372e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:51:01+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 37000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8657447, 1944606, 0] | ! lip vmax: step 37000 [i,j=3,108] |v|=1.149e-007 m/s vr=1.149e-007 vz=-6.372e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T02:51:48+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 37000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [8657447, 1944606, 0] | ! lip vmax: step 37000 [i,j=3,108] |v|=1.149e-007 m/s vr=1.149e-007 vz=-6.372e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:06:05+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 38000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9012827, 2005964, 0] | ! lip vmax: step 38000 [i,j=3,108] |v|=2.007e-007 m/s vr=2.007e-007 vz=-8.192e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:10:54+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 38000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9012827, 2005964, 0] | ! lip vmax: step 38000 [i,j=3,108] |v|=2.007e-007 m/s vr=2.007e-007 vz=-8.192e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:15:43+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 38000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9012827, 2005964, 0] | ! lip vmax: step 38000 [i,j=3,108] |v|=2.007e-007 m/s vr=2.007e-007 vz=-8.192e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:20:10+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 38000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9012827, 2005964, 0] | ! lip vmax: step 38000 [i,j=3,108] |v|=2.007e-007 m/s vr=2.007e-007 vz=-8.192e-012 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:26:19+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:26:44+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:36:37+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:37:02+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:38:49+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:41:58+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:43:45+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 39000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9365835, 2065163, 0] | ! lip vmax: step 39000 [i,j=3,108] |v|=2.632e-007 m/s vr=2.632e-007 vz=-1.091e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:45:34+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:52:45+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:53:10+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T03:57:39+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:00:46+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:01:11+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:09:23+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 40000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [9720089, 2128729, 0] | ! lip vmax: step 40000 [i,j=3,108] |v|=3.220e-007 m/s vr=3.220e-007 vz=-1.805e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:12:09+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 41000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10077341, 2192922, 0] | ! lip vmax: step 41000 [i,j=3,108] |v|=4.784e-007 m/s vr=4.784e-007 vz=-8.133e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:14:16+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 41000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10077341, 2192922, 0] | ! lip vmax: step 41000 [i,j=3,108] |v|=4.784e-007 m/s vr=4.784e-007 vz=-8.133e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:21:07+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 41000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10077341, 2192922, 0] | ! lip vmax: step 41000 [i,j=3,108] |v|=4.784e-007 m/s vr=4.784e-007 vz=-8.133e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:27:24+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 41000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10077341, 2192922, 0] | ! lip vmax: step 41000 [i,j=3,108] |v|=4.784e-007 m/s vr=4.784e-007 vz=-8.133e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:30:53+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 41000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10077341, 2192922, 0] | ! lip vmax: step 41000 [i,j=3,108] |v|=4.784e-007 m/s vr=4.784e-007 vz=-8.133e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:31:17+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 41000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10077341, 2192922, 0] | ! lip vmax: step 41000 [i,j=3,108] |v|=4.784e-007 m/s vr=4.784e-007 vz=-8.133e-011 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:46:12+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 42000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10435885, 2260732, 0] | ! lip vmax: step 42000 [i,j=3,108] |v|=7.387e-007 m/s vr=7.387e-007 vz=-1.862e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:50:00+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 42000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10435885, 2260732, 0] | ! lip vmax: step 42000 [i,j=3,108] |v|=7.387e-007 m/s vr=7.387e-007 vz=-1.862e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:56:49+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 42000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10435885, 2260732, 0] | ! lip vmax: step 42000 [i,j=3,108] |v|=7.387e-007 m/s vr=7.387e-007 vz=-1.862e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T04:58:15+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 42000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10435885, 2260732, 0] | ! lip vmax: step 42000 [i,j=3,108] |v|=7.387e-007 m/s vr=7.387e-007 vz=-1.862e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:05:04+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 43000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10799003, 2322379, 0] | ! lip vmax: step 43000 [i,j=3,108] |v|=1.066e-006 m/s vr=1.066e-006 vz=-2.984e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:08:32+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 43000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10799003, 2322379, 0] | ! lip vmax: step 43000 [i,j=3,108] |v|=1.066e-006 m/s vr=1.066e-006 vz=-2.984e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:12:40+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 43000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10799003, 2322379, 0] | ! lip vmax: step 43000 [i,j=3,108] |v|=1.066e-006 m/s vr=1.066e-006 vz=-2.984e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:13:25+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 43000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10799003, 2322379, 0] | ! lip vmax: step 43000 [i,j=3,108] |v|=1.066e-006 m/s vr=1.066e-006 vz=-2.984e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:19:35+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 43000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [10799003, 2322379, 0] | ! lip vmax: step 43000 [i,j=3,108] |v|=1.066e-006 m/s vr=1.066e-006 vz=-2.984e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:31:07+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 44000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11164209, 2389842, 0] | ! lip vmax: step 44000 [i,j=3,108] |v|=1.438e-006 m/s vr=1.438e-006 vz=-4.268e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:32:55+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 44000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11164209, 2389842, 0] | ! lip vmax: step 44000 [i,j=3,108] |v|=1.438e-006 m/s vr=1.438e-006 vz=-4.268e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:35:22+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 44000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11164209, 2389842, 0] | ! lip vmax: step 44000 [i,j=3,108] |v|=1.438e-006 m/s vr=1.438e-006 vz=-4.268e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:41:51+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 44000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11164209, 2389842, 0] | ! lip vmax: step 44000 [i,j=3,108] |v|=1.438e-006 m/s vr=1.438e-006 vz=-4.268e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:44:58+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 44000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11164209, 2389842, 0] | ! lip vmax: step 44000 [i,j=3,108] |v|=1.438e-006 m/s vr=1.438e-006 vz=-4.268e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:51:47+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 45000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11541785, 2458895, 0] | ! lip vmax: step 45000 [i,j=3,108] |v|=1.841e-006 m/s vr=1.841e-006 vz=-5.693e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T05:56:56+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 45000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11541785, 2458895, 0] | ! lip vmax: step 45000 [i,j=3,108] |v|=1.841e-006 m/s vr=1.841e-006 vz=-5.693e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:00:04+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 45000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11541785, 2458895, 0] | ! lip vmax: step 45000 [i,j=3,108] |v|=1.841e-006 m/s vr=1.841e-006 vz=-5.693e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:06:33+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 45000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11541785, 2458895, 0] | ! lip vmax: step 45000 [i,j=3,108] |v|=1.841e-006 m/s vr=1.841e-006 vz=-5.693e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:15:04+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 46000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11912277, 2525131, 0] | ! lip vmax: step 46000 [i,j=3,108] |v|=2.268e-006 m/s vr=2.268e-006 vz=-7.051e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:18:11+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 46000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11912277, 2525131, 0] | ! lip vmax: step 46000 [i,j=3,108] |v|=2.268e-006 m/s vr=2.268e-006 vz=-7.051e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:20:39+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 46000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11912277, 2525131, 0] | ! lip vmax: step 46000 [i,j=3,108] |v|=2.268e-006 m/s vr=2.268e-006 vz=-7.051e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:29:31+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 46000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11912277, 2525131, 0] | ! lip vmax: step 46000 [i,j=3,108] |v|=2.268e-006 m/s vr=2.268e-006 vz=-7.051e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:31:04+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 46000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11912277, 2525131, 0] | ! lip vmax: step 46000 [i,j=3,108] |v|=2.268e-006 m/s vr=2.268e-006 vz=-7.051e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:32:09+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 46000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [11912277, 2525131, 0] | ! lip vmax: step 46000 [i,j=3,108] |v|=2.268e-006 m/s vr=2.268e-006 vz=-7.051e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:45:03+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 47000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [12281781, 2587564, 0] | ! lip vmax: step 47000 [i,j=3,108] |v|=2.711e-006 m/s vr=2.711e-006 vz=-8.478e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:45:28+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 47000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [12281781, 2587564, 0] | ! lip vmax: step 47000 [i,j=3,108] |v|=2.711e-006 m/s vr=2.711e-006 vz=-8.478e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:48:15+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 47000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [12281781, 2587564, 0] | ! lip vmax: step 47000 [i,j=3,108] |v|=2.711e-006 m/s vr=2.711e-006 vz=-8.478e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T06:56:26+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 47000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [12281781, 2587564, 0] | ! lip vmax: step 47000 [i,j=3,108] |v|=2.711e-006 m/s vr=2.711e-006 vz=-8.478e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T07:01:12+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 47000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [12281781, 2587564, 0] | ! lip vmax: step 47000 [i,j=3,108] |v|=2.711e-006 m/s vr=2.711e-006 vz=-8.478e-010 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T09:01:28+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.399967e+001 ns | running, step 52000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [14186479, 2894914, 0] | ! lip vmax: step 52000 [i,j=3,108] |v|=5.082e-006 m/s vr=5.082e-006 vz=-1.587e-009 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T10:35:12+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.499810e+001 ns | running, step 55000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [15363727, 3083428, 0] | ! lip vmax: step 55000 [i,j=3,108] |v|=6.574e-006 m/s vr=6.574e-006 vz=-2.024e-009 rho=1.204e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T12:35:30+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.599924e+001 ns | running, step 59000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [17353147, 3398991, 0] | ! lip vmax: step 59000 [i,j=3,108] |v|=1.928e-001 m/s vr=1.928e-001 vz=-8.028e-005 rho=1.205e+000 T=2.932e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T14:35:50+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 8.899915e+001 ns | running, step 63000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [19521165, 3663121, 0] | ! lip vmax: step 63000 [i,j=3,109] |v|=1.910e+000 m/s vr=1.910e+000 vz=1.406e-003 rho=1.210e+000 T=2.939e+002
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002

### 2026-12-19T16:02:17+08:00

- X_restart | t 82.499 ns | exit 1, step 46106 | ! Abort
- F_restart | t 42.5 ns | exit 1, step 13410 | ! Abort
- ctrlG | t 3.999989e+001 ns | operator stop, step 10000 | G rejected/edge/below/retries/depth [1, 0, 0, 1, 1], PLM [921419, 372627, 0] | ! lip vmax: step 10000 [i,j=3,7] |v|=2.236e-109 m/s vr=-2.236e-109 vz=0.000e+000 rho=1.204e+000 T=2.931e+002
- dryX_mC_G | t 9.849913e+001 ns | exit 1, step 67000 | G rejected/edge/below/retries/depth [1, 19, 1, 0, 0], PLM [21825197, 4064812, 0] | ! Abort
- dryF_pc_G | t 6.249938e+001 ns | exit 1, step 24000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [3531771, 1141187, 0] | ! lip vmax: step 24000 [i,j=3,3] |v|=1.215e-069 m/s vr=1.215e-069 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
- dryX_pc_G | t 3.949934e+001 ns | operator stop, step 9000 | G rejected/edge/below/retries/depth [0, 0, 0, 0, 0], PLM [764143, 359883, 0] | ! lip vmax: step 9000 [i,j=3,6] |v|=3.149e-112 m/s vr=-3.149e-112 vz=0.000e+000 rho=1.204e+000 T=2.932e+002
