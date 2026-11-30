---
id: T052b
title: Crater + crown collimation, waveform member (v1rswfx_high on G0w, 800 ns), in parallel with T052
owner: codex
status: blocked
started: 2026-11-30T15:02:55+08:00
depends: []
milestone: D2
est_time: run ~2 h at 16 ranks (T052 rate); imaging ~1 h
---

## Background
PREREG_v0 "T052b waveform member". It uses the T052 build build_v1x (already built and tested). The workstation has idle cores, so run it in parallel with T052 without waiting.

## Steps
1. `git pull` on ws, then run `python -m lipsim.batch configs/batches/T052b.yaml` in the background with PYTHONPATH=src. Check pluto.ini for CROWN_ON 1 and that lip_tables/crown.txt is present, as T052 step 2.
2. Imaging and diagnostics as T052 step 3. Archive to results/T052/high_wfx_G0w/it2/.
3. Write tasks/T052b.report.md with the T052 table, compared against T048 high_wf_G0w (same image sets), and the ConsToPrim counts split by location as in T052 step 6.
4. Write handoff/to_claude/T052b.md and push. The T052 and T052b handoffs may be combined.

## Acceptance
As T052.
