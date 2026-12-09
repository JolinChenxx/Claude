# Cu / mass balance check (astra 1209-D blocker: growing crater erases Cu), light, 1–2 cores, no job control
astra 1209-D: in init.c, a fluid cell that turns solid when the crater wall advances is overwritten with ambient air, so Cu, momentum and energy are lost (8.3% of injected Cu in a controlled MPI test). This is a pre-existing bug, so it affects T060, T075 and T077 alike.
For **T077 it11**, **T075 it10** and **T060 (T069/T060_xg4)**, from the budget CSVs and the dumps:
- Cu in the domain M_Cu(t) vs the cumulative net Cu source, i.e. M_src + M_pe − M_recondensed − M_drop_condensed (plus any other Cu sink column), at 30, 100, 300 and 800 ns. Report the missing Cu (kg and % of injected).
- The same for total mass and total energy if the columns allow (E_internal + E_kinetic vs E_gas_abs + E_src − E_rad − E_wall − E_esc).
- Report: results/T077/cu_balance.md, plus a handoff. Do NOT stop T077 it12 / it12b. They continue as diagnostic iterations, and the scored sequence restarts on a fixed build.
