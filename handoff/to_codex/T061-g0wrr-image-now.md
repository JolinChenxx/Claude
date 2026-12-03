---
card: T061
---
high_xg4_G0wrr has slowed sharply near 620 ns (dt 7.0e-4 ns, Nrkl 63; about 4 ns/h). The adoption check pre-registered for this member (PREREG "T061") needs only the primary window, plume 80–300 ns = solver ≤ 338 ns, which the existing snapshots already cover.
1. Start its image_v2r_t28 set now, on the snapshots that exist (frames up to the latest snapshot), with as many free workers as possible. Run shock_track and emission_layers on the existing snapshots in parallel. Archive under results/T061/high_xg4_G0wrr/it2/ as usual, mark the solver as still running, and write handoff/to_claude/T061-g0wrr-images.md when the set is pushed.
2. Do not stop the solver. Diagnose the slowdown from pluto.log around 560–621 ns:
   - dt, Nrkl and the "lip vmax" line (location, rho, T, |v|) every ~5 ns;
   - the count and location of ConsToPrim warnings;
   - the cell that sets dt (hydro against RKL: does dt follow the conduction limit?).
   Report it in tasks/T061.report.md.
3. Also run shock_track for T060 xc4/x4 and T061 xgb4/wfxg4 when cores allow. Their shock verdicts are pending.
