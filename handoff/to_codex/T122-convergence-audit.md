# T122: why it15 -> child outputs jump (READ-ONLY / OFFLINE AUDIT)

Issued by Claude after the user asked for a plan to converge the high-fluence coupling. This is one bounded task.

**Limits.** No hydro launch, no change to any production run, source tree or scheduled task, no stop of PIDs 1202/6982. Write only to `D:\sim_runs\T122_audit` and `results/T122/`. Never use C:. Do not re-enable any schedule.

## The question
- T083: eps (2^-10) and eps13 (2^-13) differ from F(it15) by 1.20/1.21 (trans) and 0.36/0.35 (pwall) of the it15 defect, but differ from each other by only 0.05/0.09.
- T089: round-off replays (np8, np32) differ from it15 by only 0.02-0.05.
- A saturated chaotic response would normally make eps and eps13 differ from each other as much as from it15. So either (H1) the rebuilt children differ from it15 in some input or setting that is not in x = (trans, pwall), or (H2) a discrete threshold event flips. Determine which. Do not assume either.

## A. Input audit: it15, T083 it15_obs, eps, eps13, np8, np32
1. SHA-256 of every input: pluto.ini, definitions.h, executable, grid.out, all lip_tables files, source/*.
2. Full text diff of pluto.ini against it15.
3. For each lip_tables file whose hash differs: a per-field numerical diff (max abs, max rel, and where in t and r). For target_source.bin cover every field, including axes, mdot, Tv, rhov, uv, Ts, A, mdot_pe and T_pe. Also crater.txt, crown.txt.
4. For each run: source_meta.json, code tree/commit and registry hash used to BUILD the source, and the command line/env (LIP_OBS_SOURCE etc.).
5. For each difference: does it scale with alpha (eps/eps13 ratio about 8), or is it the same size in both? List every alpha-independent difference explicitly.

## B. alpha = 0 rebuild (target only)
With exactly the code/case used to stage eps, rebuild the target from it15 with picard_relax = 0 into the audit folder. Compare all tables and derived ini values with it15's own deployed inputs, as in A3. If build.py rejects 0, report the message and use 2^-40; do not edit production code.

## C. Output distances (existing archives only)
A7 projection and norms. Symmetric matrix of ||F_i - F_j|| / ||F15 - x15|| for trans and pwall, all/early/late, over: it15, eps, eps13, np8, np32, it16 (a025), a0125_r2, a050_r2, it17, it17_a0125, it17_a050.
For eps, eps13, np8, np32 against it15: first time the budget E_gas_abs, vapour mass and any near-wall quantity differ by more than 0.1%, 1% and 5%, and what happens in both runs at that time (crater row opening, PE block crossing, droplet launch at 84.68 ns, avalanche ignition, table floor).

## D. Cost
Wall time and ranks of each complete v1x9 800 ns run listed above, free logical cores now under the 90% cap, and how many 16-rank runs could run together.

## Output
`results/T122/T122.md` (verdict H1 / H2 / undetermined first, then tables), JSON data and the scripts. Commit, push to ws, and hand off in `handoff/to_claude/T122.md`. Report A and B as soon as they are ready; do not wait for C.
