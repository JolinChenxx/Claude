---
id: T061
title: v1x4 growing-crater robustness: G0wrr convergence (16 ranks), crown breakup and measured waveform (12 ranks each); 800 ns, images + diagnostics
owner: codex
status: running
started: 2026-12-03T00:31:21+08:00
depends: [T060 build_v1x4]
milestone: D2
est_time: 3 runs, about 8–10 h in parallel; imaging about 7 h
priority: medium (below the imaging of T060 high_xg4, which keeps first claim on free cores)
---

## Background
PREREG_v0, "T061". The user reports the workstation CPU at about 30% and wants it fully used overnight. These members use the existing build_v1x4 (no rebuild) and the same case files as T058b/c/d.

## Steps
1. Start `python -m lipsim.batch configs/batches/T061.yaml` now, with PYTHONPATH=src. It needs 40 ranks.
   - T060 high_xg4's imaging and diagnostics keep first claim on free cores when it ends (T060-priority-answer).
   - Together with T060 and the imaging, about 70 of the 76 cores in use is fine.
2. Run the T060 Cu-closure checks at 100/200/300/800 ns, with the same stop rule (|M_Cu − M_src| > 5% stops that run; write the handoff).
3. When each run ends, run imaging and diagnostics as in T060. Archive to results/T061/<id>/it2/. Use the rim +28 ns set first for every member.
4. Report in tasks/T061.report.md, with the same tables as T060. Then write handoff/to_claude/T061.md.

## Acceptance
- The runs reach 800 ns with rc 0.
- Cu closure stays within 1%.
- The images and diagnostics are present.
- Reading as in PREREG "T061".
