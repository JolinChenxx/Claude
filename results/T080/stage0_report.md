# T080 Stage 0 rerun: binding failure

Selected frozen input: `D:\sim_runs\T079_replay_x9\source\target_source.npz`
SHA-256: `02d40ee27673e5c6028e074bb45daa91f8eae0feeed18b8a73a8b442c9696513` (26,391,253 bytes).

Identification: its adjacent `source_meta.json` identifies case `v1rsxgpe2_pr_high`, Picard iteration 14, and `shielding_from` `D:\sim_runs\T077\pe2_thin_G0wr_r25\it13`. This NPZ is byte-identical by SHA-256 to `D:\sim_runs\T077\it14b_r1\pe2_thin_G0wr_r25\it14\source\target_source.npz`, `D:\sim_runs\T079_replay_x7\source\target_source.npz`, and `D:\sim_runs\T079_source_v1x9\target_source.npz`. It is therefore the frozen it14b input carried by the T079 replay lineage.

The requested analyzer command was run with this `--source`; it rejected the binding because deployed binary field `Mpe_cum` differs. Per instruction, no substitute NPZ or workaround was tried.

Exact exception (verbatim):
```text
Traceback (most recent call last):
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 309, in <module>
    main()
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 301, in main
    _, lines = analyse(pm.run_path(a.run), a.source)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 241, in analyse
    own = run_input(run, source)
          ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 126, in run_input
    raise ValueError(f"{run}: deployed binary field {k} differs from {npz.name}")
ValueError: D:\sim_runs\T080\replay: deployed binary field Mpe_cum differs from target_source.npz
```
