**E1-r1 proposal for registration before results.** Replace the top-cell temperature proxy by a zero-volume condensed surface trace. Keep all 1223-G tolerances and the recorded E1 failure (1.08% PE profile at 64 cells/λ). No r1 result has been used.

# 1223-K | Conservative surface reconstruction

**Scope.** This replaces the surface closure in G §2 (Hs and split flux), §3 items 3–7 (temperature, PE residual, retained heat and lag) and corresponding diagnostics in §§4–5. G §1.1–3 keeps its pressure, gas states and energy laws with the surface argument below. Interior faces, time scheme, clocks, overlap areas, deep boundary, d, melt and DROP rules, receipts, ledgers, member order and every numerical gate remain. No new material parameter. Retain the R1 phase lag for interior faces only.

## One face and one energy flux

Per ring, solve for new cell means Hᵢ, a trace Hf at x=0 with Tf=T(Hf), and exposed PE flux J. Cell 1 spans [0,Δx₁], T₁=T(H₁), δ=Δx₁/2. Use the same sharp enthalpy inverse everywhere. The trace carries **no** mass or heat capacity. Positive j removes Cu, positive F enters the target. Per full ring area,

    j = jK + f J − jC                         f = exposed area / ring area
    F₀ = qL + qW − BK − BP + BC              Ba = Σ dm (ba − s)/(A Δt)
    K(T) = ∫[T0,T] k(θ) dθ                   qf = [K(Tf) − K(T₁)]/δ
    Rf = qf − j Hf − F₀ = 0
    ρ Δx₁ (H₁ − H₁old) = Δt (F₀ − F₃/₂)

Integrate the existing piecewise-linear k exactly, splitting at Tm and table knots, solid below Tm and liquid above, with the inherited endpoint k convention. The primitive is continuous. There is no temperature jump or latent heat term in K. At Tf=Tm solve Hf in [Hsolid,Hsolid+Lm] from Rf if j≠0. If j=0 and Rf=0 there, use the projection of H₁ onto that interval solely to label the undetermined face fraction. No new storage. Use stable differences for nearly equal T. Reject out-of-table H.

Equivalently qf = qL+qW−(BK−jK Hf)−(BP−f J Hf)+(BC−jC Hf). Enter **only F₀** in the first cell. For deposition, −j Hf is inward, and BC−jC Hf heats or cools the surface. Reverse gradients and negative W retain their signs. Never switch the physical boundary donor to cell 1 or subtract an extra latent heat. For fixed trial exchanges the original column solve with F₀ is unchanged, followed by the scalar face equation. In the predictor those exchanges depend on the trace, so solve together from the saved state.

## Cap, release and settlement

Let Ts=min(Tf,Tlim) be the single served interface temperature, including on blocked and capacity branches. Use it for Knight, optical absorption, gas wall heat and conditional condensation. Only condensed conduction and the advective split use uncapped Tf,Hf. Keep G's exposure factors, transparent rim, pressure block and saturation state. For trial J re-solve the column and Rf. Define g=Hf−H_l(Tlim). Sealed or blocked forces J=0. Otherwise require J=0 with g≤0, 0<J<ρv a with g=0, or J=ρv a with g≥0. At equality count coincident endpoints once. Check the J→0⁺ branch separately with condensate off.

Use bracketed solves on continuous pieces split at melting, property knots, Knight onset and the cap. Verify uniqueness of the coupled face root and monotone decreasing g on a solving bracket, excluding additional roots or capacity solutions. For fixed j and cell solution the off-plateau derivative of Rf is k/(δ cp)−j. Check turning points, including one-sided slopes. With varying exchanges include the column and source responses. If uniqueness cannot be established, a branch is missing, both sides of the condensation switch solve, or a bracket reverses, fail per R2/R4/R6 and PREREG clarification 5. A sign jump is never a root. Apply G's 10⁻⁹ active residual limit also to |Rf| divided by the sum of absolute conductive, advective and individual surface terms, with exact zero at zero throughput to roundoff.

Only the cell means store energy. Keep X=ρ Δx₁ [H₁−H_l(Tlim)]₊ as the standing first-cell excess in J/m². Report g separately, including hot faces with X=0. At the new threshold split ΔX into reclassification of old H₁ and change at fixed threshold. Resolve the latter from actual F₀ and F₃/₂, recording gross terms and any threshold crossing. Do not assign the entire decrease to PE. Cooling, advection and later unblocked emission draw on H through the next solve. Never pay X as a second source.

Settle from saved means with actual receipts, solving Rf again at fixed measured F₀,j. Record corrected g<0 during PE and g>0 on open unsaturated unblocked branches. Do not rewrite served Ts or re-emit. Re-solve the lag diagnostic with measured non-PE amounts, actual exposure-time fraction and recorded Tlim, varying only J with this same face law. Keep G's absolute energy mismatch and failure rule.

## Verification order

1. Check constant-k linear profiles both signs, a solid/liquid series profile crossing Tm, plateau including j=0, uniform reversing advection, deposit-only and dark equilibrium. Repeat the C/Python, conservation and residual gates.
2. Repeat both steady branches on 10λ at 16/32/64 cells per λ, exact averages, one transit, Courant ½, unchanged deep flux and forcing. Keep finest L1 <1%, last-pair order ≥0.9, ledger and prescribed depth <10⁻⁹, solved PE mass <1%. Repeat through the full target predictor/receipt/settlement path with manufactured forcing and disabled Knight/deposition, including solved PE. No origin shift.
3. Exercise blocked storage followed by reopening during condensation and reversed wall heat. This is especially hard because phase selection and a rate discontinuity coincide. Verify refusal of ambiguity, then repeat all G integration, replay and refinement gates in order.

The face removes an O(Δx) sampling bias and may reduce the reported −5.9% and −3.0% one-cell-gas PE changes. Upwind diffusion, melting and discrete veto timing remain. Improvement is plausible but unguaranteed. The registered depth comparison stays unchanged.
