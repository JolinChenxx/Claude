# T113 amendment G-5 interim report

The production PVTE serial and MPI executables compiled successfully through Task Scheduler. The serial high-kinetic-energy endpoint fixture passed. Qualification is still open. The 16-rank endpoint fixture passed after diagnostic capacity was released. T112 remains unscored.

| Item | State |
|---|---|
| 5A global thin-wall test | Implemented global indexing for the table/control union and used it on both owned and reconstructed halo cells. Saved DBL 18 moving stencil passed at r = 6 um, row j = 6. The synthetic orientation, wall-thickness and zero-speed cases remain pending. |
| 5B source and endpoint guard | Shared conserved-state validation checks both source inversions, with raw Cu and a cancellation-scaled energy tolerance. The serial conversion fixture passes at both endpoints, just inside and just outside with kinetic energy 10^6 times endpoint internal energy. All trial conserved inputs remain byte-identical. All 11 assertions passed on every one of the 16 ranks. Direct source-path trials remain pending. |
| 5C RKL convention | Main cap uses CFL_par divided by the receiving-cell rate for PVTE RKL, with cap hits counted. The stage-1 RKL2 clock uses w1/3. Fixed-stage and adaptive cosine convergence, stiff slab refinement and forced rollback tests remain pending. |
| 5D audit | Added per-rank reject/flatten and interval-restore records, unique owned PLM site counts per step/direction, pre-close summaries, per-output cold inventories by wall region, and full-precision replay overlaps. Audit coverage, cumulative cold residence, replay stream validation and complete ledger closure remain unverified. |
| 5E normalized Van Leer | Normalized differences before products and recorded underflow-risk candidates. A legacy arithmetic build and comparison of actual subnormal-triggered activations remain pending. |
| Additional requalification | Cold expansion, PVTE static B/E and piston/restart gates, and same-build disabled identity remain pending. |
| Short production checks | Pending unit and regression qualification. |

Build SHA-256 (MPI) c264fbb4336b72911608139fa2797a0d793f15297789233ceaea3e6e4b360edb.

Build SHA-256 (serial) aa34e2ded4619ed4f78629ae40f7cf82f5050942a8d47ad0fba27ecfd6cfde7e.

[Serial endpoint evidence](T113/endpoint_serial.log). The [MPI endpoint fixture](T113/endpoint_mpi.log) exited 0 under Task Scheduler (launcher PID 35380). The one-rank DBL 18 reference exited 0, and its paired 15- and 16-rank flux probes precede the stiff-slab refinement sequence. No 800 ns G-5 runs have been launched.

The [saved-stencil flux evidence](T113/saved_stencil_flux.log) covers steps 15724 through 15726 and both RK stages. The 15-rank face and both 16-rank copies agree exactly with the one-rank values for mass, Cu, radial and axial momentum, and energy. All three probes exited 0.

## 23:05 status and stiff-slab result

There are no T113 launch or outcome records after 21:45. Both prior stiff-slab runs completed before 21:10. The serial run reproduced the original N=16 reference errors (Linf 0.3459469 and 0.2192507, ratio 1.578). With N=512 as the reference they are 0.3552995 and 0.2286032, ratio 1.554. The registered 3.5 criterion is missed. Successive L1 and Linf orders are both about 0.63 at the final refinement, so this sequence has not established stable second-order convergence. The fixture exited 0 on execution; that exit does not qualify the convergence gate. Smooth eigenmode and forced rollback evidence are needed before classifying the miss.

[Serial stiff-slab log](T113/slab_refine_serial.log) and [MPI stiff-slab log](T113/slab_refine_mpi.log).
