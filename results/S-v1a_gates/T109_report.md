# T109 report

Engineering verification, unscored. Source snapshot ws be0846f7. The single Windows MPI PVTE+TC/RKL build used the T106/T108 recipe and linked wall_move.o. Executable SHA-256: 3c979ec4ac05344424615263f06a17c138332715b66d4f45359e6b9200877560.

All three unpacked v2b wall table hashes matched the card. Full hashes are in D:\sim_runs\T109\verified_tables.txt. All cases use the archived it15 setup and 16 x 1 ranks. Raw runs and replay streams stay under D:\sim_runs\T109.

The latest task message specified rplR2, then the three dry runs, then ctrlW800. The queue uses that ordering, with dryF_pc2 first among the dry runs. Before each launch it samples the Windows idle-process rate and checks the larger of measured occupancy or the initial external load plus 16 slots for every active T109 run. The next run is held if reserving another 16 would exceed 90% of 128 logical CPUs.

T108 ctrlW rank 1 logged the same ConsToPrim warning at step 3649, stage 3, cell [3,5] as T108 rplR. No other rank showed a ConsToPrim warning in steps 3640-3658 in the checked ctrlW logs.

## Interim replay result

rplR2 exited 1 after 504.1 seconds. Rank 1 reported a covered active floor ring (i=4) at 29.0591 ns, the same abort as T108 rplR. All 16 rank logs contained zero straddle records, for zero logged redirected mass. Both rplR2 and T108 ctrlW logged the same ConsToPrim warning at step 3649, stage 3, cell [3,5]. rplR2 wrote only the initial DBL, so a 40 ns field comparison is unavailable.

| Budget row | t (ns) | M_src (kg) | E_src (J) | M_Cu (kg) |
|---|---:|---:|---:|---:|
| rplR2 last | 28.99933 | 9.4077053424e-15 | 1.3773187980e-08 | 9.4059975924e-15 |
| T108 ctrlW at matching logged time | 28.99933 | 9.4076135439e-15 | 1.3772133433e-08 | 9.4059123966e-15 |
| T108 ctrlW last | 40 | 5.9442112289e-14 | 3.8366454185e-09 | 5.9439408010e-14 |

The [rank-log excerpts](T109/rplR2_diagnostics.log) include the replay messages, ConsToPrim lines, and final 30 lines of every rank log with a warning. dryX_pc2 was already launched at 07:24:59 +08:00 and ctrlW800 started in the following slot at 08:27:14 +08:00. Both were running at the queue check.

## Abort diagnostics from the original runs

- **dryF_pc2:** Ranks 4 and 5 independently logged PrimToCons energy NaNs at the abort. Neither printed a stage, cell index or coordinates, and there were no ConsToPrim warnings on any rank. The last committed epoch is step 15672 at 45.1327293516 ns. The NaN cell's geometry classification is unavailable.
- **dryX_mC2:** Rank 2 first warned at step 46957, stage 25, at local cell (4,13), (r,z) = (12.75,2.625) um. At step 47045, stage 3 it reported negative energy and then an energy NaN at that cell. In the committed frame 84 the cell was fluid and face-adjacent to solid in both the raw VOF mask and reconstructed union. Its state did not change at the last epoch. The committed epoch time was 84.1007025080 ns.
- **T107 comparison:** dryF_pc hit negative energy followed by an energy NaN at step 27866, stage 10, at (11.75,3.375) um, rank 1. The dryX_mC2 failure is 1.0 um farther out and 0.75 um lower. The dryF_pc2 failure lacks coordinates for a spatial comparison and originates in PrimToCons.
- The case directories contain the final 80 lines per aborting rank, all original ConsToPrim messages, the last three phase-1 wall epochs (solid counts reconstructed from the run's wall table and control crater), and dt for the final 50 steps inferred from consecutive epoch start times. The aborting step has no following epoch, so its dt is unavailable from the original logs. No LIP_LIM kind was logged within those 50-step windows.
