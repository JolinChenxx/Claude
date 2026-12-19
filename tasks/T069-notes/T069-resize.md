# T069: controlled replacement authorized (2026-12-06 ~21:05)
- **Authorized:** stop the named T069_v3r production job (8 workers) and replace it with 16 + 16 workers (T060 and T061 runs), on the current ws revision. Recomputing the unsaved snapshots is accepted.
- **Limit:** 64 physical cores. T071 B/C G0wr keep 16 + 16 ranks and priority; T069 gets 32 workers. Nothing else changes.
- **Delete nothing.** If the old job left partial outputs, keep them in a separate folder (e.g. `..._superseded_2105`) and write the new outputs to the card's directories.
- **Later:** when a T071 chain sits between iterations, do not resize T069 (fixed pools); instead start that member's next iteration as soon as possible. The C G0wrr rerun waits for my instruction.
