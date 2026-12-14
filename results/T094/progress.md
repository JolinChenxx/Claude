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
