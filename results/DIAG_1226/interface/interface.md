# The copper target and plume interface · 26 December 2026

## Conclusions

1. S4r gives the gas 10.246 µJ too much through phase explosion (PE). The two parts are 5.022 µJ of liquid enthalpy left on the grid and 5.224 µJ of inconsistent vaporisation cost.
2. The kinetic energy cancels. The choice of energy zero reconciles the units of account but cannot reconcile the two constitutive laws. Knight evaporation adds 0.994 µJ.
3. Only 40.81 of the 64.94 µJ conducted to the floor falls on the modelled target. Returning all of it to the target rings would introduce a large error.
4. All five intervals give about 0.62 ng by 100 ns. The increase is in the release between 100 and 200 ns, when both emitting area-time and mean active flux rise.
5. The binary pressure rule can chatter. The data establish neither divergence nor a unique limiting PE mass. Finer target rows increasingly reuse gas states.
6. E1 conserves energy. Its crucial pressure decision is still explicit. The registered decision pair fails four comparisons, including two integrated optical energies.
7. At 60 ns the combined E1 change increases gas absorption and both outgoing masses, reduces target absorption and increases axial shock radius. The 800 ns signs are open.
8. I would test an implicit, pressure-limited release on the ring, with a common packet energy and exact exchange times. A one-cell version converges at about first order.
9. The paper can report the existing model and its sensitivities. A conserved partition, a robust evaporation reduction or predictive shock agreement requires more evidence.

## Derivations and evidence

### Audit trail

All times are solver times. All amounts below are integrals over the whole axisymmetric specimen or the indicated support. 1 ng × 1 MJ/kg = 1 µJ. The source roots used below are

- **WS** = D:/Codex/2026-11-11/wo/outputs/Claude, ws 848a2b1a. **Reviews** = WS/results/SYNC_1223. Origin had e1-target 9a2ad1ef, e1-gas e2114f86 and e1-deploy 98099384, matching the local remote-tracking refs.
- **S** = D:/sim_tools/sync_fix_83_src, 83b49f23. **T** = S/src/lipsim/target, **C** = S/pluto/lip. **Main** = D:/sim_runs/SYNC_1223/S4r_retry2_TDM51. See Main/run_manifest.json:6–15.
- **E** = D:/sim_tools/E1_records_src, 457c75cc, the recorded revision of the joined branches. See D:/sim_runs/E1/E1c_60/run_manifest.json:6–26 and WS/docs/PREREG_v0.md:1893–1908. In particular the generic launcher flags on lines 9–10 do not describe E1's dedicated receipt protocol.
- **Here** = D:/sim_runs/DIAG_1226/E. The read-only calculations are archive.py, diagnose.py and late.py. The only dynamical calculation is cell.py and its extra test in late.py. No plume or coupled simulation, solver imports, replay, build or checkout changes. Each script uses one Python process. Set TEMP and TMP to Here, put D:/sim_tools/envs/lipsim/Library/bin first on PATH and set MKL_NUM_THREADS, OMP_NUM_THREADS and OPENBLAS_NUM_THREADS to 1. Use D:/sim_tools/envs/lipsim/python.exe -B from Here. The text outputs are preserved alongside.

### 1. What the gas receives and what the target pays

Let H be the target's specific enthalpy from solid Cu at T₀, including fusion once. The table's Cu zero is a ground-state atom. With R = 130.841636 J/(kg K), the assumed neutral monatomic boiling-point vapour has h = 5RTb/2. Matching through liquid at Tb = 2835 K gives

    H_l(Tb) = 1.38710062 MJ/kg
    s = 5RTb/2 − Lv − H_l(Tb) = −5.18976052 MJ/kg
    E_g* = E_g − s M_Cu,gas                  b* = b_native − s

Lv = 4.730 MJ/kg. Apply this to Cu alone, including outflow and deposition. This is the registered boiling anchor. The tabulated enthalpy at boiling differs from the neutral anchor by about 0.027 MJ/kg, a 0.036 µJ scale for S4r PE. A consistent re-zeroing of the gas changes both b and s equally. The term −sM is not an independent source to add to PLUTO.

Sources include S/src/lipsim/eos/mixture.py:9–10, T/model.py:99–105,144–154,259, T/sync_server.py:74–77,179–189, S/data/params/registry.yaml:59,70, Reviews/astra_1223G_energy_spec.md:11–30.

For a donor row ending at tₙ the code uses its clipped temperature T, not the receiving cell temperature. Put p* = p₀ exp[(Lv/R)(1/Tb−1/T)], ρ* = p*/(RT), J = ΔM/(AΔt), u = J/ρ*. The target first advances conduction, absorbed light, Knight latent loss and unsettled mass, then extracts (H_vol−ρₜH_l(T))₊ Δz/Δt as available power. It solves

    J [ L_W(T) + (J/ρ*)²/2 ] = q_over
    L_W(T) = Lv [(Tc−T)/(Tc−Tb)]^0.38

