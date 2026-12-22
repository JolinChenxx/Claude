# T119 H.2 review package

The baseline is the frozen T117 cce6d7c0 lineage. The H.2-only reference and H.1 + H.2 candidate use the same base compiler and build configuration. The production builds are unchanged since Step 3. All test hooks live in separate derivatives.

| Item | Evidence |
|---|---|
| Source changes | [H.2 on T117](H2_on_reference.diff), [H.1 on T117](../../T118/H1_isolated/H1.diff), [H.2 on H.1](H2_on_combined.diff), [passive observation](passive_reference.diff) |
| Build identity | [Source and executable hashes](build.json), [combined dump-14 observer](combined_dump14_observer_build.json), [reference dump-14 observer](reference_dump14_observer_build.json) |
| Frozen operands | [Corrected shadow archive](../shadow_1221J/pe_shadow_summary.json), [independent review](../../astra_1221L_review.md) |
| Sum assembly | [Layout and rejection fixture](light_results.json), [integrated term/fold checks](run_integrated_folds.log), [independent fold checker](check_integrated_folds.py) |
| Late sources | [V1r baseline](combined_late_smoke.log), [late-source integrated ledgers](late_ledgers.json), [checks](check_late_ledgers.py) |
| H.1 isolated | [Combined owner ledger joins](combined_owner_ledgers.json), [transaction controls](combined_local_transaction_results.json), [native production split](combined_production_native.log), [stream negative controls](combined_partition_negative.log) |
| Dump 14 | [Native exact phase clocks](dump14_discrimination.log), [combined observed canonical comparison](combined_verified_observer.json), [observer comparison code](check_dump14_observer.py) |

The integrated runs exercised all four H.2 sums with v1j, v1q, v1r and covered v1r. The fold checker reconstructs each RN64 addition independently from the recorded physical-key inputs. It checks the integrated terms for bitwise identity across serial and both MPI layouts. The late-source ledger check keeps owner contributions separate from the replicated parcel inventory. The standalone ownership/slot fixture supplies the masked, zero, wide-range, reordered and negative controls.

Follow-up fixtures cover [PE replay bypass](combined_pe_replay_bypass.log), [active legacy and absent PE](run_pe_active_optional.log), [cap binding and free](run_pe_cap_active.log), and the [v1q edge and adjacent words](run_v1q_edge.log). The [shared-row v1r case](run_shared_parcel_fixture.log) depletes one parcel on the first call and retains a second parcel on both operator orders. The [independent coefficient and debit check](shared_parcel_oracle.json) reproduced demand and coefficients, and the summed debit matched assembled gas and Cu credit. The [16- and 15-rank writer and reader splits](run_shared_parcel_split.log) preserve fields, clocks, stream bytes where applicable, receipts, owner ledgers, parcel trace and source checkpoint bytes.

The per-cell parcel terms and accepted evaporation contributions were compared bitwise by global physical key and folded with the independent RN64 checker. The independent scalar check starts from the observed radius and weights. Independent reconstruction of the local heat-flux and per-cell energy-limiter operands is outside that check. This is the remaining coverage question for astra before accepting Step 4 as complete.

The 46 ns and 800 ns gates remain held.

Both observed reference layouts completed and match the combined canonical observation hash. See [reference](reference_verified_observer.json) and [combined](combined_verified_observer.json). The comparison includes global-key face fluxes and reconstructed states, owned U, synchronized halo primitives, PE, both global extrema reductions, and the former winning full column through the discriminating window. The detailed RKL trial/stage and dt rows also match. At 7684 all observed arms match the independent PE prediction.

