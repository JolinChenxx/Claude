# T077 v1x8 timing-only smoke and budget comparison

**Checked:** 2026-12-10 11:05 中国标准时间. **Use restriction:** build revision `bd6c7a83` is NO-GO for production; these results are timing/conservation diagnostics only. No production run was launched.

## Run and verification
- Executable: `D:\sim_tools\pluto_lip\build_v1x8\mpi\pluto.exe`, built successfully from `origin/fix/1209D` at `bd6c7a83` with v1x7 flags and the MS-MPI import-library workaround. The v1x7 executable was not changed.
- Smoke: `D:\sim_runs\T077_smoke_v1x8_r2`, 16 ranks, `-dec 16 1`, tstop 60 ns, seeded from it11 `pluto.ini` and `lip_tables`/target source; MPI exit 0, budget endpoint 60 ns, 25 `dbl.out` rows, final step 12825. Failed first attempt in `T077_smoke_v1x8` is preserved (wrong decomposition `-dec 2 1`).
- Tests on the v1x8 source/build: focused C + targeted suite 9 passed; full pytest 95 passed / 1 failed (`tests/test_optics.py::test_table_roundtrip`: `opt.bin nec_thin` 76,650,925.42 vs current `op.nec(s, "thin")` 80,508,416.07); explicit MPI test 3 passed. The table-roundtrip failure is unresolved and preserved as a failure.

## Accepted timestep history (matched output indices)
`dt` is the accepted step in `dbl.out`; records are paired by common 2.5 ns output index. The time offset column makes the small difference in actual saved times explicit. v1x8 had 12825 steps by 60 ns versus 32088 in it12. From the ~20 ns output onward, dt ratios range 0.707?4.304 (mean 2.712); after the early transient v1x8 is generally taking larger steps, but it has isolated smaller steps too. This is a timing comparison only, not production validation.

| idx | v1x8 t (ns) | v1x8 dt (ns) | it12 t (ns) | it12 dt (ns) | ?t (ns) | dt ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.000000 | 1e-05 | 0.000000 | 1e-05 | +0 | 1 |
| 1 | 2.441220 | 0.244132 | 2.441220 | 0.244132 | +0 | 1 |
| 2 | 4.887576 | 0.2295214 | 4.887576 | 0.2295214 | +0 | 1 |
| 3 | 7.305265 | 0.2090536 | 7.305265 | 0.2090536 | +0 | 1 |
| 4 | 9.875421 | 0.1855787 | 9.875421 | 0.1855787 | +0 | 1 |
| 5 | 12.362460 | 0.1670106 | 12.362460 | 0.1670106 | +0 | 1 |
| 6 | 14.904300 | 0.1484448 | 14.904300 | 0.1484448 | +0 | 1 |
| 7 | 17.467930 | 0.1139925 | 17.467930 | 0.1139925 | +0 | 1 |
| 8 | 19.996180 | 0.01173666 | 19.996180 | 0.01173668 | +0 | 1 |
| 9 | 22.485150 | 0.01487864 | 22.499990 | 0.01353842 | -0.01484 | 1.099 |
| 10 | 24.998520 | 0.00152123 | 24.999880 | 0.002151887 | -0.00136 | 0.7069 |
| 11 | 27.499610 | 0.001999169 | 27.499670 | 0.001332887 | -6e-05 | 1.5 |
| 12 | 29.998340 | 0.002126596 | 29.999280 | 0.001203384 | -0.00094 | 1.767 |
| 13 | 32.498000 | 0.002546044 | 32.498940 | 0.001201337 | -0.00094 | 2.119 |
| 14 | 34.999560 | 0.003516083 | 34.999440 | 0.001156951 | +0.00012 | 3.039 |
| 15 | 37.496680 | 0.003336891 | 37.499600 | 0.001118212 | -0.00292 | 2.984 |
| 16 | 39.999220 | 0.003739615 | 39.999230 | 0.001078497 | -1e-05 | 3.467 |
| 17 | 42.499530 | 0.003715554 | 42.499440 | 0.001048257 | +9e-05 | 3.545 |
| 18 | 44.995860 | 0.004147142 | 44.999650 | 0.001119461 | -0.00379 | 3.705 |
| 19 | 47.497440 | 0.003900296 | 47.499650 | 0.0009956393 | -0.00221 | 3.917 |
| 20 | 49.995890 | 0.004244815 | 49.999070 | 0.001080337 | -0.00318 | 3.929 |
| 21 | 52.499180 | 0.00382654 | 52.499140 | 0.001075182 | +4e-05 | 3.559 |
| 22 | 54.996700 | 0.004234241 | 54.999430 | 0.001076657 | -0.00273 | 3.933 |
| 23 | 57.496290 | 0.004236239 | 57.499060 | 0.0009841725 | -0.00277 | 4.304 |
| 24 | 60.000000 | 0.001677098 | 59.999320 | 0.001095196 | +0.00068 | 1.531 |

Machine-readable table: `results/T077/v1x8_smoke_dt.csv`.

## Cu / placement ledger at 30 and 60 ns
The comparison uses nearest budget rows. The older v1x7 it11 budget does not contain `M_wall_unplaced`, `M_pe_capped`, or `M_pe_unplaced`; these are reported as absent, not zero.

| Target (ns) | Run | Actual t (ns) | M_Cu (kg) | M_src (kg) | M_src?M_Cu (kg) | M_wall_unplaced (kg) | M_pe_capped (kg) | M_pe_unplaced (kg) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 30 | v1x8 smoke | 29.998340 | 3.6017218716e-14 | 3.6017815891e-14 | +5.9717500000e-19 | 0.0000000000e+000 | 3.4925247309e-020 | 0.0000000000e+000 |
| 30 | v1x7 it11 | 29.999580 | 3.6352862940e-14 | 3.6355291447e-14 | +2.4285070000e-18 | not in legacy budget schema | not in legacy budget schema | not in legacy budget schema |
| 60 | v1x8 smoke | 60.000000 | 1.0165788921e-12 | 1.0165135621e-12 | -6.5330000000e-17 | 0.0000000000e+000 | 1.6008870770e-017 | 0.0000000000e+000 |
| 60 | v1x7 it11 | 59.996130 | 1.0485345702e-12 | 1.0532245484e-12 | +4.6899782000e-15 | not in legacy budget schema | not in legacy budget schema | not in legacy budget schema |