before imposing sonic capacity and the pressure block. Unspent power goes back into the first cell. The stored variable called pe_latent already includes kinetic energy. There is no advection of the removed liquid enthalpy out of this stationary depth mesh.

The gas takes pure Cu at (ρ*,T,Y=1), with native b = e_table(ρ*,T,1) + p*/ρ* + u²/2. It uses the empirical pressure in the flow work, so p*/ρ* = RT. The EOS pressure at that density is 1.00244–1.00638 times p* on the S4r emitting states. The remap integrates donor mass, kinetic and thermal energy over actual row overlaps, then applies exposed-area and column capacity rules. The locally interpolated temperature in the receiver test only drives a counterfactual veto count. No direct normal momentum is added. At fixed cell volume add (dm,dm,0,dm b) to total mass, Cu, momentum and native total energy, then recover the mixed thermal state from (E′−|P′|²/(2M′))/M′ and the mixture EOS. The injection temperature is neither imposed on the cell nor taken from it. There is no extra piston term at the fixed floor.

Sources include T/model.py:294–316,328–385,411–430, C/lip_glue.c:213–299,601–640, C/lip_tables.c:59–105, Main/run/pluto.ini:66–85. The old comment above lip_glue.c:619 describes an earlier branch. The condition at 631 and diagnostic at 639–640 govern this run.

**Independent reconstruction.** Difference Mpe_cum and Kpe_cum, multiply by the midpoint annulus areas, take T_pe at the right end and log-interpolate the archived run/lip_tables/eos.bin. Integrate H_l(T) = H_l(Tb)+495(T−Tb) over exactly those masses. Recomputing kinetic energy from J agrees with Kpe_cum and the gas budget. Gas mass 1.32665211127 ng equals the target mass to printed precision. Capped mass 3.21×10⁻²⁵ kg and unplaced mass zero cannot explain the gap.

| S4r PE channel | µJ |
|---|---:|
| Table internal energy | 3.253253 |
| Flow work RT | 1.333200 |
| Kinetic, included on each side | 0.940458 |
| Native gas total | 5.526910 |
| Conversion −sM | +6.885007 |
| Gas on solid reference | 12.411917 |
| Watson latent alone | 1.225368 |
| Actual target charge including kinetic | 2.165826 |
| **Difference** | **10.246091** |

Equivalently, per admitted kg the difference is

    [e_table + RT − s − L_W] = H_l + [(e_table + RT − s − H_l) − L_W].

The first term integrates to 5.022236 µJ. The second integrates to 5.223855 µJ. The gas requires 6.44922 µJ of thermal energy above hot liquid against 1.22537 paid. Flow work already belongs to the enthalpy. Adding it as a separate missing charge double counts part of this difference. The split is conditional on the chosen donor and anchor. It identifies a missing inventory transfer and an incompatibility between Watson and the gas caloric EOS. R1 deliberately reported the discrepancy. It is a bookkeeping error for a claim of combined conservation and a physical modelling choice for an open calculation. Substituting H_l+L_W+s for the gas enthalpy would demand negative native thermal enthalpy near 7792 K. A first-law correction alone cannot supply real-fluid coexistence data.

For Knight, gas pressure sets the local exit Mach and (ρ_K,T_K,u_K). Its b uses table e **and table p** at that exit state. The predicted 0.376187 ng plus 0.013498 ng settled gives 0.389685 ng. The target pays only Lv on that amount. Hence 0.815123 + 2.022373 − 1.843211 = 0.994285 µJ. The actual end mismatch in mass is −3.06×10⁻²¹ kg, equivalent to about −1.45×10⁻⁸ µJ. The archive does not separately log Knight kinetic energy on this path. The summed 11.24038 µJ is 36.7% of target absorption and 2.86% of incident light. The PE term alone is 33.45% and 2.60%. The target ledger itself gives 30.63087 ≈ 26.62184 + 1.84321 + 2.16583. The optical ledger gives 30.48076 µJ to the target, a separate 0.15011 µJ quadrature difference.

Sources include Main/source/source_meta.json:5–15,31–60, Main/run/budget.csv:1,1603, T/sync_server.py:121–171, C/lip_physics.c:33–71, C/lip_glue.c:582–614, Here/archive.py:44–66 and ledger_check.txt:17–21. See also WS/docs/PREREG_v0.md:1793–1798, Reviews/astra_1223F_review.md:22–30. That review's 8.71 µJ is for it15.

