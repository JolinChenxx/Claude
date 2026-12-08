# T074 Frozen-Field Radiative-Transport Benchmark (Zero Hydro Change, Free Cores Only)

Date: 2026-12-09 07:05 +08:00
Runs in parallel with `T075` (uses up to 32 of the 48 currently free physical cores; **do NOT touch `T075` 16-rank solver**).

## Purpose
Before pre-registering and launching `T076` (self-absorbed Kurucz+NIST radiative transport NEC), benchmark on the **actual saved `T072 PE G0wr it8` snapshots** (`50, 90, 150, 200, 328, 500 ns`):
1. Uniform-sphere $\beta(t)$ escape at $R_p = 50, 100, 200\ \mu\text{m}$ using Kurucz's own `Gamma_rad` + `s_K` Stark damping: isolated vs continuum-on vs unified-grid simultaneous line-overlap + continuum.
2. Exact conservative 3D axisymmetric telescoping ray transport through the saved `(r, z)` plume + cool absorbing shell (static vs projected flow Doppler shift), verifying volume integral == boundary exit flux and measuring `P_core_net / P_core_thin` and `cool-shell re-absorption fraction`.

## Commands
1. Pull latest `origin/ws` and verify unit tests:
   ```
   pytest tests/test_kurucz_damping.py
   ```
2. Run the frozen-field benchmark on `D:/sim_runs/T072/high_xg4pe_C_G0wr/it8` using 32 workers (~5–10 min):
   ```
   python scripts/rad_transport_bench.py D:/sim_runs/T072/high_xg4pe_C_G0wr/it8 \
     --tables D:/sim_runs/tables/v1d_kz \
     --times 50 90 150 200 328 500 \
     --workers 32 \
     --out-csv results/T074/rad_bench_PE_it8.csv \
     --out-md results/T074/rad_bench_PE_it8.md
   ```
3. Commit and push `results/T074/rad_bench_PE_it8.{csv,md}` and notify via `handoff/to_claude/T074-rad-bench.md`.
