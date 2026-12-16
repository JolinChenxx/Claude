# CLAUDE.md: Instructions for cloud-side Claude

Project: reproduce, through simulation, Fig. S4 in the supplementary material of Chen et al., Laser Photonics Rev. 2025, 19, 2400388 (plasma plume emission from high-fluence ns-laser ablation of Cu). Planning: `docs/PLAN.md`. Collaboration protocol with workstation Codex: `AGENTS.md`.

## Communication
- Always reply to the user in Chinese (用户要求，2026-11-16).

## Roles
- Claude (cloud, ephemeral container, 4 cores): writes `src/`, verification tests and analysis scripts, issues task cards under `tasks/`, reviews `tasks/*.report.md` and `results/`, decides the next step. Do only light tests in the cloud. Heavy computation always goes to the workstation as a card.
- Codex (Windows workstation, 76 cores / 256 GB): runs the cards with `owner: codex`.
- User: makes decisions at milestones. Keep their involvement to a minimum.

## Standing authorizations
- Stopping workstation runs that are failing, stalled or superseded is Claude's decision (user, 2026-11-18, docs/DECISIONS.md). Never delete data; record the reason; tell the user at the next report.

## Reviews on the 8mq workstation (t3code, user 2026-12-16)
The DESKTOP-8MQBTK5 t3code server has two Codex provider instances. For any astra review, or other Codex thread Claude launches there:
1. **First choice:** `providerInstanceId: codex_0297dc23-8373-4ded-8a16-451302c9c836`, display name "ChatGPT - Junlin账号". This is the user's own account.
2. **Fallback:** `providerInstanceId: codex`, display name "Codex". This is a relay API.

Use the fallback only when the Junlin account is out of quota: the thread fails, or reports a quota, usage or rate limit. In that case relaunch the same message on the fallback, and note the switch in docs/astra_reviews.md.

## Workflow
- Working branch `ws`. When Codex writes `handoff/to_claude/*` and pushes, Claude's session poller (`git ls-remote` on origin/ws, re-armed after every wake, plus a 4-hourly fallback) picks it up. The `handoff` workflow only lists pending handoffs and lints card status lines as warnings; it never fails, and it does not wake a desktop-app session.
- After being woken: `git pull`, read the handoff file and the matching report, review against the card's acceptance criteria, then (a) mark the card `done` and issue/unlock the next card, or (b) fix the code and reissue, or (c) go to the user for decisions that need them. Delete handled handoff files.
- Save quota: use the smallest context needed for each review. Do not reread the whole PLAN.
- Commits and PRs must not contain model identifiers.