**Wall and condensation.** These are independent physical return paths in the same combined balance. Conductive heat changes sign, is limited by available gas energy and transports no mass. Condensation removes effusive Cu energy e+p/(2ρ)+v²/2 with its momentum and mass. The 3.31302 µJ native loss converts to 5.19351 µJ on the solid reference. Subtracting M_C H_l(Tb) gives the quoted 4.69090 µJ relative to already deposited boiling liquid. It would be wrong to credit both 5.19 and 4.69.

I integrated the 128,001 client transfers, including FINAL, from Main/source/sync_journal.bin using the exact squared-radius overlap out to 28.0978 µm (last centre 27.5 µm). For the fractional boundary column this assumes uniform areal transfer as in the server. Signed wall heat inside/outside is 40.8122/24.1258 µJ. Condensate inside/outside is 0.12508/0.23726 ng, carrying 2.4673/2.7262 µJ on the solid reference, or 2.2938/2.3971 µJ of boiling-reference heat. Already 40.316 µJ of the inner wall heat has arrived by 100 ns. Use the inner 43.28 µJ as a fixed-history energy scale. Crediting it and charging both missing outgoing costs gives about +32.04 µJ for the target before changing any trajectory or laser quadrature. This is not a prediction of stored heat. The exterior needs its own substrate or external reservoir. The floor heat far exceeds the source surplus and cannot be cancelled against it to infer a correction to laser absorption.

Sources include C/lip_glue.c:548–578,650–674, T/sync_server.py:35–56,134–149, E/scripts/score_sync.py:223–231,284–310, Here/archive.py:24–44, ledger_check.txt:22–26. Reviews/astra_1223H_transport.md:57 and astra_1223J_transport_spec.md:41–59 discuss other cases. No extrapolation from their late snapshots was used.

### 2. What actually grows with refinement

I computed Cu masses from donor increments. Intervals are in ps, masses in ng and energies in µJ. The final three runs have rebuilt parcel inputs. S5r target output is the completed journal reconstruction, with its original close failure preserved.

| Run | ps | PE to 100 ns | PE 100–200 ns | Total | PE charge | Surplus | Mass at sonic cap | Held rows 100–200 ns |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S1 | 50 | .6212 | .3256 | .9468 | 1.7295 | 6.9053 | 49% | 0% |
| S2 | 25 | .6334 | .4414 | 1.0748 | 1.8456 | 8.0732 | 59% | 0% |
| S3r | 12.5 | .6309 | .6099 | 1.2408 | 2.0764 | 9.4822 | 73% | 13% |
| S4r | 6.25 | .6252 | .7015 | 1.3267 | 2.1658 | 10.2461 | 78% | 33% |
| S5r | 3.125 | .6131 | .8314 | 1.4445 | 2.3471 | 11.1993 | 81% | 64% |

There is no subsequent PE. At 60 ns PE actually falls from 0.2316 to 0.2053 ng. Over 100–200 ns, the identity M = (active area × time) × (mean active flux) gives 1674, 1869, 2335, 2468, 2702 µm² ns and 195, 236, 261, 284, 308 thousand kg m⁻² s⁻¹. Both factors increase at every level. The late charge rises from 0.623 to 1.440 µJ while late laser absorption falls from 1.252 to 1.030 µJ. On S5r at least 0.409 µJ must come from earlier storage or other net credits even before paying late evaporation. Early target absorption increases from 26.34 to 30.61 µJ. The fixed-grid target stores this energy and redistributes it by conduction. A falling cap can release inventory even with little new light.

The mass-weighted emitting temperature rises 7585→7685 K. More of the mass leaves just below the upper stop. Watson becomes cheaper, whereas kinetic cost increases. Overall the charge per kg falls 1.827→1.625 MJ/kg and the surplus per kg rises 7.293→7.753 MJ/kg. On the last pair the late cost per kg changes just 1.738→1.732 MJ/kg while the late charge grows 18%. A cheaper latent heat alone cannot explain this trend. The archive supports a larger, faster late release after different early shielding and storage. It cannot assign separate causal percentages to feedback, pressure sampling, depth discretisation and the switch.

The target uses a time mean of completed gas steps mapped linearly to ring centres. It sets Tℓ = clip(Tsat(p̄),7020,7792.2 K). Between 202.85 and 337.91 MPa, p*(Tℓ) = p̄, and ejection at that equality is allowed. Only p̄ ≥ p_b = p*(0.999 Tc) ≈ 337.91 MPa blocks PE. The 65.63% receiver statistic concerns a different, local pressure and interpolated temperature. It is neither a mass error nor an available estimate of how much a new veto would remove. A blocked row stores its surplus. The next open row can release it at a rate proportional to stored excess divided by the new interval, until choked. Less delay can reduce pressure overshoot and permit more release, but opposing changes in storage and optical feedback can reverse the sign.

