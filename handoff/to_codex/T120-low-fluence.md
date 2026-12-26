# T120: low-fluence (42 J/cm², 0.32 mJ) companion of the M2 chain (URGENT)

**Issued:** 2026-12-21 17:30 +08:00 by Claude, on the user's request.
**Deadline:** results, or partial results, by **2026-12-22 12:00 +08:00**.
**Priority:** this task now outranks T119 runs that need many cores. T119 builds and light tests may continue. X_L13 and F_L13 (PIDs 6980/6982) keep running unless you show they block T120; ask before stopping them. Stay under the 90% cap and never use C:.

## Rule

Nothing is launched until Claude registers the low-fluence amendment (L-1) in PREREG. That is expected within about an hour, after a quick astra check. Until then, prepare only.

The physics, code, build, tables, numerics and every setting are **identical to the high-fluence production chain**:
- T078 r3 it15: build v1x9, pe2_thin_G0wr, the same Picard/P2-SR scheme, grid and radiation limit;
- T100 export;
- T095 crown_mc mode C VOF;
- the T114 metrics and imaging scripts.

Only the pre-declared low-fluence laser inputs change (PREREG §1: 1/e² diameter 31 µm, energy 0.32 mJ, same pulse), together with the pre-declared `low` imaging scenario (defocus 0 µm). No tuning and no new parameters.

## Stage A: feasibility and plan (report within about 45 min, via handoff/to_claude/T120.md)

1. Exactly which inputs differ between high and low in the T078 pipeline: the yaml, target-model tables, pluto.ini, crater/melt-history generation, mode C table generation and imaging settings. List the files you will change and how.
2. Wall-clock cost per stage on 109C:
   - one Picard iteration (target model plus PLUTO to 800 ns, about 5 h at 16 ranks for it15); state whether 24 or 32 ranks would help;
   - T100 export;
   - mode C table;
   - crown_mc to 300, 500 and 800 ns at L11, L12 and L13.
3. Seeds: which earlier low-fluence states exist (T021, T025, T035, T038 low; any v1x9-era low runs) and whether any is admissible as the Picard it0 seed under P2-SR rules without a new decision. If none is, it0 starts as P2-SR prescribes for a new case.
4. A staged schedule that maximises what exists at 12:00 tomorrow. My suggestion:
   - (i) low Picard it0 → T100-style snapshots → synthetic frames versus data/exp/frames/low, and shock R(t) versus Fig. 3d low;
   - (ii) as soon as the it0 tables exist, crown_mc mode C at L11 and L12 with the X-pool equivalent for low fluence (state which melt history applies);
   - (iii) further Picard iterations in parallel while capacity allows.
   Each delivered result is labelled with its Picard iteration and is not called converged.
5. Risks: earlier v1rs low runs ignited late and coupled about 3× too little energy (PREREG T038). Say whether the v1x9 line is expected to differ, without running anything.

## Stage B onward

Stage B and later start only after the L-1 registration and Claude's go.
