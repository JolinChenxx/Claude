# What would S-v1a cost from 90 to 200 and 800 ns with the stiff cells removed?

Read-only estimate from logs on ws (4a9c9aed) plus a short local serial profile. M = measured, D = derived from measurements, **G = guess**.

## 1. Evidence
| Run | Gas conduction | Steps | Seconds per step (16 ranks) |
|---|---|---|---|
| it15, fixed wall, v1x9 | Fourier flux missing, rate limit active | not in the repository; about 86000 (**G**, from T107 and T123) | 0.21 (D, 17817 s) |
| T107 dryX_pc, moving wall, c59136f3 | Fourier flux missing, rate limit active | 85517 to 800 ns (M) | 0.32 (M, 7 h 34 min) |
| T112 dryX_mC_G, moving wall, T110 build | works | 36000 to 82.5 ns, about 67000 to 98.5 ns, then abort | 0.6-0.8 to 82.5 ns, 1.2-2.0 in the stall, about 1.3 from 89 to 98.5 ns (M, coarse) |
| T115 X | works | 37-step sample in the stall | 2.4 (M) |
| T117 X, dump 33 to 90 ns | works | 23843 | 2.62 (M) |

**No S-v1a run with working conduction exists beyond 98.5 ns.** The only 800 ns moving-wall run had the conduction defect (no `lip_glue.h` include before 75983b61).

## 2. Steps per ns and what limits them
| Interval | Steps per ns | Limiting channel |
|---|---|---|
| 20-40 ns | 560 | source, kind 2 (heat/radiation) |
| 40-82.5 ns | 770-890 | source, kind 2 (logged to 58 ns) |
| 84.19-84.50 ns, T117 | 53600 | conduction cap; Cu is 1.6 times less strict |
| 84.5-90 ns, T117 | 980 | recovery from the caps after the 84.5 and 85.5 ns mask changes; at 90 ns the source |
| 90 ns, last 15 steps of T117 | 400 | source (0.0024 ns) on even steps, growth limit 1.1 on odd steps; cap 0.0042, hydro 0.0062 |
| 90-97.5 ns | 326 (T107, no conduction), about 420 (T112, conduction) | not logged |
| 97.5-120 / 120-200 ns, T107 | 120 / 61 | not logged |
| 200-800 ns, T107 | 41-47 (dt 0.015-0.026 ns) | source, kind 3 (mass) in the one logged sample (487 ns) |

T107 took 10053 steps from 90 to 200 ns and 25730 from 200 to 800 ns. The wall epoch limits dt only through mask changes and the 1.1 growth limit.
Cap hits in T117: 21830 of 23843 steps, so about 5400 lie outside the stall.

## 3. Seconds per step by part
Local serial profile: solver of this branch, production 188 x 270 mesh, synthetic hot plume, 8 steps.

| Mean RKL stages | 62 | 16 | 5 |
|---|---|---|---|
| CPU s per step | 3.74 | 1.21 | 0.63 |

- **0.34 s + 0.055 s per stage.** At 63 stages RKL is 91 % of the step.
- Rate audit (LIP_RKL_RATE_AUDIT=1): 3.735 against 3.743 s, no measurable cost.
- Source with an idle target: 0.01-0.05 s. Its real cost with emission and radiation is not measured.
- T107 source: 0.049 s per stage. The present code costs about 1.1 times more per stage. Wall epochs, per-rank ledgers and flushes under MPI are not measured.

**Why T117 takes 2.6 s and it15 took 0.21 s per step (factor 12.6):**
1. *Fewer RKL stages in the old builds:* 7 to 22 logged in T107, against 63-66. Factor 3.3-4.3 (D, at 10-15 stages; no it15 stage log in the repository).
   The stability limit itself was **not** missing: the diffusion number uses kappa from the pressure-based temperature, not `d->Tc`, so it stayed active (astra 1223-C). Only the heat flux was wrong.
   Two differences remain, and the logs do not separate them: (a) the temperature and density fields differ, since heat was not conducted; (b) 75983b61 also changed the rate that sets stages and cap,
   from the diffusivity of the arithmetic face state to the receiving-cell rate (face conductivity over the cell's own density and heat capacity). In a near-empty cell beside a dense one (b) alone raises
   the rate by about the density ratio.
2. Code per stage: 1.1 (D).
3. The remaining factor of about 2.7-3.5 is **not explained by the logs**. Candidates (**G**): one global reduction per stage for the state check, host load (T117 shared the host
   with T115 X and fixtures; T107 ran three jobs and was 1.5 times slower per step than it15), compiler. A stage-timed run on 109C would settle it.

So the 4.95 h of it15 are not a valid target: that run had other fields and an older rate estimate. The corrected fixed-wall run C1 is the fair comparison.

## 4. A step limit that is stricter than documented
`lip_glue.c` folds the source limit in as `invDt_hyp = max(invDt_hyp, inv_src/cfl)`. PLUTO then takes `dt = cfl/invDt_hyp`, so the limit becomes **cfl^2/inv_src = 0.09** of the
documented one (0.2 of the internal energy, 0.5 of the density). On odd steps the source runs before the hydro update, whose division by 2 (number of dimensions) also halves the source rate: 0.18.
- T117 audit: ratios 0.0900 (even) and 0.1800 (odd), in all rows checked.
- T107/T108, 25-58 ns: dt_src 0.0106-0.0155 ns x 0.09 = 0.0010-0.0014 ns, the actual step. At 487 ns: 0.2496 x 0.09 = 0.0225 ns, again the actual step.
- The same lines are in 91561f30 (it15).

It changes no physics term, but it sets most steps before 82.5 ns (46000 of 85500) and probably many after 200 ns. With the documented limit the next limits are hydro (about 0.005-0.006 ns at 84-90 ns) and
the cap. Possible gain: up to about 4 times fewer steps from 20 to 82.5 ns (**G**: hydro limit there not logged). At 90 ns only 1.8 times fewer steps, and about 1.3 times less time, since the stage count rises.
This is a change of numerical accuracy, not free: it needs its own registration and a step-halving test. It was not changed here.

## 5. Range
| Part | Low | High |
|---|---|---|
| Dump 33 to 90 ns, repaired | 5.5 h | 5.5 h + subcycling |
| 90-200 ns | 10000 steps x 1.3 s = 3.6 h | 15000 x 2.6 s = 11 h |
| 200-800 ns | 25700 x 0.32 s = 2.3 h | 51000 x 2.6 s = 37 h |
| **90-800 ns** | **6 h** | **48 h** |

The step counts at the high end (1.5 and 2 times T107) and the use of 0.32 s with conduction at the low end are **guesses**. My central guess is about 15 h for 90-800 ns. From zero add about 6-8 h to dump 33 (T112: 36000 steps in
about 6 h) and the 5.5 h: **about 18 to 62 h per run**, X and F separately.

## 6. Answer
- **Cost does not put 800 ns out of reach** (roughly 1 to 2.5 days per run). It is out of reach for Friday 10:00.
- 200 ns from dump 33 needs about 9 to 17 h of solver time, but only after the repaired scheme passes its gates and the dump-33 replay.
- What could still prevent it is robustness, not speed: new pockets after 90 ns (unknown), the T112 abort at 98.5 ns, the T107 rejection at 487.5 ns, and F, which has not been run past 64 ns with working conduction.
- **C is worth doing, after B and not as a Friday item.** The log of C1 (steps, Nrkl, seconds per step to 800 ns with working conduction) would replace most guesses here and should be read first.

Corrected 2026-12-23: section 3 first said that without conduction dt and stages were set by Cu diffusion only. That was wrong. The numbers are unchanged.