For example, freeze the remaining dynamics and take x = p−p_b, xₙ₊₁ = a xₙ + h(b Jₙ−d), 0<a≤1, 0<d<b Jmax. A trial with no emission predicts negative x near zero, a full trial positive x. Reapplying the binary rule to the trial has no fixed point there. In the symmetric case b Jmax = 2d the explicit map has a two-cycle ±hd/(1+a). A shrinking pressure oscillation can coexist with full flux oscillations. Summing the recurrence for a = 1−O(h) on a sliding segment with x = O(h) gives mean J → d/b. It proves neither monotone growth nor absence of a weak limit. A finite sonic bound and finite area bound integrated mass, but boundedness alone gives no unique limit. Nonlinear packet energy also makes a burst average different from a steady flux at the mean rate.

On the actual clock a row can reuse the old pressure and transmission without repeating extensive transfers. Halving a row below a gas step does not halve the delay. S4r/S5r have 47,955/61,074 nonempty exchanges for 128,000/256,000 rows. A limit at fixed hydro stepping, if it exists, is a sampled forcing problem. A coupled continuum-in-time claim needs joint refinement. The finest pressure difference 0.12688 fails 0.10. Its squared difference is concentrated near the axis and in 100–200 solver ns. Neither a power-law extrapolation of these five masses nor proof that no limit exists follows.

Sources include ledger_check.txt:2–32, late.py:4–19, late_results.txt:1–20. The five source paths are enumerated in archive.py:46–49. For S5r use SYNC_1223/completed/S5r_TDM51_0020/source and the original gas directory. T/model.py:176–192,328–383, C/lip_sync.c:142–171, WS/docs/PREREG_v0.md:805–807,1939–1946,1954–1970, WS/docs/DECISIONS.md:2744–2755,2807–2821, WS/docs/PAPER_FIGURE_CAPTIONS.md:195, Reviews/astra_1224D_threshold.md:5–27.

### 3. Why E1 failed

**Physical sensitivity.** The pressure curve has d ln p*/dT = Lv/(RT²) ≈ 6.4×10⁻⁴ K⁻¹ at 7500 K. A 100 K change is about 18 MPa there. The moving clip can pin the surface near coexistence and Knight emission is unilateral. Low-pressure overlaps emit while high-pressure neighbours do not supply a cancelling negative Knight flux. PE, vapour shielding, radiation, wall heat, stored enthalpy and recession respond together. In the old model L_W changes rapidly near Tc. E1 removes that cost law but retains the pressure clip, choke and storage. At 60 ns E1c has received 23.116 µJ of wall heat inside the target and only 16.061 µJ of target laser heat. E1b/c peak first-cell enthalpy equivalents are 60.4/62.1 kK with 0.211/0.226 µJ of residual excess at the endpoint. These are extrapolated storage states, not credible liquid temperatures or a resolved supercritical expansion.

**Time integration.** The first target scheme missed the steady PE profile gate (1.08% versus 1%). R1 introduced a massless surface trace and exact half-cell conduction. R2 corrected the ring-centre versus overlap Knight predictor. The 457c75cc build added root records and refusals. These earlier failures are distinct from the final pair. E1 splits a source step across knots, predicts using preceding segment histories, serves one packet per ring, then resolves the target from its saved state with actual accepted receipts. It cannot change the pressure and shielding already experienced by the gas. Even the lag diagnostic recomputes PE holding the original Tℓ and blocked flag. It does not ask whether the new pressure changes that flag.

I read the actual e1_rows.bin using each e1_meta.json rows_dtype. The number of changes in the blocked flag across rings is 1164, 1903, 3169. Of actual PE mass, 89.5%, 79.1%, 73.3% is on rows whose **own** returned ring pressure reaches the fixed stop, despite the earlier decision to emit. About 86% is at capacity in b and c. This is different again from the live donor diagnostic. It shows the scale of delayed feedback, not the size of a counterfactual mass reduction. Temporal alternation of consecutive accepted rows should also be distinguished from repeated trials of the same interval. The separate coarse rollback test at 26.60 ns first alternated the number of hydro steps (15/16). From 27.00 ns it also alternated the block at equal step count. About 70% of intervals converged through 60 ns. Clipping the endpoint addresses the former. Longer windows cannot supply a missing binary root.

**What the test measures.** The individual first-law residuals a/b/c are −3.93, −7.83, −4.70 ×10⁻¹⁸ J. The lag scores are 1.317%, 0.652%, 0.212% against 1%. E1a is a diagnostic failure. E1b and c pass individually. The amended, prospectively designated b/c comparison uses the finer reference and requires every limit.

