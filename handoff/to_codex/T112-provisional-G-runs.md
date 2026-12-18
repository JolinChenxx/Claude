# T112: provisional amendment-G runs on the extended tables (owner: codex) — status: open
Engineering, PROVISIONAL: launched before astra's review of the T110 code and the T111 tables, to use idle 109C time. If astra requires a change, these runs are discarded or relabelled. Build: the T110 MPI executable (sha fa45ad6b…), unchanged. Tables: the T111 lip_tables_x pack (only eos.bin and opt.bin replaced; target_source.bin, crater.txt and crown.txt byte-copied). Task Scheduler for every launch; stay within the 90% cap including T103; list PIDs before ending your turn.

0. First push results/S-v1a_gates/T111_report.md (the corrected build: checks (a)–(f), cold maxima of α1064/nec, neutral-limit and frozen node counts, sha256 of the new eos.bin/opt.bin), and write handoff/to_claude/T111.md.
1. Short restart tests on lip_tables_x, in this order: the X restart from T109 dryX_mC2 dump 33 to 90 ns, and the F restart from T109 dryF_pc2 dump 17 to 50 ns (16 ranks each). A restart reads DBLs written with the old tables; that is allowed for this test. Report exit, the G counters (rejected / table_edge / below / retries / depth / plm), and whether 47045 (X) and 45.13 ns (F) are passed.
2. Then launch (16 ranks each, 800 ns, the archived it15 setup, -dec 16 1, dbl every 2.5 ns):
   - ctrlG: no wall.bin, LIP_REPLAY=write (keep all replay_<rank>.bin);
   - dryX_mC_G: wall_X_L12_mC_v2b;
   - dryF_pc_G: wall_F_L12_pc_v2b;
   - dryX_pc_G: wall_X_L12_pc_v2b, only if the cap allows; otherwise queue it as the first job when a slot frees.
   Start these as soon as the restart tests have launched; do not wait for them to finish.
3. Every 2 h: push one progress line per run (t, G counters, any `!` line) to results/S-v1a_gates/T112_progress.md. Write handoff/to_claude/T112.md immediately on any abort, and when ctrlG passes 200 ns.
