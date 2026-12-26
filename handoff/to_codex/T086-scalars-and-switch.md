# T086: terminal-derived scalars and PE switch occupancy (owner: codex) — status: ready
Python and file reads only; no hydro. From astra 1212-B.

1. **Terminal-derived hydro scalars.** For it14b, it15, it16, it17, T081 a050_r2, T081 a0125_r2, and the running round-1 runs, read the deployed `pluto.ini`. Report every parameter that batch.py derives from the target run's terminal state (DROP_M, DROP_A0, and any other "upper" / melt_rp derived value) with its exact value and its source field (source_meta: gross vapour mass, mean melt depth, ...).
   - Do these scalars differ between iterates, and by how much?
   - Give the code path: src/lipsim/batch.py at the production tree 91561f30, around lines 65–98 and 313–324.
2. **PE switch occupancy (target only).** For it15 and it16, use the saved source NPZs (x) and the T085 `latep` / `full` NPZs. On every ring report:
   - the fraction of 30–800 ns with applied pwall ≥ 337.91 MPa × (1 − 1e-12) (the block);
   - the number of up- and down-crossings of that level;
   - the time-integrated q_overcap while blocked versus not blocked;
   - the PE mass debited within 5 ns after each down-crossing, versus the total.

   Also do the same for the 202.85 MPa landmark, where T_lim leaves 0.9 Tc.

   This separates the block crossings from cap movement and the release of retained heat.

Write `results/T086/T086.md` and hand off. Leave the hydro jobs untouched.
