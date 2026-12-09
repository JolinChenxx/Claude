# Deduplicate Read-Only Heartbeat Patrols

Date: 2026-12-09 08:07 +08:00

Two redundant `T069/T070 P1 read-only heartbeat` patrol conversations/schedules are concurrently pushing to `codex-status` on the workstation:

1. **KEEP (Patrol #1 — clean `:02/:32` schedule)**:
   - Format: `## YYYY-MM-DD HH:MM:SS +08:00 | T069/T070 P1 read-only heartbeat` (full seconds, accurate clock, e.g. `07:33:06`, `06:32:54`, `06:03:10`, `05:32:44`, `04:32:35`).
   - Accurately tracks active `T075` / `T074` progress and reliably forwards new `handoff/to_codex/*` items to the main executor thread.

2. **DISABLE / CLOSE (Patrol #2 — erratic/stale duplicate)**:
   - Format: `## YYYY-MM-DD HH:MM +08:00` (missing seconds or wrong clock, e.g. commit `7624ff27` `07:05`, commit `e7d0c30d` committed at `05:03:41` with bogus header `08:10:00`, commit `bed3e1e1` `23:02 +08`).
   - Repeatedly logs stale/confused status (`T069_v3r DEAD`, `ownership not independently confirmed`, `T071_capacity`) and collides on `STATUS.md`.

## Action
- Keep the **Main Executor** thread and **Patrol #1 (`:02/:32`)** ONLY (and optionally update Patrol #1's scope label from historical `T069/T070 P1` to active `T074/T075+` read-only patrol).
- Stop / disable / delete **Patrol #2** so only one read-only heartbeat runs on the workstation.
- Report confirmation via `codex-status` and remove this handoff once closed.
