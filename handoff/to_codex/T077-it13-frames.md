# T077 it13 / it13b: frames first + Picard gate (PRIORITY over the remaining A/B variants)
it13 primary and r25 hedge both reached 800 ns. 16 cores are idle (48/64 busy) — use them now.
1. Image it13 (pe2_thin_G0wr) and it13b (pe2_thin_G0wr_r25) with v3_rim_kz, current ws defaults (stark_match strict, subpix 1), all standard frames, ≤16 workers (run it13 first, then it13b; if the A/B finishes a variant meanwhile, use its workers for it13b).
2. Publish frames-first comparison PNGs (sim vs exp, same layout as the it12b checkpoint) under results/T077/pe2_thin_G0wr/it13 and results/T077/pe2_thin_G0wr_r25/it13, plus score inputs for scripts/scorecard_p1.py.
3. Report the Picard gate numbers for it13 and it13b (absorbed-energy mismatch, source-mass change, pwall_rel_l2 pre-relaxation, M_pe, E_gas/E_inc), alongside it12/it12b.
4. Write handoff/to_claude/T077-it13.md and push as soon as step 1+2 are done for it13 (do not wait for it13b). Do NOT launch it14 — Claude decides from the gate numbers.
Keep the A/B running with whatever workers remain; no solver changes.
