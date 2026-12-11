
## Update 07:55: the replay has no own NPZ copy
- The script now takes `--source <npz>` when the run directory holds no input copy. The NPZ is still bound to `lip_tables/target_source.bin`: every field and axis must match exactly.
- Pass the frozen it14b source that the T079 x9 replay was re-exported from, i.e. the NPZ that produced the deployed bin:
  `python scripts/p2sr_stage0.py D:\sim_runs\T080\replay --source <that npz> --out results/T080/stage0_report.md`
- In the report, give the NPZ path and its sha256, and say how you identified it (card, ini, log or meta).
- If the replay directory has no `lip_tables/target_source.bin`, or the binding fails, hand off the message verbatim.
