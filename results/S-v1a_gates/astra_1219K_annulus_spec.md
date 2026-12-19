# T117 • 1219-K radial annulus specification for amendment B Gate 3

2026-12-19 UTC+8 · ws 246dcdb2 · Design only. No solver, fixture, reference calculation or code change.

**Proposed for registration before any run.** Place the gas outside a cylindrical piston with initial radius 0.25. Run both signs, both resolutions and both frame cadences. Use a separate, continuously moving one-dimensional cylindrical Euler reference for each sign, shared across all four cases of that sign. Retain all 12 per-field refinement inequalities and all applicable B limits. An unsettled reference leaves the gate open.

## 1. Authority and scope

[Amendment B §§2–3](../../docs/PREREG_v0.md#L1348) fixes the table, epoch, conservation, physical parameters, resolutions, cadences, terminal time and limits. [B-1](../../docs/PREREG_v0.md#L1625) fixes strict integer centre comparisons, equality as gas, full-domain norms and per-field tests. The [original design](../../docs/S-v1a_code_design.md#L20) specifies an impermeable piston, pressure traction, work and discrete conservative transfers. The [original gate record](gate3_piston.md#L41) calls for a radial piston and axis. The [completed axial cases](T117_report.md#L116) already exercise planar flow on a cylindrical mesh.

B gives no annular radii, transverse extent, radial benchmark or rule for identifying a nonuniform post-wave region. **Register the choices in §§2–6 as a dated B-2 addendum, with review and a specification hash before computing the reference or running the fixture.** They are proposed test definitions, not claims about previously frozen radial values. No production algorithm or physical parameter change is proposed. Preserve the earlier B-1 failures and passes.

## 2. Eight cases, one geometry

| Item | Frozen proposal |
|---|---|
| Domain | PLUTO CYLINDRICAL, X1 = r in [0, 1.25], X2 = z in [0, 0.04], one dummy X3. Full axis included. Uniform N × 32 active cells. |
| Wall | R(t) = R₀ + wt, R₀ = 0.25. Solid core r < R, gas annulus R ≤ r ≤ 1.25. Advance σ = +1 expands the core and compresses the gas. Retreat σ = −1 contracts it. w = 0.2σ, w_z = 0. Start impulsively at t = 0. |
| Gas | Ideal γ = 1.4, ρ₀ = 1, p₀ = 1/γ, c₀ = 1, all velocities initially zero, passive Cu mass fraction 0.25. No crater, legacy obstacle, imposed initial flow, laser, parcels, diffusion or replay. |
| Boundaries | Axisymmetric at r = 0, outflow at r = 1.25, reflecting free-slip at both axial ends. No axial driving. Use the same uniform state along z. Record any axial variation and all boundary fluxes. |
| Numerics | Frozen T117 B-1 ideal executable, SHA-256 `04401f8279f16b1d4a6cc2f8c6b569ea0adc92ac5bdc32493ffa227bf352b863`. HLLC, linear reconstruction, RK2, CFL 0.3, maximum step growth 1.1, initial step 1e−5, 16 × 1 MPI, T = 0.5. Output initial and terminal DBLs and complete wall epochs. |
| Refinement | N = 500 and 1000, Δr = 1.25/N = 1/400 and 1/800. For each sign use m = 4 native and m = 2 slow. Δt_f = Δr/(m |w|). Native intervals 0.003125 and 0.0015625, slow 0.00625 and 0.003125. |

**Reason for these choices.** Translate the B-1 piston interval [−0.25, 1] by +0.25 and make it radial. This preserves the one-unit initial gas depth, number of cells, initial solid fraction, displacement measured in cells, and 32-cell transverse span of length 0.04. The axial ends are the transverse symmetry boundaries. The outer radial boundary takes the old far-gas role. Verify that the wave stays inside it. The axis stays inside solid even at R = 0.15. Check the actual axis halo mapping (even solid mask, odd w_r, even w_z, zero axis area) using [wall_move.c:517–529](../../pluto/lip/wall_move.c#L517). The B-1 axial cases have gas on the axis. This annulus does not test gas focusing through r = 0. A second live-axis implosion problem would need separate registration.

Use the [ideal initialisation](../../pluto/tests/piston/init.c#L1) and the actual T117 staged fixture. Unset STATIC_WALL, STATIC_VZ and PISTON_V0. Require the wall table to be active. Record the executable, definitions, INI, table and checker hashes. For quantities unavailable from the frozen outputs, use an observation-only companion with an archived diff, and verify identical DBLs, epochs and timesteps against the scored executable. Never substitute the axial momentum in piston.log for radial momentum.

## 3. Integer mask, table and preflight

Use zero-based physical indices i = 0…N−1 and j = 0…31. Store r_i = (i+½)Δr and z_j = (j+½)0.04/32. In units of Δr the exact wall position at frame k is N/5 + σk/m. Hence the B-1 predicate transfers directly to **i**, with signed integer operations throughout.

    n0 = N // 5
    K  = m * (2*N // 25)                  # T / Δt_f, exact
    for k in 0 ... K+2 inclusive:
        solid[j,i] = (m * (2*(i - n0) + 1) < 2*sigma*k)
        wz[j,i] = 0
        wr[j,i] = 200*sigma if solid[j,i] else 0

Equality is gas for both signs. No rounded-coordinate decision. Use [SV1AWAL2](../../pluto/lip/wall_move.c#L126), little-endian, int32 (2, K+3, N, 32), float64 (0, Δt_f), then float64 r and z arrays. Each frame contains uint8 mask, float32 **w_z then w_r** in m/s, radial index fastest (j N + i). The two padding frames are unscored. [The reader](../../pluto/lip/wall_move.c#L181) converts 200 m/s to 0.2 code units.

Before **any** hydro calculation, read back all eight files independently. Check header, length, finite velocities, coordinate matching, all bits and exact ties, axial invariance and hashes. Independently count solid rings as ceil(N/5 + σk/m − ½) using rational arithmetic. Check every adjacent pair, including padding. Report thickness, displacement, covered/uncovered volume, isolated cells, connected components and donors. Each change is one full radial ring with a persistent gas neighbour. There are no isolated or donorless changes. The production 2 ns subsample has no pair inside T = 0.5. Record this explicitly. The prescribed slow sequence is the factor-two decimation of native through T. Verify that equality frame by frame.

| Preflight invariant | Advance | Retreat |
|---|---:|---:|
| First switch, then every m frames | m/2 + 1 | m/2 |
| Changes through K, coarse / fine | 40 / 80 covers of rings | 40 / 80 uncovers of rings |
| Final solid rings, coarse / fine | 140 / 280 | 60 / 120 |
| Final radius | 0.35 | 0.15 |
| Final volume per radian | 0.0288 | 0.0308 |

Initial solid rings are 100 / 200 and gas volume is 0.0300. K is 160 / 320 native and 80 / 160 slow. A switch changes exactly 32 physical cells. Require the actual phase-1 frame sequence after consecutive duplicates are removed to equal 0…K, with precisely the predicted switches. Apply frame k on [(k−½)Δt_f,(k+½)Δt_f) at full-step start, unchanged across RK stages. Use the actual terminal phase-2 record. No event-time timestep adjustment or fractional masks.

## 4. Independent radial reference

A finite initial radius introduces an expansion term u/r. The planar constants in [B's reference table](../../docs/PREREG_v0.md#L1380) cannot supply the radial solution. In particular the state behind the shock varies with r, and wall area varies in time. Use the following proposed self-converged benchmark. Generate and certify it **before inspecting test solutions**. One deterministic reference per sign serves both cadences and both grids.

### Continuous problem and discretisation

Write U = (ρ, ρu, E), E = p/(γ−1) + ρu²/2, F = (ρu, ρu²+p, u(E+p)). Here u is the lab-frame radial velocity. With y = r − R(t), r = R(t) + y, solve per unit axial length and radian

    ∂t(r U)|y + ∂y{r [F(U) − w U]} = (0, p, 0).

Use 0 ≤ y ≤ 1.25. The translated outer face stays at or beyond 1.40, covering the entire scored annulus. Start from the same ambient gas, impose u = w at y = 0 and ambient exterior data at y = 1.25. A uniform passive fraction is carried exactly by multiplying mass and mass flux by 0.25. The reference has no staircase, cell transfers, PLUTO wall hook or sampled frame clock.

1. Use uniform M cells with h = 1.25/M, faces r_b = R(t) + b h. Evolve integrals Q_i = Ū_i (r_right²−r_left²)/2. Form the RHS from left minus right face fluxes r_b G_b plus (0, p_i h, 0). Recover lab primitives using the volume at the corresponding stage time. The source is essential for uniform pressure balance.
2. Use piecewise-linear primitive reconstruction with monotonized-central slope increments minmod(2Δ₋, (Δ₋+Δ₊)/2, 2Δ₊) componentwise. Minmod returns the smallest magnitude with the common sign, zero otherwise. Use zero slope in the first and last cells. Use a two-wave HLL numerical flux on G = F−wU, with a = min(0,u_L−w−c_L,u_R−w−c_R), b = max(0,u_L−w+c_L,u_R−w+c_R), c² = γp/ρ. Use (bG_L−aG_R+ab(U_R−U_L))/(b−a). At the inner face use the reflected left state (ρ,2w−u,p) against the first right state. Equivalently use (0,p*,wp*) with p* the mirrored HLL momentum flux. Keep subsequent pressure and work quadratures consistent with that flux.
3. Apply SSP RK2 to Q with RHS at t and t+Δt. Predictor Q* = Q + Δt L(Q,t), final Q_new = Q + Δt [L(Q,t)+L(Q*,t+Δt)]/2. Choose Δt = min(T−t, 0.3 h / maximum initial-stage face signal max(−a,b)). Recompute each step. Integrate reference impulse I = L_z ∫R p* dt and work W = L_z ∫R p* w dt with those same stage weights, L_z = 0.04. Require finite positive density and pressure at every stage and face, no repairs, far gas undisturbed and W = wI within summation roundoff. Record the maximum departures at r = 1.25 and the outer fluxes to verify isolation. Test uniform rest with w = 0 for pressure/source cancellation. Check moving-volume mass, momentum and energy against the relative boundary fluxes and radial pressure source using B's ideal ledger limits.
4. At T evaluate ρ,u,p by linear interpolation between adjacent reference primitive centres at each scored gas centre r_i, at y = r_i−R(T). These points lie inside the reference grid. No shock alignment, exclusion or fitting to PLUTO data. Use the same centre-sampling convention as B-1.

### Radial diagnostics and reference resolution

* **Advance.** From reference pressures at T find the largest outward pressure drop between adjacent centres in R₀+0.5 c₀T ≤ r ≤ R₀+1.5 c₀T, using the outermost tie. Let r_d be its midpoint. Interpolate the reference pressure at r_d−0.01 (four coarse spacings) and take its midpoint with p₀ as the common front threshold. Require a positive jump. Find the outermost gas-to-gas downward crossing of this threshold by linear interpolation in r, for the reference and each axially averaged test profile. Require a crossing in that search region. Score **mean propagation speed** (r_sh−R₀)/T. Use the reference shock radius as the post-wave window end.
* **Retreat.** As in the planar collector, there is no shock-speed gate. For a fixed interior sampling window only, take end = R₀ + 0.76 T = 0.63, translating B's prescribed planar tail marker. This is a coordinate convention, not a claim that the radial fan tail travels at 0.76. All comparison values come from the radial solution.
* **Both.** The plateau diagnostic uses the central half of [R(T), end], strict interior centres between the 25% and 75% points. Use the same selected cells for candidate and reference. As in the B-1 collector, average over z first and use arithmetic means of the equally spaced normal samples for this diagnostic. The full-domain L1 below is volume weighted. The reference window definition, front finder and convergence checks are new choices for registration.

**Reference certification, proposed and fixed in advance.** For each sign compute M = 2000, 4000, 8000, 16000, 32000, 64000 in order, stopping at the first qualifying level ≥8000. Compare each level to its immediate predecessor. Require **two consecutive refinements** on which all of the following hold.

* On **both** target grids, the full-domain volume-mean absolute change of each sampled field is ≤1e−5 times its ambient scale (ρ₀, c₀, p₀).
* Changes of reference shock speed when applicable, I and W are each ≤1e−3 of the magnitude of the finer value. Changes of the three window means are ≤1e−3 of the corresponding finer normalization in §5. Require nonzero normalizations and the same selected window indices on both levels for each target grid.
* Store all norms, projected profiles, thresholds, windows, impulse/work histories, hashes and conservation checks. Use the finest qualified level directly, without extrapolation. If unresolved at 64000, stop as **reference inconclusive**. Do not select a different sequence or radial model after seeing the comparison.

Evaluate all scored decisions with the certified level and its immediate predecessor. If the resulting decisions disagree, report the reference sensitivity and withhold clearance. A failing finest-level result stays in the record. This safeguard assesses whether the existing threshold can be resolved. It gives no extra allowance on 0.85 or any other limit.

## 5. Scoring and bookkeeping

**Full profiles.** For every physical gas cell at the terminal epoch use V_ij = (r_+²−r_-²) Δz/2 = r_i Δr Δz per radian. With q in {ρ, v_r, p}, use

    E_q(N,σ,m) = Σ_gas V_ij |q_ij − q_ref(r_i,T)| / Σ_gas V_ij
    E_q(1000,σ,m) ≤ 0.85 E_q(500,σ,m).

Take absolute differences before summing over z. Include every gas cell next to the wall and across the front and all undisturbed gas. No ghost or solid cells. Use DBL rho, vx1 and prs. Check the final committed mask against the integer terminal mask first. **Pass all 12 inequalities independently** with an explicit collector failure on a miss. Compare by multiplication, requiring zero fine error if coarse is zero. Report both errors and ratios. No averaging across fields, signs or cadences.

**Other B limits.** Use absolute differences from the certified radial reference. For each window quantity compare its mean with the reference mean on the same target centres. Denominators are given below. All limits apply at both cadences.

| Quantity | Denominator | Coarse | Fine |
|---|---|---:|---:|
| Advance mean shock speed | absolute reference speed | 3% | 2% |
| Window pressure | absolute difference of reference mean from p₀ | 6% | 4% |
| Window radial velocity | abs(w), as in the axial test | 5% | 3% |
| Window density | absolute difference of reference mean from ρ₀ | 8% | 5% |
| I and W, separately | absolute respective reference integral | 5% | 3% |

Require finite admissible states, exit 0 at T, maximum gas |Cu−0.25| ≤1e−11, no missing or duplicated transfers, no creation, failed routes, conversion failures, invalid states or traction floors. No fallback should occur in this connected annulus. Check both the phase-1 sequence and terminal record. Use [the per-radian face ledger](../../pluto/lip/wall_move.c#L49) from wall_epochs.log, with differences from initial values. For gas on the right I_r is positive on both branches and W = w I_r is signed. Compare I_r and W as totals against the continuous integrals. Never divide them by a single constant wall area.

**Geometry.** At every pre-, post- and terminal record form R_V(t) = V_gas(t) − V_gas(0) + swept_V(t) − swept_V(0). Use the signed, RK-weighted swept volume actually booked at the staircase face, Σ w r_face Δz Δt_stage. Normalize by the *instantaneous analytic* area per radian L_z R(t). Require max_t |R_V(t)|/[L_z R(t)] ≤ Δr. This is the local volume-to-length conversion dV/dR in magnitude and reduces to [the planar convention](gate3_piston.md#L68) at constant area. Separately check the exact staircase volume L_z [1.25² − (n_s Δr)²]/2 with n_s from the committed mask. Phase 0 still holds the previous mask. Do not replace the swept ledger with an analytic integral, which would hide an area or sign error.

**Conservation.** For each conserved component use the signed gas inventory Q and cumulative signed input B, including measured boundary fluxes. Follow the T117 ideal balance convention (`D:/sim_tools/T117/be_ledgers.py:43–55`). Form |Q_b−Q_a−(B_b−B_a)| / (|Q_b|+|Q_a|+|B_b−B_a|+1e−30) for each successive step and for start to finish. Include all five components, recording absolute residuals for symmetry-zero channels as well. Evaluate one reduced record per complete step including the endpoints. Check each transaction ≤1e−12, each step ≤1e−10 and ideal cumulative ≤1e−9. Mass and Cu have zero piston flux. Energy gains W. For radial momentum the continuous balance per radian is

    ΔP_r = I_r − ∫ L_z r_out (ρu²+p)_out dt + ∫∫_gas p dr dz dt

with any axial-end momentum flux included with its physical sign. Use the actual stage-weighted discrete terms for the ledger. The frozen PLUTO radial pressure split (`D:/sim_tools/T110/_pluto_src/PLUTO/Src/MHD/rhs.c:245–259`) adds −(p_+−p_-)/Δr to the area-weighted flux divergence. On this uniform mesh, when writing the ledger with full face pressures, the matching geometric term per gas cell is Δr Δz (p_+ + p_-)/2 using **the solver's split face pressures**. At the wall the momentum flux correction plus split pressure gives P_w. Count that traction once. Do not insert P_w in place of the split pressure in the geometric term. Sum owned cells and faces once across ranks with RK2 weights. Include axial momentum, both transverse boundary contributions, raw Cu and total energy. The stock ideal piston.log contains axial momentum and rank-local output. It cannot close the radial balance alone.

## 6. Order of work and disposition

1. Register this radial definition and reference protocol, then pin the T117 B-1 baseline and preflight every table. Keep the reference implementation and checker independent of the production staircase path.
2. Establish both references before the annulus batch. Check signs, wall area, axis reflection, pressure balance, terminal time, reference resolution and boundary isolation. Archive the reference version and outputs.
3. Run the eight pinned cases. Publish the switch and volume checks, full profiles, all 12 convergence decisions, scalar errors, ledger residuals, counters and the reference-sensitivity comparison. Stop and hand off on a failed gate. A missing diagnostic is open evidence.
4. Passing closes the distinct annulus portion only. [B's advance–reverse and switch restart requirement](../../docs/PREREG_v0.md#L1405), native split and full G-6 requalification retain their own evidence. The existing B-1 corrected planar result stands.

Any subsequent change to the radius, boundary problem, sign, cadence, equality rule, time, reference, resolution sequence, window, norm, area normalization or limits requires a dated justification and review **before** an affected rerun. Reusing planar jump values for radial flow, excluding near-wall cells or choosing a favourable cadence does not satisfy this specification.
