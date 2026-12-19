# T092: Basilisk range-index rebuild and smoke gates

## Patch and build

- Preserved the original header at `D:\sim_tools\basilisk_dl\basilisk\src\grid\tree.h.orig` (SHA-256 `356de169335d39c3aa9f326f7762d762f1861900ec338234e6c3edb53d247c40`).
- Updated `tree.h` to include `memindex/range.h` and comment out `memindex/virtual.h`. Patched-header SHA-256: `676b4a2b64c70277f0e6b8a25f5d8cd11a9357ad30c6a945fbecaa09eeeb1573`.
- Pulled `ws`; HEAD was `b35f56ad` before build. Compiled the current `spatter/crown.c` using the MSYS2 Basilisk qcc command `qcc -O2 -Wall crown.c -o crown_range.exe -lm` with `BASILISK=/d/sim_tools/basilisk_dl/basilisk/src`. The compile completed successfully with one existing `-Wunused-but-set-variable` warning in `grid/stencils.h:174` (`i`).
- Source SHA-256: `3f0dcbe4cb37c938621216b95c4471de075d189ab77584dad8e67f8636055cf6`; executable `D:\sim_runs\T092\range_build\crown_range.exe`, SHA-256 `88337147dab3b14ef92f1832f8cf75af6c316690612bec560ea8cda0b76a2815`.
- All gates ran at `OMP_NUM_THREADS=1`, level 10, to 100 ns, and exited 0. Original smoke directories were not modified; inputs were copied to `D:\sim_runs\T092\range_a`, `range_b`, and `range_c`.

## Gate results

| Gate | Result | Measured | Acceptance |
|---|---|---|---|
| (a) frozen target + pressure pulse | PASS | 101 rows; max `|V_up_um3|=0`, max `|V_fix_um3|=0` | exact zero throughout |
| (b) growing pool, zero pressure | PASS | `V_up_um3=0` throughout; `V_liq_um3(99 ns)=1284.91` | -0.0070039% vs 1285 target; within 5% |
| (c) synthetic pulse | PASS | `V_up_um3(100 ns)=300.366`; `M_ej_ng(100 ns)=2.40292` | both exactly equal to `crown_ref_L10_100ns.log` at recorded precision; within 2% |

No physics parameters or model source were changed. The only build-system change was the requested local Basilisk memory-index header selection.
