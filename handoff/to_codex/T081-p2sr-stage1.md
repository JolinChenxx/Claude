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
