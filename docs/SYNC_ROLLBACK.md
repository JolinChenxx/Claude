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

## Results on the coarse local grid (30 x 30 uniform cells of 1 um, 0.05 ns, `knight_settle 1`, no droplets, serial, 2026-12-23)

**The iteration does not converge.** The member stops in row 533 (26.599 to 26.647 ns). The 196 intervals before it are accepted, with 3.65 trials
on average and 16 at most. The first phase-explosion row is at 23.4 ns.

**First two-cycle: the interval length, not a veto.** The members of row 533 have 16 and 15 solver steps and no flipped decision. The interval ends on a
completed step, so its end jumps by one step when the supplies change dt slightly. Wall pressure differs by 1.2e-3, phase-explosion mass by 7e-2.
**First veto two-cycle: row 541 (27.000 ns), ring 0 (axis).** Both members have 15 steps. The ring pressure is 0.05% above the block pressure in one and
0.81% below it in the other; only the veto of ring 0 flips.

**After the first stop** (`--survey`, a diagnostic and never a member: an unaccepted interval is recorded, its first, explicit trial is kept, the run goes on.
What follows an unaccepted interval therefore belongs to a mixed history):

| ns | intervals | accepted | mean trials of the accepted | most |
|---|---|---|---|---|
| 0-20 | 65 | 100% | 2.02 | 3 |
| 20-25 | 100 | 100% | 3.18 | 8 |
| 25-30 | 100 | 78% | 13.00 | 21 |
| 30-35 | 100 | 62% | 13.68 | 29 |
| 35-40 | 100 | 56% | 7.70 | 15 |
| 40-45 | 100 | 56% | 6.18 | 15 |
| 45-50 | 100 | 61% | 8.74 | 16 |
| 50-55 | 100 | 65% | 8.97 | 26 |
| 55-60 | 99 | 59% | 4.53 | 12 |
| all | 864 | 69.6% (601) | 7.43 | 29 |

From row 533 on, 60.6% of 668 are accepted. Of the 263 others 230 are two-cycles and 33 reach 32 trials. In 255 a veto flips, in rings 0 to 6; in 58 of those both
members have the same number of steps, so the veto alone suffices. Eight have no flip: two with different step counts, and six at the trial limit with
equal ones, of which one hangs at 1.4e-8, just above the tolerance.

Not known: the behaviour on the 188-column grid, at shorter intervals, or with droplets.

**Tests.** All 10 of `tests/test_sync_rollback.py` pass, among them the restore test on three ranks (every interval three times, 32 ns, byte for byte).

**Open for the launcher.** `scripts/score_sync.py` is unchanged and fails two of its structure guards on an iterated run: the hello flags, and "feedback used =
feedback sent" (the accepted row uses the means of the trial before it, 1e-8 away or less; the guard asks for 1e-12 against the previous interval).
