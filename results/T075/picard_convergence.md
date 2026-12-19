# Picard convergence snapshot

Read-only summary of completed iterations 9–10 and the currently running iteration 11. Iteration 11 metadata is provisional; its run has not completed. No solver was stopped or restarted.

| Iteration | State | `pwall_rel_l2` | `pwall_max_diff_Pa` | `vaporised_mass_kg` | `pe_mass_kg` | `total_mass_kg` in source metadata | Final `M_total` from budget (kg) | `E_gas_abs/E_inc` | Final admitted `M_pe` (kg) | Final suppressed `M_pe_suppressed` (kg) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 9 | complete, 800 ns | 0.1734887 | 5.11388e8 | 3.579962e-12 | 3.178417985e-12 | field absent | 8.17005e-9 | 0.2833990 | 4.2662273467e-13 | 2.7631992997e-12 |
| 10 | complete, 800 ns | 0.0812311 | 1.43848e8 | 3.520446e-12 | 3.184638967e-12 | field absent | 8.17005e-9 | 0.2826634 | 4.2520943913e-13 | 2.7711724034e-12 |
| 11 | running at inspection | 0.0412372 | 8.87695e7 | 3.431471e-12 | 3.126840206e-12 | field absent | pending completion | pending completion | pending completion | pending completion |

`source_meta.json` contains no `total_mass_kg` key in these iterations. For completed iterations, the nearest corresponding reported quantity is `M_total` in the final `budget.csv` row. Iteration 11 values above come from its current `source_meta.json`; final budget quantities are intentionally not inferred before completion.

Source files: `D:/sim_runs/T075/high_xg4pe_pr_C_G0wr/it{9,10,11}/source/source_meta.json`; completed budgets: `it9/budget.csv`, `it10/budget.csv`.
