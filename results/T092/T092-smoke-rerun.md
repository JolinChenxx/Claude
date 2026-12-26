# T092 updated smoke gates (crown.c at eaafe4c3, including dc08bf37 impermeable-wall change)

## Build and inputs

- Source: `spatter/crown.c`, current ws commit `eaafe4c3` (descendant of `dc08bf37`), SHA-256 `6b654bf424a5bcd609ff69bb59cc87bd1ba531ee99a93a65bfa4c390f3a9e392`.
- Compiled a fresh MSYS2/Basilisk executable in `D:\sim_runs\T092\smoke_dc08` using:
  `qcc -O2 -Wall -fopenmp crown.c -o crown.exe -lm`
  with `BASILISK=/d/sim_tools/basilisk_dl/basilisk/src`; `make -k qcc` reported qcc up to date. GCC 16.2.0. Executable SHA-256 `b9bd1db7e57b8f91dcfb65a2e953614d587de1dbdf93a8978a1087ccbb9764bcd`.
- All runs used level 10, 100 ns, mode A, `OMP_NUM_THREADS=1`. The three independent gates ran concurrently in separate output directories. Each run reached 100 ns and exited 0.
- Gate (b) drive was created by preserving the first nine little-endian doubles of `drive_test.bin` and zeroing the remainder. Gate (a) melt file contained exactly the requested `t_ns,D_m,R_m` header and rows `0,0,0` and `800,0,0`.

## Acceptance

| Gate | Outcome | Evidence |
|---|---|---|
| (a) frozen target + pressure pulse | PASS | Across all 101 logged times, max `|V_up_um3|=0` and max `|V_fix_um3|=0`; see `smoke_a.log`. |
| (b) growing pool, zero pressure | PASS | `V_up_um3=0` throughout. At 99 ns, `V_liq_um3=1284.91`, -0.0070% relative to 1285 (within 5%); see `smoke_b.log`. |
| (c) synthetic pulse | PASS | At 100 ns, `V_up_um3=300.366` and `M_ej_ng=2.40292`, exactly matching `crown_ref_L10_100ns.log` at shown precision (0% relative error for each; within 2%); see `smoke_c.log`. |

The current-source T092 smoke gates pass. No physics/source edits were made. During setup, non-login MSYS shell launches did not locate the MSYS runtime DLLs; rerunning via the MSYS login shell resolved this engineering invocation issue. The original T094 production runs were not stopped or altered.
