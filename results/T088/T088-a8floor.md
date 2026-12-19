# T088 A8 noise-floor follow-up and recovered diagnostic score

## Summary
- Recovered the missing `T083/it15_eps` convergence record under the diagnostic-only rule authorized in `DECISIONS.md` at ws `d98ed9e4`; all 16 PLUTO rank logs end with the normal `> Done` line, and `budget.csv` ends at 800.000 ns (`tstop 800.0`). Record marks `returncode_source: rank-log recovery (diagnostic)`.
- A7 score with `results/T083/manifest_eps.json` succeeded. `Phi=0.04526476128038321`; ledger pass; run remains a diagnostic and is not chain-eligible.
- A8 full target-only solves passed exact mode-x harness checks on the production v1x9 target tree. Comparing `y2=F(it15_eps)` against baseline `y1=F(it15)`: `D_qabs=0.1995671`; `D_M=0.2927448` (Knight contribution `0.0218721`, PE contribution `0.2708727`); ring impulse ratio `0.1261935`.
- `T083_eps13` was left running; latest observed budget was 60.499 ns.

## Diagnostic convergence recovery
The MPI launcher return code was not retained. Following the explicit diagnostic recovery rule, verified exact rank log inventory `pluto.0.log` through `pluto.15.log`; every log contains PLUTO normal completion marker `> Done`. Verified final `budget.csv` time `8.000000e+002 ns` against `pluto.ini` `tstop 800.0`. The recovered integer `returncode=0` is explicitly attributed to these checks, not claimed as a captured MPI exit status.

The rest of the record follows the production post-run convergence calculation path used by the batch trial runner: target absorbed energy from `source_meta.budget_J.abs`, PLUTO target absorbed energy from the terminal budget row, percent energy difference; same-run `vaporised_mass_kg` as total source mass (includes PE and net recondensation), mass change against the actual shielding parent it15; terminal energy fraction; source-meta pwall defect; run/parent attribution; process count and ini hash. `seconds=20235.0` derives from the rank log's elapsed duration (`0d:5h:37m:15s`); the logged local completion timestamp is `Sat Dec 12 14:08:16 2026`, and rank-log creation timestamp is 08:31:01 +08.

Computed record: target abs `3.0962194932796975e-05 J`; PLUTO target abs `2.4022222601e-05 J`; mismatch `-22.4143422%`; total source mass `1.729030098123913e-12 kg`; parent it15 mass `1.7332066751974225e-12 kg`; mass change `-0.24097398%`; PE target `1.2228211678969606e-12 kg`; terminal `E_gas_abs/E_inc=0.50581253`; source-meta `pwall_rel_l2=0.45698671`. Overall convergence `passes=false` (energy and pwall checks miss their gates); no numerical tuning performed.

The A7 score output is retained verbatim at `results/T083/score_eps_a7.json`; recovered run record copy at `results/T088/convergence_eps_recovered.json`, original raw run record at `D:\sim_runs\T083\it15_eps\convergence_check.json`.

## A8 noise-floor method and results
Generated `F(it15_eps)` and its projection record with `p2sr_merit.py project`; used the existing `F(it15)` project output/record. For each source, ran mode `x` first and required exact reproduction (`q_abs`, `mdot_bp`, `mdot_pe` max absolute difference all zero); then ran mode `full`. Both invocations loaded `lipsim` from `D:\sim_tools\T078_fix_91561\src\lipsim` and used the registered high-fluence case in `D:\sim_tools\T083_case_eps.yaml`. In full mode the applied target fields are the projected `F`; the source/project pair is kept matched for required provenance and mode-x harness. Final comparisons are computed directly from the solved NPZs, with the y1 solve as baseline.

Weights/formulas: `W=right-endpoint dt × annular ring area`; `D_qabs = ΣW|q2-q1| / ΣW|q1|`. `D_M = ΣW(|Δmdot_Knight|+|Δmdot_PE|) / ΣW(|mdot_Knight,1|+|mdot_PE,1|)`. The Knight and PE rows below are additive contributions sharing that denominator. Ring impulse is trapezoid-time-integrated applied wall pressure per ring; ratio is `ΣA|J2-J1| / ΣA|J1|`.

| Diagnostic (y2 vs y1) | Value |
|---|---:|
| `D_qabs` | 0.1995670757 |
| `D_M` total | 0.2927448072 |
| `D_M` Knight contribution | 0.0218720842 |
| `D_M` PE contribution | 0.2708727230 |
| `D_M` contribution sum | 0.2927448072 |
| Ring impulse ratio, y2 vs y1 | 0.1261934854 |

Per-run A8 JSON and solved arrays: `results/T088/it15_mode_x.json`, `eps_mode_x.json`, `it15_full.json`, `eps_full.json`; solved NPZs reside in `D:\sim_runs\T088\` and are not committed.

## Artifacts and outstanding work
- A7 score and recovered convergence record are complete.
- A8 noise-floor item is complete and handed off separately as requested.
- eps13 diagnostic remains active (`T083_eps13`, 16 ranks); it was neither stopped nor modified. Its end-of-pass budget tail was 60.49929 ns.
