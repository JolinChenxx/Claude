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
- **`knight_settle 1`** (S0, S1, S2; off by default). Gas and target evaluate the same back-pressure law on different samples, so their
  Knight masses differ. The gas transfer is authoritative. Step n+1 adds, per ring, the gas transfer up to `t_to` minus the predicted debit
  at the same time minus what was settled before: mass to `E["mass"]`, its L_v to `E["vap_latent"]` and out of the surface balance.
  The last interval cannot be settled; it is listed (`knight_outstanding_kg`), as is mass beyond the last ring.
- **Checks.** One invalid sample stops the run before averaging. The server verifies that intervals are contiguous and positive, row
  times, step counts, column tiling (each column has one owner) and radii. A repeated mean is marked `held`. Sends and receives time out.
- **Failure.** Unreceived rows are NaN. Socket errors, NaN, out-of-range feedback, a wholly solid column or a wrong row stop all ranks. No restart.
- **`rollback 1`** (off by default): the iteration inside each interval, docs/SYNC_ROLLBACK.md.
- **Output** in `source/`: the files of build.py with the feedback actually used; `sync_ledger.csv` (per interval); `sync_rings.npz` (per
  row and ring: transfer, settlement, over-cap energy available, veto, retained energy); `sync_journal.bin` (every message);
  `crater_knots.bin`. In `run/`: `gasbins.bin`, 0.5 ns bin means of pre-source pressure and transmission per column with exact step
  overlap. It is written whenever `lip_tables/gasbins.txt` exists, also without coupling.

**Energy references.** Gas energies count from atomic Cu gas at rest; the target counts from solid Cu at T_0. Liquid at T_b is
h_c = 5/2 k T_b/m - L_v on the first scale and H(T_b) on the second, so solid Cu at T_0 is s = h_c - H(T_b) = -5.19 MJ/kg on the gas
scale (the cohesive enthalpy). A mass m given to the gas with energy e per kg gains e - s on the target's scale, while the target
pays only its latent debit q. The rest, E_ref = m (e - s) - q, is what the frozen target model does not debit: the sensible heat of
the removed liquid (H(T_b) = 1.39 MJ/kg; the 1D grid does not recede), superheat and flow energy. It is booked as `reference_J`
(Knight, phase explosion; condensation: energy removed above solid at T_0), never added to the debit. In the coarse test at 45 ns
the phase-explosion term is 9% of the energy the target absorbs.

## Runs (`python scripts/win/run_sync.py --archive <it15 dir> --exe <pluto.exe> --out <new dir> --mode ...`)

| mode | what must hold |
|---|---|
| `G2 --tstop 60` | no sync.txt, archived tables: header and all 121 records before 60 ns byte for byte, then one terminal record |
| `G1 --tstop 60` | rows served from it15's feedback, archived crater.txt: same prefix; every replayed field identical |
| `live --tstop 60`, also `--dt-ns 0.025` | G3: ledgers of `scripts/score_sync.py` (add `--knight-settle` as in the members) |
| `S1`, `S2`, `S0` | 0.05, 0.025, 0.05 ns (S0 on the defective build), knight_settle on, tstop of the archive; same ledgers |
| `replay --from <S1 dir>` | S1's recorded source and crater knots without coupling: same gas (criterion 2) |

`python scripts/score_sync.py <S1 dir> <S2 dir>` gives the R1 comparison. On 109C: `.\scripts\win\start_sync.ps1 -Mode S1 -Archive ... -Exe
... -Out ...` (one-shot task). it15 was made without the prototype of `lip_T_from_prim` in parabolic_update.c: G1, G2 and S0 need the
build of the commit before the tip, S1 and S2 that of the tip, each in a new `--out` folder. `build_pluto.py` records how the object file
reads the function (int or double); the launcher checks this record and the hashes, and refuses the wrong build.
