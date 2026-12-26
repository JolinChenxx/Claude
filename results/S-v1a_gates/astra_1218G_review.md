# S-v1a independent review • T109 • 1218-G

**Hold scoring and replace ctrlW800 for the proposed common solver fixes.** Keep the run and streams as engineering evidence.

**X** lost its upper supply at a staircase switch. Outflow through the two open faces explains the subsequent drain. The last decade of density is outside the EOS table. The negative energy occurs during RKL, and PLUTO's PVTE recovery reads an uninitialized variable.

**F** exposes a non-monotone Van Leer reconstruction on this mesh. Wall-dependent flow supplies the triggering stencil. The data do not identify a particular wave.

**Priority** — guard PVTE conversion, fix the common parabolic update and bound PLM on the existing grid. Recheck the thermodynamic range. Defer pocket flattening and regridding. Reject a production mass floor.

Reviewed ws `edf80925`, [analysis](T109_NaN_analysis.md), [report](T109_report.md) and saved outputs only. No solver run or code change. T109 used `be0846f7`. The intervening solver diff changes replay handling in `lip_glue.c`, outside these dry paths. Code lines below refer to `pluto/lip/` at review HEAD or **Src/** inside `third_party/pluto/pluto-4.4-patch4.tar.gz`. **Raw/** denotes `D:\sim_runs\T109\`. Units are µm, ns, kg/m³, km/s and MPa unless given otherwise.

## 1. X — a newly roofed corner with two exits

**The 83.5 ns transition matters.** [Frame 84](T109/nan_dryX_mC2/frame84_mask_11x11.npz) distinguishes the stationary control ring on the left from a one-cell VOF roof above. In Raw/dryX_mC2/`wall_epochs.log`, step 46620 at 83.500270013 ns changes two cells. Comparing frames 83 and 84 of its v2b `lip_tables/wall.bin` gives the following.

| Centre | Change | Consequence |
|---|---|---|
| (12.75, 2.875) | gas → solid, (wr,wz) = (+235.227,+29.722) m/s | The old gas routes to persistent gas at (13.25, 2.875) by +r alignment. This closes the inflow from above. |
| (11.75, 3.125) | solid → gas | Its face donors exclude the pocket. |
| (12.75, 2.625) | gas throughout | Neither covered nor a donor. No further switch through 47045. |

The changes in cumulative covered and uncovered volumes are 1.59375 and 1.46875 µm³/rad, exactly the two cell volumes. No fallback. The [last epoch](T109/nan_dryX_mC2/restart_epoch_tail.log) has 91 transactions, zero created/failed/remap-C2P, max relative residual 3.110e−16. See `wall_move.c:228–238,250–275,296–299,389–405,409–455,463–486,565–586`. Table mode commits once, then resets only solid primitives. The legacy upward push is disabled (`init.c:132–135,194–230,234–248`). A clean transaction does not guarantee subsequent stage positivity.

| Raw/scheduled_dryX_mC2 DBL | t | Pocket ρ | vr, vz | Observation |
|---|---:|---:|---:|---|
| 0053 | 83.49841 | 3.5422e−3 | +7.20, −8.90 | gas above, ρ = 8.896e−3 and vz = −7.04 |
| 0054 | 83.54917 | 3.7980e−4 | +4.16, −6.07 | roof present |
| 0059 → 0060 | 83.79956 → 83.84897 | 1.0944e−5 → 6.6718e−6 | | crosses EOS lower density edge |
| 0063 | 83.99891 | 7.6099e−7 | +0.468, −1.778 | raw tr1 = 1.004294, T = 7083 K |
| 0064 → 0065 | 84.04909 → 84.09967 | 4.5546e−7 → 2.9808e−7 | | DBL T ≈ 200 K in both |

The last three densities also match [0063](T109/nan_dryX_mC2/restart_data.0063.npz), [0064](T109/nan_dryX_mC2/restart_data.0064.npz) and [0065](T109/nan_dryX_mC2/restart_data.0065.npz). At 0063 the right and lower cells are moving **away** at +6.457 radial and −8.612 axial. High adjacent pressure alone does not imply refill.

**Wall flux audit.** The left face has w = 0 by control precedence, so the symmetric Riemann solution supplies zero mass flux to roundoff. The roof uses **wz = +0.029722**, including in the mirror 2wz − vz. Its large wr is tangential here. The post-Riemann hook clears every moving-face flux, then restores normal traction minus the split pressure and energy Pw·w. For this roof the gas gets −Pw A and −Pw wz A per unit time. It can lose energy, never mass, through this term. See `fluid_interface_boundary.c:25,36–87`, `plm_states.c:337–380`, `update_stage.c:223–244`, `wall_move.c:35–40,49–84,182–189,481–485`. Heat and Cu flux are zero on both walls (`init.c:176–180`, `tc_flux.c:226–234`). The roof already triggers axial first order. The inner ring is thick. Actual NGHOST is **3** (rank logs and Src/get_nghost.c:48–57), despite amendment E's “2 cells”.

Radial continuity uses area-weighted fluxes. The separate pressure difference acts only on radial momentum (Src/MHD/rhs.c:74–80,245–259,528–535, rhs_source.c:201–210). With per-radian wall impulse based on full traction, add the equivalent geometric pressure term **+Δr Δz (p⁺ + p⁻)/2** per cell per unit time, using the solver's split face pressures. This follows by expanding −r Δz (p⁺−p⁻). It cancels uniform-pressure area imbalance, including at an inner wall. No radial mass sink follows from it.

### A check on the saved fields

I recomputed instantaneous open-face mass fluxes from full DBLs using cylindrical PLM, the thin-roof rule, tabulated sound speed, Davis speeds and unflagged HLLC (Src/HD/hll_speed.c:19,76–90, hllc.c:61–125,175–186, `lip_tables.c:146–161`). Compare **13 Fr/(12.75 × 0.5 ρ) − Fz/(0.25 ρ)** with **(ρₙ − ρₙ₊₁)/(ρₙ Δtₙ)** from the [probe](T109/nan_dryX_mC2/probe_cell_series.csv), lines 15, 789, 1248 and their successors nine rows later. Fluxes are positive in the coordinate direction. Both chosen even steps start with hydro.

| Step | Right loss | Bottom loss | Sum | Observed loss, ns⁻¹ |
|---:|---:|---:|---:|---:|
| 46808 | 1.91 | 9.20 | 11.11 | 11.03 |
| 46894 | 2.01 | 14.42 | 16.43 | 16.48 |
| 46945 | 1.69 | 12.82 | 14.51 | 14.75 |

The third row starts with the source split. Reproduce the estimates with the right-neighbour stencil at r = 12.75, 13.25, 13.75 and the lower-neighbour stencil at z = 2.125, 2.375, 2.625. Mirror the inner neighbour, take the axial pocket state piecewise constant and use raw tr1 with the EOS lookup clamp. These are estimates from entry states. Flags, intermediate RK states and exact time-integrated face fluxes were not saved. Even a fully first-order stencil at 46808 gives 3.57 + 9.19 ns⁻¹ outward. The stronger integral check is independent of reconstruction. This cell is above the floor, before DROP_T0 = 84.67847 ns, with no switch, no RKL mass variable and no other local mass source (`lip_glue.c:559,592–606,680–698,726–743`, `rkl.c:139–145`). Thus its measured volume times density loss must leave through the open faces under the stated wall rules. Exact face-by-face closure would need both RK fluxes.

**Verdict.** A real rarefaction in the discrete gas is plausible. The sudden loss of a full face and the severity of the vacuum are staircase-sensitive. The evidence supports neither leakage nor a resolved physical vacuum. Test convergence of the minimum, integrated depleted mass and pressure impulse with finer geometry/grid and the registered cadence check.

### The failure sequence is different from the analysis

* The actual `eos.bin` starts at ρ = 1e−5 and T ≈ 200 K. Pressure lookup clamps log ρ while internal energy density still multiplies by actual ρ (`lip_tables.c:59–76,101–128`, `internal_energy.c:9–22`). At 0063 the right-face arithmetic density exceeds the pocket density by ≈3074×. The stage estimate uses face κ/(ρ cv), while the cell must absorb the divergence with its own heat capacity. This ratio signals a stiffness risk, not a measured timestep error. Cu diffusion and its enthalpy flux also operate (`tc_flux.c:126,152–188`, `tc_rhs.c:73–107`, `parabolic_update.c:383–392,461–470,599–610`). Raw tr1 already exceeds one. `lip_glue.c:166–170,541–559,760,797,844–852` clips Y for sources and inventory, potentially hiding a Cu defect.
* [Original warnings](T109/nan_dryX_mC2/original_ConsToPrim.tsv), lines 2 and 5023–5026, and probe lines 1356, 1365, 2148 show 46957/stage 25, 88 invalid probe temperatures starting at 46958, then 47045/stage 3 with E = −2.97e−7. **Both failures are in RKL.** These odd steps call LipSource then RKL before hydro. Nrkl = 39 and 52. RK2 has no third stage (Src/main.c:427–434, Time_Stepping/rk_step.c:272–284, `split_source.c:66–76`, `rkl.c:158–185,211–219,250–291`). Only F has a `probe_nonfinite_energy.log`. X has the [rank 2 tail](T109/nan_dryX_mC2/restart_pluto.2_tail80.log). The probe writes NaN on inversion failure (`D:\sim_tools\T109\nan_probe\build\t109_probe.c:59–69`). It does not establish a stored solver NaN for 88 steps. The first warning can also mean the EOS lower edge.
* **Definite PVTE defect.** Src/HD/mappers.c:121–127 initializes gmm1 only for IDEAL, then :162–169 divides by it on negative E for every energy EOS. The probe build retains this at :125–131,171. The NaN check follows at :231–235 in the original. This undefined read can explain the immediate NaN after negative E. It cannot explain the original drain. Separately, :238–251 overwrites failed-stage energy and sets a flag without setting ifail. A return-code check alone misses it.

## 2. F — mesh mechanism, wall-dependent trigger

The [valid mask](T109/nan_dryF_pc2/frame45_mask_11x11.npz) excludes three below-floor rows. All valid cells are open. The full snapshots have 27 solids extending only to r = 9.75, at least 21.5 from the centre. Files 0018–0020 duplicate [0067](T109/nan_dryF_pc2/restart_data.0067.npz)–[0069](T109/nan_dryF_pc2/restart_data.0069.npz) byte for byte. At 44.99939, 45.04898 and 45.09943 ns, ρ at 29.75 falls 0.003474 → 0.002435 → 0.001405. At step 15672 the [three radial centres](T109/nan_dryF_pc2/probe_cell_series.csv) (lines 1355–1357) have ρ = (0.00095133, 0.03037011, 0.18211261). The fine cell already has vr = −25.34 and T = 160081 K. [Both ranks](T109/nan_dryF_pc2/probe_nonfinite_energy.log) report exactly −1.7889588e−5 at RK stage 2. This is one shared reconstruction. Agreement argues against an MPI-only error.

**Reconstruction check.** The build uses primitive Van Leer, MULTID and RK2 (`definitions.h:5–11,61–65`). For the first coarse cell use xgc = r + Δr²/(12r), backward/forward scaled differences m,p and weights from Src/set_geometry.c:79, States/plm_coeffs.c:80–87, States/plm_coeffs.h:23–31,140–142. For mp > 0,

    slope = p m (cp m + cm p) / [p² + m² + (cp + cm − 2) p m]
    ρ_left = ρ_center − dm slope

Here dm = 0.506667, cm = 1.196816, cp = 2.026026. The formula can exceed cm m when cm < 2. Applying it at entry gives **3.9454e−6**, already below both adjacent means. Minmod gives **0.0057892**. Equal spacing with the same values gives **0.0057286**. Extrapolating the three means by the last entry increment times dt₁₅₆₇₂/dt₁₅₆₇₁ gives **−1.7133e−5** with the actual coefficients. That is a consistency check, not the missing stage-2 data. See `plm_states.c:164–170,177–195,251–258,276–278,305–329,379–380`. There is no Hancock predictor here. The logged p = NaN and T = 1 can be consequences of attempting PVTE conversion at negative ρ (Src/HD/mappers.c:57–70, `thermal_eos.c:15–20`, `lip_tables.c:104–115`).

**Why the wall matters.** Raw/dryF_pc2 and dryX_pc2 DBL 0012 agree in every field at 29.99893 ns. Frame 32 has different velocities at (4.75,0.875). By step 5354 at 31.50253 ns the cumulative work differs (−0.28312 vs −0.27970). At ~32.5 ns the outermost sample on the z = 0.625 row with |Δρ| > 1e−4 is radial index 13 (zero-based), by ~35 ns it is 63. At ~45 ns vr at (31.25,0.625) is −4.45 in F, +11.39 in X_pc and +14.18 in ctrlW800 (DBL 0018). The difference spreads out from the wall region. This supports an indirect wall contribution, with timing consistent with a propagating disturbance. Dry runs also change source admission and dt. M_src at ~45 ns is 7.6105e−14 vs 9.5144e−14 kg in F and ctrlW800. A particular reflected wave cannot be isolated from these snapshots. For attribution compare matched-clock pressure and radial velocity histories with identical replay forcing and a shifted rank cut.

## 3. Ranked amendment G recommendations

Freeze before implementation. Keep the same numerical rules in both arms. For every accepted step use raw conserved inventories and one owner per shared face. Record all external fluxes, physical sources, geometry, remaps, wall impulse and work separately. Use ½ weights for each RK2 stage, actual parabolic integration weights and consistent per-radian or full SI units. Discard all ledger changes on a rejected trial.

| Rank and rule | Ledger and effect on ctrlW | Acceptance |
|---|---|---|
| **1. Guard PVTE before any repair.** At every hydro and parabolic stage check finite U, positive ρ, internal energy after kinetic subtraction, EOS inversion status and raw 0 ≤ ρY ≤ ρ to roundoff. Reject invalid inputs before the IDEAL division or energy rewrite. Treat a valid exact table endpoint separately from a below-range value. Log operator, cell, stage, raw state and attempted correction. | No accepted Δmass, ΔCu, Δmomentum or ΔE from repairs. Report rejected trials separately. Diagnostic logging alone can leave ctrl unchanged. Enforcing this rule hits ctrl and requires a new control. | Negative-E PVTE test returns a deterministic rejection without undefined arithmetic. Test both table edges, nonfinite inputs and Cu bounds. Zero accepted invalid states or silent resets, including the late cold region below. |
| **2. G3 revised.** Estimate the explicit conduction rate for each gas cell as Σ A_f κ_f/(V ρ cv Δx_cc) over open faces, using the receiving cell capacity. Also bound Σ A_f ρ_f D_eff/(V ρ Δx_cc) for Cu. Test the full energy flux including dh FY at each stage. Use the global restrictive bound for stage selection. On an inadmissible trial restore the whole pre-RKL state on all ranks, bisect the parabolic interval, recompute coefficients and retry both halves. Keep geometry fixed and apply LipSource once. Fail closed on no representable progress or a preregistered retry limit. If the input already fails, reject upstream. | One matched flux of (ρY, E) including dh FY per internal face, opposite signs, zero wall flux. Total mass and momenta unchanged. No local freeze, clipping or energy credit. Count retries, extrema and accepted boundary integrals. **New ctrl and streams.** | Recheck 46957 and 47045, high-contrast insulated diffusion, cold expansion and 1/2/16-rank restart. Require Cu and energy closure, convergence under timestep halving and no accepted failures through 800 ns. If the true solution leaves the table, retries cannot fix it. |
| **3. G4 alternative on unchanged mesh.** After limiting and thin-wall handling, before final mirrors and PrimToCons, test both gas faces against their centre-to-neighbour intervals for ρ, p and Cu fraction and check PVTE admissibility. On violation replace both faces of that cell by the admissible centre for all primitives. Apply identically to reconstructed halo cells in either direction. Reject an invalid centre. | Change shared Riemann fluxes only. Mass, Cu, momentum and energy cancel pairwise internally. Book actual boundary flux, traction and work once. Count activations by direction and site. **New ctrl** unless full disabled-path identity is demonstrated. | Check the F triplet and extrapolated triplet, both radial and axial jumps, both signs of slope, rank cut moved off the jump, 45.13 ns replay and full dry runs. Require finite bounded faces, matching shared fluxes, no negative reconstruction and registered convergence checks. |

**Thermodynamic coverage is a prerequisite.** Count out-of-range states separately from inversion failures. If the resolved flow still needs ρ < 1e−5 or T below 200 K, validate and preregister a wider EOS and consistent transport range, check overlap and derivatives, and regenerate the control. Do not disguise table clamping as a physical solution. A lower-edge warning alone does not quantify energy injected.

**Defer G2.** The roof already flattens the axial reconstruction. Radial first order cannot restore the missing upper flux. If a sensitivity is needed, use table-on gas cells with at least two solid face neighbours, both sweeps, with the same flux ledger as rank 3. This leaves legacy ctrl unchanged in isolation. Require corner refinement, no loss of stationary regression and report activation volume and effect on impulse. **Reject G1** for scoring. Injecting even logged ambient material violates B. **Defer mesh smoothing** until a bounded reconstruction fails refinement. Regridding changes source rings, table mapping and control streams.

## 4. Why ctrlW800 cannot currently qualify

1. **A production failure already exists away from the wall.** I counted literal `! ConsToPrim: rhoe < 0 or T < T_CUT_RHOE` in Raw/{ctrlW800,dryX_pc2}/pluto.*.log during review. ctrlW800 was still advancing past 660 ns. Each message records a cell and stage. Each cell can recur many times.

   | Run | Ranks 0 through 5, respectively | Total observed | DBL 0080, cells with T < 200.1 K |
   |---|---|---:|---:|
   | ctrlW800 | 29,655,503 / 25,140,446 / 19,071,894 / 12,956,328 / 7,846,122 / 1,873,785 | 96,544,078 | 2,179 at 199.9813 ns |
   | dryX_pc2 | 15,813,767 / 4,534,703 / 1,488,776 / 700,390 / 553,766 / 25,377 | 23,116,779 | 223 at 199.9951 ns |

   Control rank 1 includes step 3649/stage 3. Rank 0 alone spans 57934–66688, including 60982/stage 6 at (4.25,119.317098). The cold control cells at DBL 0080 have minimum ρ = 0.0723. A low-density-only switch misses them. A common G3 fallback must distinguish a trial overshoot from an incoming cold state at the EOS boundary. The conversion rewrites energy, and the wall transaction C2P counter sees none of these stages. The available logs cannot recover the signed, integration-weighted repair energy. Require a complete step ledger and separate hydro, source, RKL and EOS-edge diagnostics before claiming B. Do not infer a numerical residual from message counts.
2. **Replay eligibility remains open.** [rplR3 comparison](T109/rplR3_comparison.csv) is a 40 ns engineering check against T108. Four redirects total ≈5.43e−23 kg and max normalized field difference is 1.5573e−4. PREREG_v0.md:1158–1163,1357–1365 requires original sites and zero covered active sources. DECISIONS.md:1973–1974,1995–1996 accepts an engineering rule allowing up to four consecutive redirects. I found A–E, no matching F exception in PREREG. A short genuine cover can pass that heuristic (`lip_glue.c:528–538,592–605`). Before scoring, resolve the exception explicitly, verify each event against control open intervals and both masks, invalidate genuine conflicts, and audit per-ring/time mass, energy and axial impulse. Check all 16 streams for complete contiguous coverage and identical grid, decomposition and input hashes. The reader can treat a partial record header as EOF (:83–104). Dry-run budgets and a 40 ns replay do not certify an 800 ns pair.
3. **Requalify the common build.** Preserve the archived reference. A shared change requires fresh write-mode control and matched read-mode comparisons. Register how the changed common baseline is tested against B's disabled-path requirement. Keep a same-build, wall-disabled bitwise check and report any difference from the original. Also quantify legacy ring vs table-union remap and clock differences with a ring-only comparison. A control sharing the grid alone does not isolate VOF geometry.

Apply [PREREG B–E](../../docs/PREREG_v0.md) lines 1345–1459 and the original sensitivity requirements at 1155–1163. Require ≤1e−12 remap, ≤1e−10 per step, ≤1e−9 ideal and ≤1e−6 PVTE cumulative residual, zero missing transfers, creations, invalid states or genuine source conflicts. Repeat static, thin-wall MPI, piston and restart gates, fallback-volume accounting, 2 ns cadence, G0wrr and half-step checks before interpreting G. A successful exit alone cannot clear these gates.
