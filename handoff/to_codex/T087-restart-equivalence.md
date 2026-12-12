# T087: restart-equivalence qualification for v1x9 (owner: codex) — status: ready
Prerequisite for any windowed coupling scheme (astra 1212-B, verification 2). Numerical only; no physics change. 16 ranks at a time, short runs only.

Use the frozen it15 input (source, tables, ini, grid, crater), v1x9 build (91561f30), 16 ranks, to t = 60 ns:
1. Reference: one uninterrupted run to 60 ns.
2. Restarts from dumps at 20 ns and 40 ns, each into a fresh directory, run to 60 ns. If possible, also one restart at a step where a wall opening or closure occurs between 20 and 60 ns; budget.csv or the mask can show where.
3. Compare restart with reference at 60 ns, and over the overlapping history:
   - every conserved field in the final dbl, byte-identical or max relative difference;
   - dt and step number;
   - wall mask;
   - parcel inventory;
   - every budget counter;
   - the raw surftrans_* rows (timestamps and values) after the restart time.
4. Report whether the restart's segment files (surftrans_segNNNNNN_*, budget.segNNNNNN.csv) concatenated with the prefix reproduce the reference history row for row.

Write `results/T087/T087.md` and hand off. Run it on free cores as the T081 round-1 or T083 runs finish. Do not stop those.
