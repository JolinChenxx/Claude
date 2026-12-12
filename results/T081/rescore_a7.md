# T081 A7 re-score and decision inputs

Tool revision: `89dc24a8`. All five final scores exited 0 and emitted A7 checksummed records. Score JSON files contain the exact raw stdout bytes. Seed it15 is intrinsically identified as the seed (no dispatch manifest exists); all four trials were verified with their A6 dispatch manifest.

| Evaluation | Phi | E mismatch (%) | vaporised mass (kg) | pwall_rel_l2 | history | record_sha256 |
|---|---:|---:|---:|---:|---|---|
| seed_it15 | 0.0490399695626 | -6.51631 | 1.733206675e-12 | 0.456986706 | 1602 budget / 1601 feedback / 800 ns | `89fe969aca03105f4f7bb01e437fed44e91d7c7c3732f08e1a6ac9059abcf097` |
| it16 | 0.0448547162489 | 5.75573 | 1.604219883e-12 | 0.460086475 | 1602 budget / 1601 feedback / 800 ns | `510dbfabf1dbe91c1d5ea9ff67fe6c5d576802ddff567bbf7d97a707157e4563` |
| a050_r2 | 0.0793808508982 | -37.2874 | 2.246890201e-12 | 0.567414108 | 1602 budget / 1601 feedback / 800 ns | `7756035fbf6f9b4253db322148d3c0c1e33f9771bff9b51c0406fbfbd135538e` |
| a0125_r2 | 0.0373471680047 | 12.5605 | 1.428769440e-12 | 0.425719547 | 1602 budget / 1601 feedback / 800 ns | `090b924cf27bfd75ff1dc8faf85789a940ec7fedc37614e14c8b09d4f1cb85a7` |
| it17 | 0.0583068240891 | -21.5811 | 1.776375959e-12 | 0.494324953 | 1602 budget / 1601 feedback / 800 ns | `433a7133325e2ffccee7e304b036382f265cbed6bca7bb30022e92fce440fadf` |

All five ledger checks pass; each history reports 800 ns, 0.5 ns analysis cadence, 1602 budget rows and 1601 feedback times.

## Record restoration and initial exceptions

The first score attempts for the two T081 r2 runs raised `FileNotFoundError` because their run directories lacked `convergence_check.json`. Their batch `iteration_checks.json` records show per-iteration `returncode=0`, 16 ranks and matching paths; each batch `exitcode.txt` is also 0. The matching records were copied into the run directories without changing fields. The initial it17 attempt likewise raised `FileNotFoundError` for its missing run-local convergence record; the exact record was copied from `D:\sim_runs\T078_picard_r3\iteration_checks.json`.

The next it17 score raised verbatim: `ValueError: D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it17: record field total_source_mass_kg missing or not a finite number`. The run record lacked that field. It was populated from `source/source_meta.json` using its `vaporised_mass_kg`, verified equal to `budget_J.mass` (the corrected mass definition already present in the it16 record). No score guard or merit definition was changed; the final it17 A7 score then exited 0.

## Decision output

Round 0 accepted alpha 0.25 (it16) as the first sufficient-decrease step; its convergence gate remains false (`pwall_rel_l2` and energy fail). it17 was therefore included under base it16 in round 1. Full A7 `decide` exited 0; see `decide_a7.txt`. It reports authorization for alpha 0.5 in round 1. This is not an acceptance decision, and no dispatch was performed.
