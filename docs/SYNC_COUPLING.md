# Step-synchronous target–gas coupling (branch sync-v1x9)

On only when `lip_tables/sync.txt` exists; without it the solver is v1x9. The target model is unchanged and runs in
`lipsim.target.sync_server` (127.0.0.1). PLUTO rank 0 fetches one source row per target step and broadcasts it, so one run
replaces the Picard iterations.

```
target rows   n-1 ------------------ n ------------------ n+1        t[n] = n dt  (dt = 0.05 ns)
solver steps   |s1 |s2 |s3 |s4 |s5 |s6* |s7 ...
               request n ^ (first step with t+dt_s >= t[n-1])         request n+1 ^ (s6*, the step that reaches t[n])
feedback used for row n+1: dt_s-weighted mean over the completed steps since request n (here up to the end of s5)
source used in a step:     linear between rows n-1 and n; PE as cumulative differences over [t, t+dt_s] (as v1x9)
```

- **Lag.** Row n+1 is explicit: it sees gas states up to the last completed step before t[n]. The step that crosses t[n] is not
  split: its whole weight goes to the next interval (`t_from`, `t_to` in the ledger). The solver step is never clipped.
- **Feedback.** Transmission, and the pre-source pressure of the first exposed gas cell (covered floors included; the legacy
  Analysis writes a later value there). The map to the rings is build.py's: linear, axis clamp, 1 and 0 outside.
- **Start.** Row 0 is zero in every field (Ts and A too), as in every archived table. Row 1 precedes any sample and uses
  trans = 1, pwall = 0, which build.py also uses before its first sample.
- **End.** A `final` message closes the ledgers at tstop. Within a run the target is debited up to t[n] while the gas has
  received the source up to t: the difference is the outstanding debit. Heat of the last interval is not returned.
- **Crater.** D(t), R(t) come from full-length arrays (one knot per row), not from the 4096-line crater.txt reader. With
  `crater_table 1` (G1) the archived crater.txt and its reader are used instead.
- **`wall_heat 1`** (off by default; a separate variant): conductive gas-to-wall heat plus condensation heat, conservatively
  mapped to the rings, enters the surface balance one interval later (`E["gas_heat"]`). Condensed Cu is taken as liquid at T_boil:
  heat = energy removed from the gas - m (5/2 k T_b/m_Cu - L_v). Heat falling beyond the last ring is lost (ledger).
- **Failure.** Unreceived rows are NaN. Socket errors, NaN, negative feedback or a wrong row stop all ranks. No restart.
- **Output** in `source/`: the files of build.py with the feedback actually used, `sync_ledger.csv` (per interval: Knight and PE mass
  given to the gas and debited from the target, wall heat, condensation, fluence-weighted transmission, blocked time
  fraction), and `sync_journal.bin` (every message, with the per-column values).

## Gates (`python scripts/win/run_sync.py --archive <it15 dir> --exe <pluto.exe> --out <new dir> --mode ...`)

| gate | command | what it checks |
|---|---|---|
| G2 | `--mode G2 --tstop 60` | no sync.txt, archived tables: budget.csv equals it15's prefix byte for byte (hooks inert) |
| G1 | `--mode G1 --tstop 60` | rows served live from it15's recorded feedback, archived crater.txt: same prefix, `replay_max_abs_diff` 0 (transport, timing, target code) |
| G3 | `--mode live --tstop 60`, again with `--dt-ns 0.025` | live coupling at both intervals: ledgers close, lag effect measured |

Members of PREREG_v0 SYNC-1: `--mode S1` (0.05 ns), `S2` (0.025 ns), `S0` (0.05 ns, defective build), tstop from the archive. Each run
has its own port, server and folder. On 109C: `.\scripts\win\start_sync.ps1 -Mode S1 -Archive ... -Exe ... -Out ...` (one-shot
task SYNC_S1).

it15 was made without the prototype of `lip_T_from_prim` in parabolic_update.c. G1, G2 and S0 need the build of the commit before
the tip (it keeps that file as it was), S1 and S2 the build of the tip. The launcher reads this from the source next to the
executable and refuses the wrong one.
