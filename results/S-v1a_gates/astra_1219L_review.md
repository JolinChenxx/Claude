# Astra 1219-L | T117 annulus reference ruling

2026-12-19 UTC+8 · reviewed ws `be843f35` · diagnosis only

**Keep Gate 3 open.** B-1 planar passed. B-2 advance is **reference inconclusive** at M = 64000 with zero consecutive qualifying refinements. The guard correctly prevented scored hydro runs. There is no annulus solver verdict. The front is close to a **coarse centre and fine face**. That single coarse point accounts for over 99% of each last change. The checker implements the centre sampling I specified in 1219-K. I recommend a prospective B-2.1 changing only how the annulus reference is mapped to finite-volume cells. Keep the cap and every tolerance.

## 1. Locate the discrepancy

[PREREG B-2](../../docs/PREREG_v0.md#L1635) adopts [1219-K, lines 68–82](astra_1219K_annulus_spec.md#L68). In `D:/sim_tools/T117/annulus_reference_check.py`, lines 12–33 locate the front, 35–46 interpolate the primitive fields at gas **centres** with `np.interp`, and 65–85 weight the absolute sample changes by radius. Volume weights enter **after** sampling. No target-shell integration occurs.

I read the six advance levels under `D:/sim_runs/T117/annulus_b2/ref_1_<M>/`. The profile hashes matched `reference.json`. Recomputing from `profile.bin` reproduced all twelve saved `projection_<N>.npz` centre arrays and primitive arrays exactly. At T = 0.5 the largest pressure drop at M = 64000 has midpoint 0.7962890625. Halfway between the pressure 0.01 inward and ambient gives threshold 0.77669838168. The outermost downward crossing gives **r_sh = 0.79627596915**, versus 0.79627964459 at M = 32000. These are numerical front estimates. Their difference is −3.67544e−6.

| N | Zero-based physical cell containing r_sh | Bounding faces | Centre(s) nearest the front | Position relative to mesh |
|---|---|---|---|---|
| 500 | 318 | 0.795000, 0.797500 | 0.796250 | 0.010388 Δr beyond centre, 0.489612 Δr from nearest face |
| 1000 | 637 | 0.796250, 0.797500 | 0.795625, 0.796875 | 0.020775 Δr beyond inner face |

The coarse sample is 0.759 reference spacings behind the front at 32000 and 1.330 at 64000. The nearest fine sample at 64000 is 30.67 reference spacings away. As the captured transition narrows, the coarse sample moves through its steep part in units of reference spacing.

At R(T) = 0.35, physical i = 318 is gas-array index 178. Its normalized weight over the full gas domain is 0.79625 / Σ_gas r_i = 0.00276475694. Multiplying by the absolute sample change gives the following attribution for 32000 → 64000.

| Field | At i = 318, old → new | Contribution | Full N = 500 change | Share | Full N = 1000 change |
|---|---|---:|---:|---:|---:|
| ρ | 1.08749923 → 1.10246596 | 4.13794e−5 | 4.16812e−5 | 99.28% | 4.02124e−7 |
| u | 0.08451620 → 0.09826733 | 3.80185e−5 | 3.83220e−5 | 99.21% | 3.30612e−7 |
| p | 0.80352310 → 0.81901533 | 4.28322e−5 | 4.31362e−5 | 99.30% | 3.51651e−7 |

All cells remain scored. The last three coarse density changes **grow** from 1.50904e−5 to 2.66256e−5 to 4.16812e−5. A first-order fit to these differences has no basis. The small changes in impulse, work and speed and the conservation residuals in [T117, lines 155–165](T117_report.md#L155) are compatible with a large change at one point.

## 2. What the rule tests

The two successive absolute-change checks impose no order. They are defensible for deciding whether the **specified samples** are stable. They provide no rigorous error bound. The weakness lies in using a point value at a possible jump as the reference for a finite-volume state. I carried this convention over from B-1.

Independently of this run, translate a jump of size J by δ across a single target centre. The cylindrical integrated absolute difference per unit length and radian is approximately r_sh |J δ|. The sampled norm can change by the full weight of that cell times |J| for arbitrarily small δ. Two fronts can also agree at every centre while moving within the same gap. Convergence in integral norm gives no uniform order guarantee for point sampling.

For true shell means, the triangle inequality gives Σ V_i |avg_i(A) − avg_i(B)| ≤ ∫ |A − B| dV. This holds even at a shared face. Applied to conserved components, it controls the input to primitive recovery, which is locally Lipschitz on bounded states away from vacuum. A face near a discontinuity does not by itself amplify the integrated error. There is no first-principles reason to relax the absolute limits for a shock.

## 3. Minimum disposition and proposed B-2.1

**Under B-2, stop here.** Preserve the original projections and inconclusive result. A cap increase alone preserves the observable but cannot guarantee stable samples near a jump. Selecting extra levels now requires an amendment. Reject a fitted convergence allowance, moving the terminal time, dropping a sample or using separate operators for certification and scoring.

**For continuation, register and review the following change before any new projection or run.** The rationale is to compare the same finite-volume quantity on both sides for every possible front position. The reference already advances shell integrals ([1219-K, lines 59–67](astra_1219K_annulus_spec.md#L59), `D:/sim_tools/T117/annulus_reference.c` lines 32–75 and 103–138). The terminal meshes nest exactly, so no inferred subcell shock position or fitted smooth branches are needed.

1. At each registered M and N set h = 1.25/M, Δr = 1.25/N, b = M/N. Use integer first gas index i₀ = 7N/25 on advance and 3N/25 on retreat. For every physical i from i₀ through N−1 take reference indices ℓ from (i−i₀)b inclusive to (i−i₀+1)b exclusive. The translated reference starts at R(T). Ignore its exterior beyond 1.25.
2. Recover each reference shell's U = (ρ, ρu, p/(γ−1) + ρu²/2) with γ = 1.4 from the archived primitive record, inverting its output conversion to roundoff. Form v_ℓ = h [R(T)+(ℓ+½)h]. Sum v_ℓ U_ℓ and v_ℓ accurately over the block. Divide once, then convert the resulting (ρ,m,E) to (ρ, m/ρ, (γ−1)(E−m²/(2ρ))). This exactly restricts the discrete conserved averages up to roundoff. Continuum shock error still has to settle.
3. Use these same primitives for certification, window means and full-profile scoring on both grids, signs and cadences. Preserve the original raw-profile front finder, speed, window selection, impulse, work, ledgers, solver and masks. Keep all gas cells, the 1e−5 ambient-scaled and 1e−3 checks, both consecutive refinements, the original sequence and cap, predecessor agreement and all twelve 0.85 inequalities. Leave B-1 unchanged.
4. Before processing production profiles, verify block coverage, Σ v_ℓ = r_i Δr, constant states and conservation of all three components over the scored annulus to roundoff. Use prescribed two-state shell integrals with the jump on a target face, at a centre and on either side. Compare to analytic cylindrical overlap integrals, including primitive recovery. Archive the new checker and outputs separately.
5. After registration, reuse hash-verified advance profiles in order from 2000, stopping at the first eligible certified level. Apply the same procedure to retreat. Keep the hydro guard closed until both certify. If either misses the cap, report inconclusive again.

This is a proposal only. I evaluated the registered centre operator alone and launched no reference or hydro job.
