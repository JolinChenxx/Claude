# T080 Stage 0 analysis attempt

The updated analysis command was run exactly as instructed on `D:\sim_runs\T080\replay`. It stopped before analysis because the run directory lacks `source/target_source.npz`; no fallback input or code workaround was used. The observer-on run does have root-level `target_source.npz`, but the script explicitly binds to the nested path below.

Exact exception (verbatim):
```text
Traceback (most recent call last):
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 283, in <module>
    main()
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 275, in main
    _, lines = analyse(pm.run_path(a.run), a.source)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_stage0.py", line 216, in analyse
    tg, rg, _, xp = pm.load_source(run)
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\Codex\2026-11-11\wo\outputs\Claude\scripts\p2sr_merit.py", line 98, in load_source
    x = np.load(run / "source" / "target_source.npz")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\sim_tools\envs\lipsim\Lib\site-packages\numpy\lib\_npyio_impl.py", line 454, in load
    fid = stack.enter_context(open(os.fspath(file), "rb"))
                              ^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'D:\\sim_runs\\T080\\replay\\source\\target_source.npz'
```
