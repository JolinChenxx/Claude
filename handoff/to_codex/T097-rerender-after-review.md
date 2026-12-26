# T097: re-render the final set after the astra 1215-B review, and archive the full X_L12 log (owner: codex) — status: ready
Pull ws first. The renderers changed:
- F3-all now shows the raw 1 ns samples as primary;
- F1 has a larger window;
- the F2a label is fixed;
- F3, F4 and F5 have new notes and times.

1. **Archive the full workstation X_L12 log.** Copy `D:\sim_runs\T094\range\X_L12\crown.log`, which is complete to 800 ns, over `results/T094/preview/X_L12/crown.log`. Also add its `pieces_*.dat` files. Then run:
   ```
   python scripts/spatter_metrics.py "X 0.25=results/T094/preview/X_L11/crown.log" "X 0.125 ws=results/T094/preview/X_L12/crown.log" "F 0.25=results/T094/preview/F_L11/crown.log" "F 0.125 cloud=results/T094/cloud_F_L12/crown.log" > results/T094/prereg_metrics.md
   ```
2. **Re-run exactly the three T096 commands**, into results/T094/final, in the PATH-cleaned, activated env. Repeat the post-steps:
   - rename `F3_spatter_top.png` → `F3_spatter_top_dx0.25.png`;
   - make sure the F2a from the first command (with `--fields`) is the one kept; the second command has no `--fields`.
3. **Commit, push, and write `handoff/to_claude/T097.md`** with:
   - the PNG list;
   - the content of `prereg_metrics.md`.
