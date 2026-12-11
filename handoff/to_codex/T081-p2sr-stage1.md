# T081 — P2-SR Stage 1 trials from T078 r3 it15 (owner: codex) — status: ready

User direction 12-11: T078 r3 it15 is the reference; the goal is a converged coupling. See PREREG_v0 §P2-SR + amendment A1, and docs/DECISIONS.md 18:40.

1. **Stop (superseded; keep all data; log the reason "superseded by user direction 12-11 18:40 / P2-SR A1" in STATUS):**
   - T077 r25 it16 (v1x7);
   - T079 x9 replay.
2. **Seed merit now (cheap).**
   ```
   python scripts/p2sr_merit.py <T078 r3 it15 run dir> --json results/T081/seed_it15.json
   ```
3. **Trials.** Each is a fresh v1x9 (91561f30) continuation from the T078 r3 it15 run dir, identical to how it16 was launched, except for picard_relax. Use 16 ranks each and run to 800 ns.
   - α = 1/2: new dir `T081_a050`.
   - α = 1/8: new dir `T081_a0125`.
   - α = 1/4: the running T078 r3 it16 IS this trial. Keep it running.
4. **T080 Stage 0** takes the next free 16 slots, after the stops in step 1.
5. **After each trial finishes:**
   - `python scripts/p2sr_merit.py <trial dir> --json results/T081/<name>.json`;
   - strict v3_rim_kz imaging + frames in the usual layout, with a **T078 r3 it15 reference row** in place of T075 it10;
   - scorecard;
   - handoff `T081-<name>.md`.

   Do NOT launch any further iteration; I decide acceptance.
6. **If p2sr_merit.py raises** (support/guards), hand off to me with the message. Do not work around it.

T075 untouched.

## Update 2026-12-12 04:40 (UTC+8): A7 (supersedes the A6 scoring instructions)
- Pull ws. A7 adds `record_sha256` to every score record, and `decide` rejects records without it. Re-score with A7 the seed (it15), it16 (α=1/4), α=1/2 r2, α=1/8 r2 and it17, each with its `_a6` manifest. Write the outputs to `results/T081/score_<name>_a7.json` VERBATIM: redirect stdout, no hand editing.
- If a trial's hydro run is unusable, use `python scripts/p2sr_merit.py invalid <dir> --manifest <m> --reason "<why>"` instead of a score.
- Build `results/T081/chain_a7.json` by copying the A7 records verbatim. Use the round 0 base = seed, with every finished α. it17 belongs to round 1 with base it16; include it there only if `decide` accepts it16. Run `decide` and save its stdout to `results/T081/decide_a7.txt`. This is NOT an acceptance yet: I accept after astra 1211-N verifies A7.
- Image α=1/2 r2, α=1/8 r2 and it17 (strict v3_rim_kz, it15 reference row) if not already done, and hand off.
- Diagnostic (cheap, no hydro): for it15 and it16, reconstruct F_p − x_p on the target grid exactly as `score` does. Report N(t)=Σ_r(F_p−x_p)² and D(t)=Σ_r F_p², their cumulative fractions below 30 ns and after it, the early/late pwall_rel_l2, and the annulus-time-weighted version with the top-5 contributing rings. Write the results to `results/T081/pwall_defect_split.md`.
- Still no new dispatch. Free cores: none needed until I decide.
