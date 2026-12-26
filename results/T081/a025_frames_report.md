# T081 a025 — T078 r3 it16 versus it15

- Solver, strict band-b SA imaging and shock extraction exited 0; 29 image frames match all S4 times and the shock track reaches 800 ns.
- The figures compare S4, matched T060, reference T078 r3 it15 and trial T078 r3 it16. All simulation rows use strict Stark, subpix 1, 500 um defocus, +28 ns and their own gain at 300 ns.
- Shock log-RMSE improves from 0.096 to **0.088** (21 points); early light log-RMSE is **0.26** vs 0.25. L730/L300 moves from 0.201 to **0.176** (S4 0.107), but 300–630 ns decay time increases from 253 to **262 ns** (S4 182 ns).
- Saturation at 150/160/180/200/250 ns: **520 / 360 / 0 / 0 / 0**, versus 480 / 284 / 84 / 0 / 0 in it15.
- A3 merit falls from 0.04903996956 to **0.04485471625** (−8.54%); ledger passes, but same-run absorbed-energy mismatch is **+5.76%** and same-run pressure relative L2 is **0.4601**. This is not convergence or an acceptance decision.
- T078 it17 is already running speculatively; the it18 launch hold remains in place.

See `scorecard_a025.md`, `a025.json`, `a025_convergence_check.json`, and `a025/` for the archived metrics, provenance and shock track.
