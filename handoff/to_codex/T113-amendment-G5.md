# T113: amendment G-5 fixes and requalification (owner: codex) — status: open
Spec: docs/PREREG_v0.md "S-v1a amendment G-5"; evidence and file:line references: results/S-v1a_gates/astra_1218H_review.md (sections 1A–D, 2, 3). Task Scheduler for every launch, within the 90% cap.

**T112:** keep the four long runs and the two restarts running as UNSCORED DIAGNOSTICS until the G-5 build passes step 3 below; then stop the four long runs and launch the step-4 runs. Keep pushing T112_progress.md every 2 h. Report at once if a restart passes or fails its original abort point.

1. **Code (one commit per item, messages "S-v1a G-5A: …" etc.):**
   - **5A:** a global thin-wall predicate, i.e. a function of the global cell index using the full wall table frame plus the control union, used identically by both owners and by G-3. Remove every halo-limited decision.
   - **5B:** the source-path guard in lip_glue.c (validate the post-source U before inversion; endpoint test scaled by |E| and K; raw ρY in the ledger; reject, do not overwrite).
   - **5C:** the main.c cap convention, the cap-hit counter, and the RKL2 stage-time offset.
   - **5D:** the audit files, the summary written before LogFileClose, below-old-range residence by time and region, and full-precision straddle records.
   - **5E:** scale-normalised Van Leer, with subnormal activations counted.
2. **Unit and regression tests:**
   - the 5A stencil suite;
   - the 5B endpoint suite;
   - the astra §2 slab tests 1–3 (report every number asked for);
   - a cold-expansion fixture;
   - the B/E static gates (PVTE build, not Ideal) with measured spatial L1 and geometric residual;
   - same-build wall-disabled identity (hooks off → bitwise equal to the hooks-free path);
   - piston and restart gates;
   - complete ledgers.
   Push results/S-v1a_gates/T113_report.md with the pass/fail table, and write handoff/to_claude/T113.md as soon as step 2 is complete. Push interim results if any blocker appears.
3. **Short production checks on lip_tables_x:**
   - the X restart from T109 dump 33 to 90 ns;
   - the F restart from dump 17 to 50 ns, at 16 ranks and with the cut moved;
   - a G-native restart equivalence (split vs uninterrupted, 200 steps).
4. **Do not start these until I confirm after astra reviews step 2–3:** ctrlG5 (write) and dryX_mC_G5, dryF_pc_G5, dryX_pc_G5, 800 ns each.
