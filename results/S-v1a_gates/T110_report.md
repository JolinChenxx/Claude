# T110 report

**Engineering status: blocked on acceptance.** The code builds and the PVTE guard unit tests pass. Both F restarts fail closed before 45.13 ns, and the diffusion slab did not demonstrate second-order convergence. The remaining short regressions have finished. No 800 ns run was started.

Part 0 was published separately in [the census](T110_it15_c2p_census.md), commit 78fe5084.

## Implementation

- G-1: the PVTE mapper validates conserved input, density, internal energy, raw Cu bounds and EOS coverage without rewriting the conserved state. Rejected conversions set the failure flag and preserve the previous primitive state. Hydro rejects failed conversions. The first 20 conserved-state failures per rank report operator, stage, location and raw U, with cumulative counters every 100 steps and at terminal summaries.
- G-2: the conduction and Cu stage bounds use the face coefficients over receiving-cell capacity, with an MPI maximum. RKL checks each stage collectively, restores U and flags on a rejected interval, then retries two half intervals to the registered depth limit. Retry calls do not invoke LipSource. The existing matched Cu/energy flux is unchanged.
- G-3: PVTE PLM checks both face states against centre-to-neighbour intervals and EOS admissibility, including reconstructed halo entries, before resetting mirrors. Both faces fall back to the centre on violation. The IDEAL piston harness retains its original reconstruction.
- Windows production build command adds lip_g.o to the T109 extra object list. MPI SHA-256: fa45ad6b6e3a57ef752c59c3a90e7b17d690cae9f22de80d1583da0362b1a441. Serial SHA-256: ce51e1e0b2f4b210ad43a45633277cde94a2ea35ed90b4c5e269f018a8d09ca4. [Build provenance and log excerpts](T110/).

## Tests

| Case | Outcome |
|---|---|
| PVTE guard fixture, serial and 16 ranks | Both table endpoints accepted. Negative total energy, nonfinite energy and excessive Cu were rejected with failure flags and unchanged U. All checks passed. |
| Insulated diffusion slab, serial and 16 ranks | Density ratio 1e4 and temperature ratio 100. At dt = 1e-5 ns, min density 0.001 and min pressure 7.43349e-5 in code units. Identical serial/MPI errors against the 16-substep reference: 0.345947 at dt and 0.219251 at dt/2, ratio 1.578. Positivity passed. Second-order criterion missed. |
| X restart #33, 16 ranks | Exit 1. G-1 rejects PrimToCons at step 46107, stage 1, rank 1, (r,z) = (11.25,0.375) um, rho = 0.0551960 and p = 0.00263992. It stops before step 47045. |
| F restart #17, 16 and 15 ranks | Both exit 1 at step 13428 on the same below-EOS-range pre-RKL state, rank 1, (9.75,0.125) um. Local cell indices change from (10,3) to (9,3). Raw U is identical. No repair accepted. |
| Wall-disabled reference comparison to 40 ns | Exit 0 at 40 ns. Fields differ from archived ctrlW with the safeguards active. |
| Static thick/thin, piston refinement and six restart gates | Exited 0. See completed results below. |
| Dedicated cold-expansion fixture | Not run in this pass. |

Every test launch used an interactive, on-demand Windows Task Scheduler task. No existing ctrlW800 or dryX_pc2 process was stopped or restarted. Raw test data stay under D:\sim_runs\T110. The local collector D:\sim_tools\T110\collect.py gathers terminal DBL comparisons, solver statuses, and piston epoch diagnostics. Task logs are scheduler.log and gates_scheduler.log in that run root.

### Completed static gates

All nine static runs exited 0. Thick table-on versus legacy at 1, 2 and 16 ranks gave zero normalized difference for every gas-cell field. Thin table-on also gave zero normalized gas-cell difference in every pairwise comparison across these decompositions. See [gate comparisons](T110/gate_comparisons.csv).

### Completed wall-disabled and piston gates

- Wall-disabled regression reached 40 ns and exited 0. Against T108 ctrlW, the max absolute density, pressure and temperature deltas were 5.14526, 13.3991 and 52,269.4 in stored units. At step 9700 the counters show one global RKL retry at depth one, one rejected RKL stage on rank 1, and PLM activations on ranks 0 through 8. See the [per-field comparison](T110/gate_comparisons.csv) and [per-rank counters](T110/wall_disabled_counters.txt).
- All eight piston variants exited 0. The [analytic and Cu errors](T110/piston_metrics.csv) meet their registered limits. Spatial L1 and geometric residual acceptance remain unverified.
- All six split restarts and the uninterrupted reference exited 0. All saved final fields have zero absolute difference. The largest absolute difference across terminal wall epoch numeric entries was 1.36e-19, within the 1e-10 restart criterion.

No T110 gate is running. The diffusion slab convergence criterion and F regression remain failed.
