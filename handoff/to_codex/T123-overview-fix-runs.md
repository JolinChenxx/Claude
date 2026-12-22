# T123: remove the 200 K table clamp from the gas fields, and resume the two-way work (URGENT, target 18:00 +08:00)

Issued 2026-12-22 16:30 by Claude. The user has freed 109C and asked for these fixes. The automation pause is lifted for the jobs in this card only. Limits: 90% CPU cap, never use C:, do not touch PIDs 1202/6982 or the Cu MD project. Ask before any deletion.

## Job A (first): it15 continuation on the G-4 extended tables
- Purpose: the overview figure shows cold on-axis Cu gas clamped at the old 200 K table edge. Compute those states instead of clamping them.
- Everything is it15 except eos/opt/transport tables, which become the T111 extended set (strict superset, old nodes bitwise identical). Same target source, crater table, ZERO-height crown (sha ad8569955a...), pluto.ini, grid.
- Start from the last it15 .dbl dump that precedes the FIRST clamp or T_CUT_RHOE repair of the original run (census: about 125 ns solver). Verify "no earlier clamp" from the logs; if it fails, take an earlier dump. If no dump qualifies, start from t = 0 and say so.
- Use the v1x9 production executable if it reads the extended axes unchanged. If not, use the oldest accepted later build with the moving wall disabled whose disabled path is proven identical, and say which.
- Preflight: input hashes against it15; a short overlap check: up to the first cold state the continuation must equal the original run (report max difference).
- Run to 800 ns. Pick the fastest tested layout (np32 was 3.34 h for a full run); change of layout gives 2-5% differences in units of the defect, so state the layout.
- As each time passes, export in the exact T100 npz format to results/T123/gas/: solver 178, 228, 238, 278, 328, 358, 528, 788 ns. 228 ns is needed FIRST; push it at once.
- Report min T, number of cells below 200 K, number of repairs, and max |difference| from it15 in shock track and energy.
- This is a table-range correction of the reference, not a new iterate. No tuning.

## Job B (in parallel): resume T119 at the recorded point
Run the remaining step 4 tests (integrated arithmetic, late-source, dump-14, H.1 isolated), then prepare the diff package and send it to astra for review. If astra clears it, run the registered 46 ns gates. The 800 ns two-way pair stays held until that clearance. Hand off each milestone.

## Job C (read-only)
List every archived moving-wall (gas sees the liquid) run: T107 dryX_pc (800 ns) and dryX_mC (487 ns), T109, T112, T117. For each: build, table version, last time, known defects, and whether fields at 178/228/328 ns exist. No plots.

Hand off via handoff/to_claude/T123.md; push partial results as they appear.
