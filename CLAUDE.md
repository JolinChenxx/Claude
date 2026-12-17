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

## GPT accounts for all GPT work (user, 2026-12-17; supersedes the 12-16 8mq rule)
For daily patrols, code reviews (astra), Codex card execution and any other GPT work, use the **workstation DESKTOP-109C162** t3code (environment `bf40d498-1ee7-47ff-9ce7-813c1be2d442`):
1. **First choice:** "ChatGPT - junlin" (CJ), `providerInstanceId: codex_3b88f436-cdba-41bd-8c4c-c9a72b83db49`. This is the user's own account. Reviews run on gpt-6.3-astra, effort high, in a scratch workspace and read-only.
2. **Fallback:** "API - AI Pixel" (AA, the previous relay), `providerInstanceId: codex`.

Switch to the fallback only when CJ is unavailable: the thread fails, or reports a quota, usage or rate limit. In that case relaunch the same message on AA, and note the switch in docs/astra_reviews.md.

**Already moved to CJ on 12-17:**
- the main Codex thread bb6dbdd0;
- the card thread mcp:aaafb9e0;
- the 30-minute patrol thread.

The 8mq t3code (Junlin `codex_0297dc23…`, relay `codex`) is no longer the default. Use it only if 109C is unreachable.

## Working location (user, 2026-12-17)
- Do **not** write project files into the Sync folder (/Users/junlin/Sync/PlasmaPlume is an sshfs mount of the user's Mac Sync folder; it was emptied on 12-17 at the user's request after verification).
- Claude's working clone: **/home/alex82/work/PlasmaPlume** (local disk, shallow clone of ws; GitHub ws is canonical). Untracked user files (results/ppt_group_20261204, results/P1/ignition_before_after.png) and .claude/settings.local.json live only there.
- Handoff watcher: `bash scripts/watch_handoff.sh /home/alex82/work/PlasmaPlume 120 300` (run_in_background).
- Write to Sync only when the user asks.
- Compute: bvrop8c retired for new work (user, 12-17); all new runs go to 109C, filled as far as possible.

## Workflow
- Working branch `ws`. When Codex writes `handoff/to_claude/*` and pushes, Claude's session poller (`git ls-remote` on origin/ws, re-armed after every wake, plus a 4-hourly fallback) picks it up. The `handoff` workflow only lists pending handoffs and lints card status lines as warnings; it never fails, and it does not wake a desktop-app session.
- After being woken: `git pull`, read the handoff file and the matching report, review against the card's acceptance criteria, then (a) mark the card `done` and issue/unlock the next card, or (b) fix the code and reissue, or (c) go to the user for decisions that need them. Delete handled handoff files.
- Save quota: use the smallest context needed for each review. Do not reread the whole PLAN.
- Commits and PRs must not contain model identifiers.