| Measure | a/b | b/c | Limit |
|---|---:|---:|---:|
| Wall p, relative L² | .10878 | **.10935** | .10 |
| Transmission RMS | .01314 | .01464 | .05 |
| Ring impulse | .05523 | .07665 | .10 |
| Gross K+PE | .05056 | .08021 | .10 |
| Gas absorption | .03340 | **.05989** | .05 |
| Target absorption | .06129 | **.07940** | .05 |
| Stored energy | .03651 | .03675 | .05 |
| Absolute binned wall heat | .01291 | .00234 | .05 |
| Recession profile | .25993 | **.15973** | .10 |

Pressure uses the unweighted norm of 120 half-ns bins × 24 rings, pre-step samples, without a time shift. The axis has a small area but equal statistical weight. I recover 54.2% of b/c squared error inside 3 µm and 58.6% from 40 ns onward. The time-mean difference alone gives a 0.0676 lower bound in the same normalisation. Recession uses ΣA|d_b−d_c|/ΣA|d_c|. Taking the absolute value after summation would give only 0.0753. At 2.39 µm recession goes 184→135 nm and at 3.59 µm 92→134 nm. Cancellation hides real redistribution. The optical changes are 6.10 and 1.28 µJ on different denominators. Smoothing pressure cannot make these pass. The test samples a partly completed pulse near peak power, before droplet launch at 84.68 ns and most release. It is an effective rejection test and a poor estimator of late bias.

Sources include WS/docs/PREREG_v0.md:1803–1817,1834–1850,1865–1869,1881–1908,1954–1958, WS/docs/DECISIONS.md:2691–2708,2726–2740,2752–2753. Reviews/astra_1223I_e1_target.md:7–21, astra_1223K_surface.md:7–25, astra_1223L_lag.md:5–13, astra_1224C_threshold.md:21–33. E/src/lipsim/target/e1_target.py:838–888,912–945,962–971, E/pluto/lip/lip_e1.c:273–306,399–454, E/scripts/score_e1.py:496–513, score_sync.py:548–557. Reviews/E1_60ns.md:5–31 and E1_pair_score.json:27600–27608,27749–27757. ledger_check.txt:37–59, diagnose.py:17–38, spatial.txt:5–39.

### 4. Effect on the paper's claims

Compare the corrected-conduction live G3 controls and E1 at the **same** interval and 60 ns endpoint. Same production tables and grid, no parcels yet. All numbers are measured diagnostic contrasts. In the first two numeric columns the units and quantity are given at left. Differences are E1 minus G3.

| Quantity | G3 12.5 ps | E1c | Δ at 12.5 ps | Δ at 25 ps | Δ at 50 ps, a failed |
|---|---:|---:|---:|---:|---:|
| Gas laser, µJ | 81.449 | 101.791 | +20.34 | +22.55 | +23.49 |
| Target laser, µJ | 17.209 | 16.061 | −1.15 | −1.58 | −1.81 |
| Gross Knight, ng | .00923 | .01624 | +.00701 | +.00530 | +.00243 |
| PE, ng | .22139 | .27886 | +.05747 | +.07083 | +.08208 |
| Whole floor heat, µJ | 22.672 | 24.395 | +1.72 | +1.45 | +1.15 |
| Axial shock, µm | 135.09 | 147.48 | +12.39 | +12.84 | +12.84 |

At 12.5 ps this is +25%, −6.7%, +76% on a small Knight base, +26% PE, +7.6% floor heat and +9.2% in radius. The incident energy is already 226.78 µJ. The larger gas uptake comes mainly from less escaping light, not a matching loss of target light. In E1c 23.116 µJ returns and 1.279 µJ goes to the exterior. Wall heat remains a gas debit even when it is returned. These runs change multiple mechanisms, including the heat feedback, emission costs, surface trace, geometry, partition fix, mapping and clocks. There is no identified matched heat-only A2 in these archives. Charging the missing cost at fixed energy would favour *less* mass. For example 2.166 µJ divided by 9.356 MJ/kg of average outgoing solid-reference PE enthalpy gives only 0.232 ng if it were the sole supply. This intentionally excludes hot liquid carried out and all returns and is not a prediction or bound.

At 800 ns S4r has 181.74 µJ gas absorption, 30.48 µJ target absorption and 181.39 µJ escape. A 0.35 µJ gas–escape ordering is fragile. Gas and escape each well above target and floor loss above radiation (64.94 versus 35.51 µJ) are plausible qualitative features across the archived settings. They remain untested with a qualified correction. S4r→S5r alone moves gas by −4.81 µJ, target by +1.01, PE by +0.118 ng, Knight by +0.0263 ng and floor heat by −2.72 µJ. These are numerical sensitivities, not uncertainty bars for E1.

