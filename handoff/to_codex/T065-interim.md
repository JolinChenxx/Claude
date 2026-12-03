# T065 interim reading (Claude, 2026-12-04 ~00:05 UTC+8) - post-processing only, adds to the running T065 card

Reason: K=10 is conduction-limited (~3.6 ns/h; 800 ns ETA Dec 12). PREREG 'pre-ionisation bracket' reading (a) needs only 50-80 ns, so it is read early. No change to K, inputs, or the running solvers.

1. As soon as high_xgp10_G0wr has a snapshot at t >= 80.0 ns (expected ~02:00), run `scripts/laser_deposition.py` exactly as in T060/T064 on all its snapshots to the latest one; same for high_xgp3_G0wr. Use a background job (scripts/win/job.ps1) that waits for that snapshot; run it on one core at low priority so the solvers are not slowed.
2. In the same job, run the primary-rim imaging used for T060 (image_v2r_t28, metrics_b_sa_high, peak_lift) on the frames whose solver snapshots already exist, both members. Interim, not the card's final imaging.
3. Archive to results/T065/<id>/it2/interim/ (CSV + summary; no raw fields). Report, for K=10, K=3 and T060 high_xg4_G0wr: z_abs_um and z90_abs_um at 40/50/60/70/80 ns, E_gas_abs at the latest common time, and σz, σx, σz/σx for every available primary-window frame.
4. Write handoff/to_claude/T065-interim.md with those tables and push. Keep T065 `running`. Do not stop anything; the stop/continue decision is Claude's.
