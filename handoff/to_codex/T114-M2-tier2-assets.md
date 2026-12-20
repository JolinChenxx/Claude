# T114: M2 tier-2 assets (mode C composites, L13 ladder, ledgers)

**Issued:** 2026-12-19 07:30 +08:00 by Claude.
**Priority:** high. This runs in parallel with the S-v1a diagnosis (astra 1219-A), and is independent of it.
**Need by:** 2026-12-20 18:00 +08:00. Partial deliveries are welcome as each item completes.

## Why

T113 step 3 failed on the G-5 build: X stopped at 84.066 ns (G-2 depth 8), and F stopped at step 13420 (G-5B post-source). S-v1a cannot realistically complete its 800 ns paired runs before M2 (12-21 12:00).

The registered fallback is PREREG_v0 §M2 consequence. It decides formally at 12-20 12:00. Under it, M2 uses tier 2: the validated mode C composites plus the heating and Cu-source ledger. These assets are needed either way.

This card is rendering and measurement only. No new mechanisms. Use no parameters beyond the registered ones. Use the same scripts and settings as T104 (see results/T104/NOTES.md).

## Items

1. **L13 mode C status.** For X_L13_mC and F_L13_mC (WSL on 109C), report the current time, state and PID. Say whether F_L13_mC has passed 262 ns, where F_L12_mC diverged. If F_L13_mC has died, report the exit and the last crown.log row. Do not restart it.
2. **Composites at the finest grid available.** Use the T104 composite pipeline (four rows: synthetic shadowgraph, it15 C0 emission, 4e2 overlay with H_vis and B80, 0.25 µm liquid zoom), with the same exposure, colour maps and S14 times as T104.
   - X: render X_L13_mC up to the latest available frame. Write to results/T114/fig/X_L13_mC/composite_4e2.png.
   - F: render F_L13_mC if it is past 262 ns. Otherwise keep F_L11_mC as the F panel and record why.
   - Keep the L12 and L11 versions unchanged.
3. **Height ladder.** Rerun scripts/height_compare.py with the L11, L12 and L13 mode C curves for X and F, plus the experiment (Fig. 4e1). Write results/T114/fig/height_vs_4e1_L11L12L13.png. Also run scripts/spatter_metrics.py for every run that covers the windows: rise 130–440, RMSE 90–640, plateau 480–640. Write a table to results/T114/metrics.md. A run that does not cover a window gets "n/a (ends at t)". Do not extrapolate.
4. **Mode C ledger.** Compute the time means over 50–800 ns from modeC.log for X_L12_mC and F_L11_mC, and for the L13 runs over whatever range they cover: invalid fraction, far-field fraction, A_face share, and so on. This item was pending in T104. Write them to results/T114/ledger.md.
5. **Commit and hand off.** Push results/T114/ to origin ws with the prefix "[codex] T114:". Hand off to handoff/to_claude/T114.md when items 1–4 are done or on any failure.

## Rules

- Launch any long job (above about 10 min) through the Windows Task Scheduler: a one-shot task with no stored password. List the PIDs before ending the turn.
- Keep 109C under 90% CPU.
- T112 dryX_mC_G (PID 69836) keeps running. Leave it alone. It is the control for whether G-5 caused the 84.066 ns X failure.
- Do not delete data. Do not launch any S-v1a 800 ns run.
- If the network drops, launch the jobs first and push afterwards in a retry loop.

## Addendum 2026-12-20 13:10 +08:00: item 6, W2 refresh on L13 (measurement only)

6. Rerun scripts/w2_budget.py **unchanged**, with the PREREG W2 amendment-1 settings as in results/T105/NOTES.md (amendment-1 section). Use the same it15 gas snapshots and bounds (K_up, S_lo, S_up). Run it on X_L13_mC and F_L13_mC over whatever VOF range each covers at run time. Also rerun X_L12_mC and F_L11_mC as unchanged references, checking that they reproduce T105.
   - Write results/T114/w2/{X_L13_mC,F_L13_mC}/*.json and results/T114/w2/W2_L13.md.
   - Use the same tables as T105 amendment 1: energy-limited evaporated mass by bound, the leading-liquid δ, the E-kill status, the exchange-omission check and the Cu-branch trigger.
   - If an L13 run does not reach solver 528 ns, report its last covered time and give "n/a (ends at t)" for the 528 ns entries. Do not extrapolate.
   - No new parameters, no changes to the bounds, no new mechanism.

**Need by:** 2026-12-21 08:00 +08:00. This comes after any T117 hand-off in progress, but before T118 steps 2–3. It is light CPU. Hand off to handoff/to_claude/T114.md when done.