The paper's gross evaporation includes the tiny parcel component (about 0.0069 ng in S4r). The 0.397 versus about 0.64 ng contrast with prescribed C1 would require about 0.24 ng additional evaporation to erase with C1 held fixed. A +0.007 ng early contrast does not test that margin. There is no basis for scaling all 800 ns masses by early ratios. The 60 ns results predate the 100–200 ns release. A conserving prescribed comparator also needs specification.

The shock comparison reads the last axis cell above 1.2 times the far-corner median, exactly the Fig. 2c criterion. At 60 ns, before the time offset, the fine contrast is five axial cells. No Sedov scaling or extrapolation is needed for this measurement. The late log-RMS difference of 0.018 from 150 ns onward is small enough to be vulnerable to a few-percent systematic change. At 800 ns the last two frozen tracks even land on the same 760.9 µm cell. Neither this coincidence nor the early increase fixes the late sign, the calibrated agreement, brightness or spatter.

Sources include D:/sim_runs/SYNC_1223/G3_{050,025,0125}_TDM51 and D:/sim_runs/E1/E1{a,b,c}_60, run/budget.csv:1,123, run/dbl.out:25, run/data.0024.dbl, run/grid.out:200–469. K = M_src + M_recondensed − M_pe before parcel launch. E1c_60/source/e1_summary.json:47–57,400–440. ledger_check.txt:33–59 and spatial.txt:1–16. WS/scripts/shock_track.py:21–41, WS/docs/PAPER_FIGURE_CAPTIONS.md:35–45,55–78, WS/docs/SI_METHODS.md:57–76, WS/docs/PREREG_v0.md:1787–1789.

## Proposed method and verification

### Conservative implicit surface solve

Register a new method before any joined test. Keep the empirical saturation curve and the fixed upper threshold. Use a **current end-of-interval ring pressure** rather than the delayed one. That time level and the equality rule change the discretisation. A donor-cell veto at p*(Tℓ) changes both the threshold and spatial law and was withdrawn. End pressure is the EOS pressure of the trial gas after the interval's updates, mapped at ring centres as today. Continue to log the original pre-step bin means for scoring. The endpoint choice gives the constraint a direct response to the admitted mass even for one step.

1. Start from saved target enthalpies Hᵢ, recession d, melt history, gas conserved cells, parcels, masks and clocks. Unknowns per ring are Hᵢ′, the massless face Hf, d′, emitted PE rate J per open area, pressure p and optical return. Unknowns per touching gas column are the updated conserved state, gas temperature and pressure, energy-limited wall exchange, and individual overlap K/P/C receipts. The surface temperature seen by the gas is Ts=min[T(Hf),Tℓ(p)]. Use genuine Hf in the conduction and advection terms. Track excess in cell enthalpy once.
2. Invert the pressure table at (Tℓ,Y=1) for ρv with p_EOS=p*(Tℓ). Require a unique stable state. Let Jₛ=ρv a_EOS, bP=e+p*/ρv+(J/ρv)²/2. Use the separate Knight exit and its full table stagnation enthalpy at trial pressure on each overlap. Condense only on nonemitting overlaps with the actual limited effusive packet removed from gas. Use the same velocity for its momentum and kinetic debit. Keep the stationary-support convention, no second kinetic or recoil-work term. Log omitted impulse and simultaneous K+P loading. This is a first-law closure, not a flash EOS or proof of one shared sonic throat.
3. Use exposed overlaps Aₖᵢ, with no renormalisation. For each channel sum dm=Jₖᵢ Aₖᵢ Δt over segments. Divide by full ring area and interval h to get jₐ. Likewise Bₐ=Σdm(bₐ−s)/(Aₖh). Let j=jK+jP−jC, d′=d+h j/ρₜ. Use the same absorbed light as the gas laser ledger. Solve the signed conductive loss W simultaneously with the wall-cell temperature, with the gas availability limiter shared once. Exterior overlaps enter an exterior collector. Covered emission never enters a debit.
4. In depth x measured inward from the moving surface, with K(T)=∫k(T)dT and δ=Δx₁/2, solve backward Euler

       ρₜ Δxᵢ (Hᵢ′−Hᵢ) = h (F_left−F_right)
       F = −k ∂xT − j H_up
       F₀ = [K(Tf)−K(T₁′)]/δ − jHf = qL + W − BK − BP + BC.

   Use the intramaterial upwind donor for velocity −j/ρₜ, deep replacement at H=0 on recession and explicit bottom export on deposition. For the split conductive term the additional vapour cost is b⋆−Hf. Subtracting full b⋆ on top of the removed liquid would charge it twice. The gas gets the accepted native packets once. Thus ΔEt + ΔEg⋆ = Lt + Lg − radiation − bottom − exterior − open boundary + parcels⋆ + refill⋆ − unplaced⋆, with signs fixed by Reviews/astra_1223G_energy_spec.md:87–96. Also reconcile Cu, mixed mass, laser and final inventories independently.
