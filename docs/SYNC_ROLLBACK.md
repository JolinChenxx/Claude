# Iteration inside each coupling interval (branch sync-rollback, from 2126881a)

Registered next step if S3/S4 miss the limits (PREREG_v0 SYNC-1 R1 item 6; astra 1223-D line 13, 1223-G section 3 item 7, 1223-O step 3).
Live mode of S1-S4 only: no E1, no `wall_heat`, no `crater_table`. On with `rollback 1` in `lip_tables/sync.txt`; otherwise the solver and
the server run the code of the parent. No damping, no hysteresis, no fitted fraction, and the 8 ns window fallback is not here.

## One interval

```
solver steps   ... |s1 |s2 |s3 |s4 |s5 | next interval        interval = the steps s1..s5: from the first step that needs
rows              ^ row n needed              ^ row n+1         row n to the last one before the step that needs row n+1
trial 1        row n from the means of interval n-1 (the parent's explicit row)          -> means f1, transfers m1
trial 2        both sides back to the start of s1; row n from f1                         -> f2, m2
trial k        row n from f(k-1); accepted if (f,m)k = (f,m)k-1                          -> gas and target of trial k are kept
```

The clock is the parent's: intervals end on completed solver steps, no step is clipped, a step longer than a row takes several rows at once
(the interval then holds rows a..b, all recomputed with the same means).

**Accepted** when two successive trials agree to 1e-8 in relative L1 on the 24 rings (what lies beyond the last ring is a 25th entry), for each of:
wall pressure, transmission, surface laser energy, Knight kg and J, phase-explosion kg and J, condensation kg and J, wall heat J; both-zero
fields count as equal. And the decisions are the same: over-cap, veto and sonic-cap flags of the target per ring; per column whether Knight,
phase-explosion and condensation mass flowed; and the set of wall cells that turned solid or open.
**At most 32 trials.** Otherwise the member stops: `trial limit`.
**Two-cycle.** Trials k and k-2 agree, k-1 and k-3 agree, k and k-1 do not (same criterion). The member stops: `two-cycle`. `sync_twocycle.json` holds the
row, time, both members and the rings and columns whose decisions flip, `sync_twocycle.npz` every trial of that interval.

## What is saved, and where

| Side | State at the start of the interval |
|---|---|
| PLUTO, each rank, memory (`lip_rollback.c`) | `Vc` with ghosts; `g_time`, `g_dt`, `g_stepNumber`, `Dts`, first/last-step flags |
| `lip_glue.c` | all budgets `B*`, parcels (launch time, launched and current mass), `drop_done`, `I_cell` (feeds the next step's T_e), output fields |
| `init.c` | applied wall time, wall mask, handed-over/unplaced/refilled ledgers. The geometry cache of `solid_w` is keyed by time only and is dropped |
| `lip_sync.c`, `lip_gasbins.c` | running sums, weight, step count, span; open 0.5 ns bin |
| server (`sync_server.py`) | T, H, melt history, energy books, crater; per interval the settlement, which stays the same in all trials |

`Uc`, flags and the RKL stages are rebuilt from `Vc` in every step. The step starts from the state before the enclosing hydro step, so the
first half of an even (hydro first) step is repeated too.

**Files.** A trial writes nothing. If an output, an analysis record or a gas bin falls inside an interval, the accepted trial is run once more with
writing on. It must reproduce the accepted sums byte for byte, otherwise the run stops: a restore check in production. PLUTO's log keeps the lines of all trials.

## Protocol

Hello flag 4. Requests of type 1 and 2 are unchanged and are sent once per accepted interval, so `sync_journal.bin`, `sync_ledger.csv` and `sync_rings.npz` keep their
format and hold accepted trials only. (The journal's reply for row n is the accepted row, not the first one served.) New:

```
trial    as a request with type=3, n = last row of the interval | i4 first row, i4 trial | u8 signature of the wall transitions
reply    "LIPSYNC1" i4 status, i4 n, i4 nr, i4 nf | i4 again | rows first..n if again = 1
status   2 two-cycle, 3 trial limit
```

The next request of type 1 or 2 must repeat the accepted trial's means and sums byte for byte. `sync_trials.csv` has one line per trial: row, trial, end, steps,
differences per field, flipped rings.

## Budgets

The accepted trial is one gas history and the target step that fed it, with its row computed from the trial before (1e-8 away). Nothing is recomputed
after acceptance, so the debit of the target and the source the gas received are the same row, as in the parent. The Knight settlement stays explicit as registered: row n
books what the accepted intervals before it left open, fixed during the iteration. All ledger limits stay.

## Cost

At least two trials per interval, plus one pass for intervals with output (0.5 ns records: 1 in 10 at 0.05 ns, 1 in 80 at 0.00625 ns). The parent's time is
multiplied by the mean number of trials. Copying the state is one array copy of `Vc` per trial. Measured numbers: section Results.
