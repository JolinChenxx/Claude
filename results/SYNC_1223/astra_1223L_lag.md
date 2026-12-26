# 1223-L | E1-r2 proposal for registration

**Adopt (a) on E1-r1. Hold release.** Resolve Knight on the gas overlaps at each trial surface temperature. Keep one PE closure per target ring. Change G §3.2–4 predictor quadrature and wire only. Preserve r1, measured settlement, §3.7, §§4–5 and every limit. No new physical input.

## What the failure establishes

Gas `9a92fac0`, `pluto/lip/lip_e1.c:164–196,223–235,356–384`, interpolates time-mean pressures to ring **centres** for feedback but emits on individual open overlaps. Target `e80fa131`, `src/lipsim/target/e1_target.py:184–197,428–467`, evaluates Knight once at that interpolant. On the pressure-tracking cap, p⋆(Ts)=p_ring, so predicted Knight vanishes. Lower-pressure overlaps emit and higher-pressure ones cannot contribute negative evaporation. At the 7020 K lower clamp Knight can already be positive. Even a ring inside one column can interpolate a neighbouring pressure.

Freeze the 44.5 ns example in `e1-gas:docs/E1_RUNS.md` with 350/230 MPa at 7/9 µm respectively, both open. Ring 7 spans 7.772–8.967 µm. Interpolation gives 267.83 MPa and Tlim=7420 K. The outer overlap covers 82.01% and has Mach 0.07984, giving **2.01×10⁴ kg m⁻² s⁻¹** over the ring versus zero, even at zero lag (`lip_physics.c:40–66,282–301`).

This proves a spatial defect. Its share remains unverified. The cited joined target `98f4794c` and segment journals were unavailable here. The reported 85% concerns Knight mismatch in c. Its signed 0.24 µJ on emitting rings cannot be equated to the absolute 0.40 µJ PE defect. Settlement can close to 4×10⁻¹³ despite lag scores 0.0221/0.0234/0.0223.

## Predictor and wire v2

Keep R1 centre pressure, clipping, block and one Tlim, Ts, J_P and capacity per ring. PE is an energy-limited offer on every open overlap. Keep contrary-pressure logging without a second veto. Independent local caps would require a new rule distributing energy and resolving distinct surface states. Preserve separate Knight and PE limits.

Extend `docs/E1_WIRE.md` v1. Hello adds column count, centres and edges. Both ends verify the ordered nonzero annular overlaps Aki. Settle adds current column open bits and, for each completed source segment, duration, pre-source column pressure, transmission, floor-open bits and per-overlap signed W_J, C_kg, C_J, C_kin_J after shared limits. Use existing SI encoding, global column order, one MPI owner, empty history at start. Check coverage, masks, ring sums and means against v1. Reject missing, duplicate or inconsistent records. Hash and replay both directions. Keep all 14 receipts, seven packet fields, D,R and terminal exchange.

For each currently open column use previous open segments weighted by duration divided by previous open duration. With no open history use previous all-segment first-fluid pressures and zero W,C. Start with ambient pressure, unit transmission and zero W,C. Hold current mask for prediction only. For each r1 trial use

    (jK,BK) = Σ_open (Aki/Ak) ⟨ JK(Ts,pi) (1, hK + uK²/2 − s) ⟩

Match gas strict p<p⋆ and positive J, removing the predictor-only 10⁻¹² Knight margin. Keep the PE block guard. Sum native and kinetic receipts separately. Split root searches at every local onset, preserving R2/R4/R6. Hold W,C as measured segment amounts divided by overlap area-time with the same weights. Suppress C only where that trial emits Knight or PE. Shift C energy once. Leave the shared gas wall solve and Cu limiter intact. Never redistribute covered offers.

For light sum Aki/Ak times α(Ts), **column-centre** incident intensity and lagged column transmission over all overlaps including the transparent rim. Map previous segment fractions onto the current interval and integrate the known pulse over each slice. This replaces the ring Gaussian integral times interpolated transmission. Gas retains segment-start sampling (`lip_glue.c:464–470`). Time quadrature remains measurable.

Holding aggregate Knight (b) loses trial-temperature response at onset. Matched quadrature should remove the fixed spatial bias and leave first-order lag on smooth histories. Switches require testing. Keep measured-input rollback (c) as G §3.7 fallback after failure, starting at the first touched complete PLUTO step. Iterating centre pressure alone retains the defect.

## Discriminating checks and disposition

1. On both meshes freeze uniform and split pressures, reverse them, split identical columns at fixed cap, test equality, choking, mixed condensation, shared limits, rim and reopening. At served Ts and identical segment clocks, masks and incident samples, independently reconstruct Knight and optical receipts and reconcile W,C reductions. Require <10⁻⁹ of absolute throughput per channel before cancellation, zero inactive exchange to roundoff. Test stationary repeated forcing separately.
2. At served Ts compare centre, same-segment overlap and one-interval-old overlap Knight on identical support. The first difference isolates spatial mapping with pressure frozen in time. The second measures delay. Separate mask changes. From saved means solve PE with fixed provisional non-PE inputs, then substitute contemporaneous Knight alone, then all measured inputs and actual exposure. Keep the recorded cap. Report changes by ring and switch. Only the last solve versus delivered PE counts, Σ|ΔE_PE|/L_t <0.01. Repeat registered verification, replay and refinement including third-member and rollback rules.
3. Mark every old member **ineligible — inherited PE profile FAIL** (1.08% against 1% at 64 cells/λ). Cite the scheme test once and retain individual outcomes. Coarse a/b misses pressure, gas and target absorption and depth (0.142/0.064/0.098/0.136). b/c still misses target absorption (0.054 against 0.05). These flag sensitivity only. Neither pair qualifies or predicts the 188-column grid. Finer gas cells still sample gradients across fixed rings.