5. For an open ring define dimensionless g=(Hf−H_l(Tℓ))/H₀, c=(p_b−p)/p_b, with H₀ any positive numerical scale. Set y=J/Jₛ. Solve

       y = projection_[0,1](y + min(g,c)).

   This requires zero release if either constraint is violated, full rate if both have strict slack for emission, and an intermediate rate only at an active thermal or pressure bound. If p>p_b for other reasons, allow it with J=0. There is no artificial global pressure ceiling. At p=p_b and g<0 there is still no mass. At p<p_b, g=0 gives energy-limited release. With g>0 and p=p_b retain what cannot leave. Sealed area forces zero. This formulation uses the actual, re-solved face as the energy test. A formulation with a separately computed maximal thermally feasible offer must instead use the box [0,J_offer]. The simple product J(p_b−p)=0 incorrectly forbids subthreshold boiling.
6. **Choice at equality.** I propose continuous partial flow at speed J/ρv. A rapid on/off mixture would instead average both mass and the *full on-state energy*, including kinetic energy proportional to ⟨J³⟩. These are different models. A convexified burst model must multiply the entire vector of fluxes by the duty fraction and handle the off-state condensation and heat consistently. Declare the choice and compare the two in a sensitivity test. No adjustable relaxation or duty parameter is implied.

### How to solve it with the current wire

Retain the E1 v2 axes, open areas, segment receipts, ring packets (Ts, α, Tℓ, ρv, h_v, a, J) and terminal transaction. Add interval and trial identifiers, end pressure, trial status, restore and commit. Predict from the last committed row. For each trial the gas starts from the same state, takes safe hydro substeps ending exactly at the knot, and returns transmission, end pressures, extensive accepted receipts, overlap history and signed heat. Forbid advance into the next row, preserve the unrestricted step-growth reference and recompute CFL limits. Restore all state including counters, parcel and wall changes, steps and output buffers between trials. Commit once, including the final row.

Start with a deterministic conservative substep schedule per trial interval, cut back and retry from the checkpoint if unsafe, and split at mask events. This avoids differentiating across changes of step count. Eliminate depth columns by tridiagonal solves and the gas by its trial response. Use an active-set or semismooth Newton solve in ring variables with a safeguarded line search. On a scalar monotone segment first evaluate zero and full release. If neither is admissible bracket the first binding constraint. For shared cells or lateral gas coupling solve the joint system. Scalar bisection alone is unjustified there. Split melt, pressure, mask, condensation and EOS branches explicitly. Require continuity, admissibility, a unique rising continuation and bounded residuals. Reject a sign jump or a nonunique coupled branch and record it. Repeated failure means the physical closure needs revision.

For the reference implementation iterate the complete interval, including light and wall response. A cheaper future implementation could iterate a local gas source block with conservative transport predictors and a checked outer correction. Do not assume they are equivalent. In the small-h limit the pressure constraint selects the flux making dp/dt=0 on a sustained active segment, or a bound when no inward correction is needed. A unique limit needs a regular gas/thermal response and a unique stable active set. On a single monotone branch, if pressure increases and thermal excess decreases with J, the minimum residual decreases through its root, giving uniqueness. For several rings check the coupled response and refinement explicitly. No proof for arbitrary PLUTO trajectories is claimed.

Implementation references include E/pluto/lip/lip_e1.c:273–310,347–457, E/src/lipsim/target/e1_target.py:319–328,838–888,912–970. Reviews/astra_1223G_energy_spec.md:32–38,59–77, astra_1223K_surface.md:7–27, astra_1224D_threshold.md:13–33.

### Standalone one-cell check

The test is dimensionless. H is the target energy, p is proportional to fixed-volume ideal gas energy, M is emitted mass, W is heat to the target. A gas mass ledger vents at the same fractional rate as energy. Initial H,p are 0.4,0.25. For a unit thermal threshold, pressure threshold and capacity,

    H′−H = h [L+W−B(J)]               p′−p = h [S+B(J)−W−0.8p′]
    W = 0.35 [p′−min(H′,1)]           B(J) = 1.4J+0.2J³
    M′−M = h J                        y=J, g=H′−1, c=1−p′.

The constants exercise the switch and have no fitted Cu meaning. L,S are piecewise external powers in cell.py:3–6. Adding the equations fixes C = H′+(1+0.8h)p′. On each linear heat branch p′ strictly increases with B, while H′ decreases. The first binding ceiling is min(1,(C−1)/(1+0.8h)). Select zero if the zero-transfer pressure already meets or exceeds it, full if full pressure is below it, otherwise uniquely invert B at that ceiling. This is a direct solution of the projected condition with exact heat cancellation. The code asserts each separate balance, complementarity and measures accumulated Cu and energy errors. It has no ionisation, real Cu tables, recession profile, Knight layer, condensation, hydrodynamic mesh or optics.

