# T094 range-index batch launched

T092 gates (a), (b), and (c) all passed at OMP=1 with `crown_range.exe` built from the patched Basilisk `memindex/range.h` index. Gate summary and exact values: `results/T092/T092-range-index.md`. Executable SHA-256: `88337147dab3b14ef92f1832f8cf75af6c316690612bec560ea8cda0b76a2815`.

Started all eight T094 matrix members in `D:\sim_runs\T094\range\<id>` with `OMP_NUM_THREADS=1`, `CROWN_FIELDS=2`, 800 ns, using the card's drives, melt history, levels, and extra arguments. All launchers were confirmed alive after start; first available `crown.log` progress rows are below:

| Run | First/latest observed `crown.log` row at handoff |
|---|---|
| X_L11 | `22 0.00159826 0 1.27861e-05 0 0 0 0.125 26.949 5.44177e-05 0` |
| F_L11 | `19 9.24809e-05 0 7.39847e-07 0 0 0 0.125 8.83575 2.06787e-05 0` |
| X_L12 | `7 0 0 0 0 0 0 -0 0 0 0` |
| X_L10 | `33 5.80398 0 0.0464318 0 0 0 0.25 139.416 0.0088507 0` |
| X_L11_HA1 | `21 0.00028385 0 2.2708e-06 0 0 0 0.125 17.3279 4.17281e-05 0` |
| X_L11_HA4 | `20 0.000134667 0 1.07734e-06 0 0 0 0.125 11.4374 2.73772e-05 0` |
| X_L11_rg05 | `18 4.13178e-05 0 3.30542e-07 0 0 0 -0 3.14162 2.79768e-05 0` |
| X_L11_rg2 | `19 8.31165e-05 0 6.64932e-07 0 0 0 0.125 8.83575 2.63643e-05 0` |

The pre-existing corrected-source batch under `D:\sim_runs\T094\corrected_eaafe4c3` was left running and untouched. Its run directories/data remain intact. No extra or duplicate jobs beyond the eight requested range-index jobs were launched.
