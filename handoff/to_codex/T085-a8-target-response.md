# T085: A8 target-only responses for it15 and it16 (owner: codex) — status: ready
PREREG_v0 P2-SR A8. Python target model only; no hydro.

For each state S ∈ {it15, it16} (`d:/sim_runs/t078/pe2_thin_g0wr_v1x9_r3/<S>`):
1. In the ws environment: `python scripts/p2sr_merit.py project <S> --out D:\sim_runs\T085\<S>_F.npz`. Save stdout to results/T085/<S>_project.json.
2. With the PRODUCTION target tree on PYTHONPATH (the src the run's source was built with: `D:\sim_tools\T078_fix_91561\src` or whichever T078 r3 used, so check the job record), and the same case YAML that built S:
   `python scripts/a8_response.py --case <case.yaml> --x <S>\source\target_source.npz --F D:\sim_runs\T085\<S>_F.npz --mode <m> --out D:\sim_runs\T085\<S>_<m>.npz`
   Run m = `x` first. It MUST reproduce the saved fields (`max_abs_diff` all 0, or at round-off). If it does not, STOP and hand off: the case, tree or settings differ.
   Then run m = `latep` and m = `full`.
3. Save each stdout JSON to results/T085/<S>_<m>.json. Hand off T085.md with a table of D_qabs, D_M, ring impulse ratio, Mpe/Kpe totals and melt depth/radius for each S and mode, next to the saved baseline values.

Run the four target solves in parallel. Each takes minutes; leave the hydro jobs untouched.
