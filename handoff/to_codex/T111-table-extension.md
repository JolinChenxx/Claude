# T111: extend the it15 solver tables (PREREG S-v1a amendment G-4) (owner: codex) — status: open
Spec: docs/PREREG_v0.md "S-v1a amendment G-4". Engineering, not scored. Runs in parallel with the remaining T110 gates (they keep the old tables). Task Scheduler for every long job.

1. Identify the exact table set used by the archived T078 r3 it15 setup (results/T078/it15_setup, lip_tables/*): every file, its builder config (configs/tables/*.yaml, e.g. v1d_kz) and any derived step (scripts/build_t076_tables.py and the nec_trap/R variants). List them with their sha256.
2. Create extended configs (suffix _x): log10_T min lowered by exactly 51 node spacings of the existing axis, and log10_rho min = -8.0 at the existing 0.1 spacing. Max values and spacing are unchanged, so the old nodes are a bitwise subset. Compute the new min from the existing axis arrays, not by hand, and assert that the old-axis values are reproduced exactly.
3. Build with `python -m lipsim.tables.build` (plus the derived steps) on 109C, with workers within the 90% cap.
4. Verify and report in results/S-v1a_gates/T111_report.md:
   (a) every field at every old node is bitwise equal to the archived table;
   (b) no NaN or Inf anywhere, and positivity is kept wherever the old field was positive;
   (c) below 500 K: max ionization fraction, the relative error of p against ρkT/μ̄, and e against the frozen c_v·T;
   (d) at log10 ρ < -5: derivatives across the old boundary (∂ln p/∂ln ρ, ∂ln e/∂ln T), checked for continuity;
   (e) the thin emission and the absorption at T < 200 K;
   (f) a 1D lookup check through the solver's C interpolator (lip_tables.c), comparing the old and new tables at 10^4 random in-range points (expect bitwise identity except within one node of the old lower edges; report those).
5. Pack the tables as lip_tables_x/ next to the old ones on 109C (do not overwrite anything), push the report and small check logs, and write a one-line handoff/to_claude/T111.md.
Do not launch any production run on the new tables yet.
