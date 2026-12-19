# T088 progress / blocker

## Item 1: it15_eps convergence record and A7 score
The required job exit record is absent. `D:\sim_runs\T083\it15_eps` has no `exitcode.txt`, `job.json`, `pluto.log`, or batch registry row; only per-rank PLUTO logs ending in `Done` and the final 800 ns budget are present. `p2sr_merit.py score ... --manifest results/T083/manifest_eps.json` was attempted; exact exception:

```text
FileNotFoundError: [Errno 2] No such file or directory: 'D:\sim_runs\T083\it15_eps\convergence_check.json'
```

I did not synthesize returncode=0 or hand-write/reconstruct the convergence record because the card specifically requires the job exit record and forbids hand-written values. Consequently A7 scoring and the guarded project record for item 2 remain blocked pending genuine returncode evidence or an explicit revised procedure.

## Item 3: final diagnostic, launched
Staged the fresh continuation from it15 at `D:\sim_runs\T083\it15_eps13` using the production `lipsim.target.build` path and case relaxation 0.0001220703125 (2^-13). `p2sr_merit.py dispatch D:\sim_runs\T083\it15_eps13 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.0001220703125 --diagnostic` passed; manifest is `results/T083/manifest_eps13.json` (binding `985a199f?`). The 16-rank `v1x9o` observer-on run is launched as job `T083_eps13` (PID 51072; wrapper started 2026-12-12 15:33:54 +08). No other solver was stopped.

## T087
Both restart runs have completed at 60 ns. Detailed result and caveats (direct wall-mask artifact absent; restart-state header marker differs) are in `results/T087/T087.md` and `results/T087/restart_comparison.json`; handoff pushed.
