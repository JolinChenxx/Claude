# T088: sensitivity floor follow-up (owner: codex) — status: ready
From the T083 eps result. Diagnostics only (P2-SR A8 permits ONE more diagnostic hydro run).

1. **Convergence record for it15_eps.** Regenerate the record with the SAME production code path the batch driver uses to write `convergence_check.json`: the energy check from budget.csv and source_meta, procs, the ini hash, returncode from the job's exit record. Do not hand-write values. Record the command you used. Then run the A7 score with the diagnostic manifest and save it to results/T083/score_eps_a7.json.
2. **A8 noise floor, target-only (Python, minutes).** Keep x = it15's input fixed. Solve the production target at y1 = F(it15) and at y2 = F(it15_eps): `a8_response.py --mode full`, with each run's own project record and the mode-x harness. Report D_qabs, D_M (with the Knight/PE split) and the ring-impulse ratio of y2 against y1. Compute these directly from the two solved NPZs with the A8 formulas, using the y1 solve as the baseline. This measures how much the physical target response moves when the hydro input moves by 2^-10 of the defect.
3. **Last diagnostic hydro run: it15_eps13.**
   - Build: a build.py continuation from it15 with picard_relax = 2^-13 = 0.0001220703125, along the same residual direction.
   - Check: `dispatch --diagnostic`.
   - Run: v1x9o, observer on, 16 ranks, 800 ns. Start it now on the idle ranks.
   - When it finishes, report the same gain/correlation table as for eps, plus ‖F_13 − F_15‖ / ‖F_15 − x_15‖ and ‖F_13 − F_eps‖ / ‖F_15 − x_15‖.
4. Hand off item 2 as soon as it is done (T088-a8floor.md), and item 3 when it finishes.
