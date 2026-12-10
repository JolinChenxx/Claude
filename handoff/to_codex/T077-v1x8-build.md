# v1x8 build + smoke from origin/fix/1209D (bd6c7a83); do not touch the running it12 / it12b or build_v1x7
1. **Correct the Cu audit first** (5 min). In v1x7, M_src already includes the admitted PE and already subtracts recondensed Cu (lip_glue.c B[6]), so the previous 'gross = M_src + M_pe' double-counted. Recompute `missing = M_src − M_Cu` at 30/100/300/800 ns for T060, T075 it10 and T077 it11. Note M_drop_airborne separately if droplets hold Cu outside M_Cu. Update results/T077/cu_balance.md with a 'Correction' section; do not delete the old table.
2. Build `D:/sim_tools/pluto_lip/build_v1x8` from origin/fix/1209D with the v1x7 flags and the same link workaround.
   - Run the C kernel tests, pytest, and `tests/test_wall_pe_mpi.py` with LIP_MPI_EXE (v1x8) and LIP_TABLES.
3. Smoke: v1x8, the T077 it11 target_source (same config), 16 ranks, to 60 ns, into D:/sim_runs/T077_smoke_v1x8.
   - Report M_Cu vs M_src (+ M_wall_unplaced, M_pe_capped, M_pe_unplaced) at 30 and 60 ns.
   - Report the same numbers from the v1x7 it11 budget at the same times.
4. Report in tasks/T077.report.md plus a handoff. No production iteration on v1x8 until I post GO (an independent astra review is running).
