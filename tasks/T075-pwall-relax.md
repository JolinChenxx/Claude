# T075 — Pure Numerical Wall-Pressure Picard Relaxation on PE G0wr

- **Status**: `ready` (queue **AFTER** `handoff/to_codex/T072-it8-phase0-fasttrack.md` completes `PE it8`, `BDPE it8`, `G0wrr it6`, and `T071 B/C it5` `--filters b` imaging; do NOT interrupt active imaging)
- **Batch**: `configs/batches/T075.yaml`
- **Case**: `configs/cases/v1rsxgpe_pr_high.yaml` (`numerics.pwall_relax: true`, zero physical/thermodynamic changes)
- **Solver / Tables**: `build_v1x6` + `v1d_kz` (`nec: thin`), identical to `T072 PE G0wr`
- **Seed**: `D:/sim_runs/T072/high_xg4pe_C_G0wr/it8` (`it9 -> it12`, 16 MPI ranks)

## Motivation
`T072` `it6 -> it7 -> it8` entered a 2-cycle mass oscillation (`7.09 -> 0.83 -> 6.71 ng`; `p_wall >= 202.85 MPa` plateau fraction `89.8% -> 5.6% -> 84.6%`) because `src/lipsim/target/build.py` relaxed `trans` (`picard_relax = 0.5`) but fed `pwall` unrelaxed into the sharp `p_sat(7020 K) = 202.85 MPa` gate. Furthermore, at `PE it8` the target booked `3.096 ng` PE while PLUTO's live pressure gate admitted `0.413 ng` and suppressed `2.694 ng`.

## Execution Steps
1. **Step 0 (Offline Replay, ~2 min, zero PLUTO)**:
   Run `python -m lipsim.target.build --case configs/cases/v1rsxgpe_pr_high.yaml --out D:/sim_runs/T075/replay_from_it8 --shielding D:/sim_runs/T072/high_xg4pe_C_G0wr/it8 --t-end-ns 800` and confirm `source_meta.json` reports `pwall_prev_source: "legacy_shielding_from"`, finite `pwall_rel_l2`, and intermediate `vaporised_mass_kg` / `pe_mass_kg` between `it7` (`0.83 ng`) and `it8` (`6.71 ng`).
2. **Step 1 (Coupled Picard Chain `it9 -> it12`, 16 ranks)**:
   Run `configs/batches/T075.yaml` (`high_xg4pe_pr_C_G0wr`, 800 ns per iteration).
   - Stop early once consecutive iterations satisfy **both** `|abs diff| < 5%`, `|total mass change| < 10%`, and `pwall_rel_l2 < 0.10`.
   - Record every completed iteration (`rc=0`, 800 ns) in `results/run_registry.csv` and summarize in `results/T075/summary.md`:
     - `target_abs`, `pluto_target_abs`, `abs_diff_%`, `Knight_kg`, `PE_target_kg`, `M_pe_pluto_kg`, `M_pe_suppressed_kg`, `pwall_rel_l2`, `pwall_max_diff_Pa`, `E_gas_abs/E_inc`, `shock 100/200/300 um`, `shock log-RMSE (+28 ns)`.
   - If the discontinuous gate still produces a persistent limit cycle through `it12`, stop at `it12` (do not exceed cap) and report the exact cycle bounds.
3. **Step 2 (Baseline Filter-`b` Imaging of Final/Converged Iteration)**:
   Once `T075` finishes (or converges early), run `configs/imaging/v3_rim_kz.yaml --filters b` on the final iteration and publish frames + scorecard.