| h | Emitted mass | Maximum error in H,p,M,∫W at common samples | Transitions |
|---|---:|---:|---:|
| 1/16 | 2.934871 | .013626 | 4 |
| 1/32 | 2.936337 | .006974 | 4 |
| 1/64 | 2.937336 | .003483 | 4 |
| 1/128 | 2.937786 | .001740 | 4 |
| 1/256 | 2.937985 | .000863 | 4 |
| 1/512 | 2.938105 | .000425 | 4 |

Reference h=1/16384 gives 2.938227. The observed order is about one. Through h=1/1024 the largest cumulative ledger error is 2.4×10⁻¹². A second forcing visits all four branches and reduces the max error .0421→.000868 from 1/16 to 1/512 with irregular ratios. The first forcing with only the pressure decision lagged gives 64→1958 transitions over the table and approaches about 2.755 emitted mass. Its difference from the implicit solution is a **model contrast**, not a truncation error estimate for the binary law.

An exact sliding test explains why. At p=1, H=2 and L=0.8, S=0, continuous release satisfies 1.4J+0.2J³=0.8, hence J=0.5479283. A binary source at unit capacity spends half its time on to carry 0.8, giving mean J=0.5. At h=1/1024 the binary end pressure is 1.000386 and the implicit end pressure 1. Both transfer 0.8 energy per time. Even pressure convergence and exact energy balance together would not determine mass without stating the equality physics. See cell.py:7–79, cell_results.txt:1–28 and late_results.txt:21–32.

### Work, computing time and publication judgment

Use the existing tested E1 packet, target and ledger infrastructure. My planning estimate for one experienced developer is 2–4 days for the branch and recorded-state tests, 5–10 for exact clocks, transactional MPI rollback and the coupled solve, and 3–6 for independent balances, restart/replay checks, depth and convergence diagnostics. Allow roughly 2–4 working weeks plus queue time and more if coupled roots are ambiguous. Developing a credible near-critical multiphase EOS lies outside that estimate.

The archived 16-rank 60 ns members took 5723, 5895 and 5897 s (E1a/b/c run_manifest.json:108). S4r/S5r at 800 ns took 17954/17887 s (run_manifest.json:59). The long baseline is about five hours per member. There is no measured E1 long run. A useful planning scenario with 3–6 full gas passes per accepted interval is 5–10 hours per 60 ns member and 15–30 hours per 800 ns member before clipping and I/O penalties. A pair at each horizon then takes about 40–80 serial wall hours or 640–1280 rank-hours. Over 800 ns, forcing exact 6.25/3.125 ps endpoints alone requires at least 128k/256k hydro steps versus about 92k/93k before. If per-step work dominates, these counts raise the reference cost by factors of at least 1.4 and 2.75, respectively, relative to the old step counts. Replays, a third pair member, solver cutbacks and parcel rebuilds are additional. These are scenarios, not promises. Benchmark a short difficult segment first. No production work was launched or scheduled.

After 28 December I would preregister the equality and timing rules, replay states on both sides of the stop, test mixed and sealed overlaps and MPI ownership, verify the original profile, root, thermal and energy gates, then test through 26–27 ns, through 60 ns and through the 100–200 ns release. Keep every original failure. Require separate gas-step and coupling refinements, target-depth and gas-grid checks, matched parcel inputs, replay and an independently closed combined balance before an 800 ns claim. Isolate the heat return with a matched control and separate recession and packet changes where admissible.

A referee can reasonably accept a transparent study of this particular open model. I would retain S4r for that purpose and put the discrepancy and failed refinement in the main text as well as the SI. I would require qualified new results for a quantitative energy partition, a physical claim that coupling suppresses evaporation, or an independent shock prediction. Expect requests for the common-reference balance with exterior support, the pressure variable and equality convention, separate K/P/C and gross/net Cu, sensitivity to retained supercritical energy and grid/time steps, and a shock comparison with the 28 ns calibration disclosed. A first-law pass is necessary for the stronger claims and insufficient to validate the phase physics.

## Suggested limitations text

On a common copper energy reference, phase explosion and evaporation supplied the gas with 10.2 and 1.0 µJ more than the target lost, respectively, and the target received neither conductive heat nor the energy carried back by recondensing copper. Of the 64.9 µJ conducted to the floor, 40.8 µJ fell within the modelled target rings. Phase-explosion mass increased from 0.95 to 1.44 ng across five exchange intervals, and an energy-conserving variant failed its 60 ns refinement test, leaving the effects on laser absorption, evaporation and late shock agreement unresolved.
