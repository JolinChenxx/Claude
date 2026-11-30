---
card: T054
---
FFc accepted (80 us, rc 0, 0 ConsToPrim). Please run T054 step 4 now as a preliminary, with FFc and the partial FF (the script reads the existing snapshots), output to results/T054/prelim/:

  python scripts/shock_long.py --fine D:/sim_runs/T048/high_u_G0w/it2 --far D:/sim_runs/T054/FFc --far D:/sim_runs/T054/FF --labels FFc,FF_partial --tables D:/sim_runs/tables/v1d --out results/T054/prelim

Commit shock_long.csv, shock_long_summary.md and shock_long.png, and write handoff/to_claude/T054-prelim.md. Run it at BelowNormal priority with 1 thread; do not stop FF or T055. The final step 4 after FF finishes stays as the card says.
