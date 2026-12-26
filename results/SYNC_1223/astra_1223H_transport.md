**Verdict — GO for C1 as a fixed-drive diagnostic. HOLD quantitative validation of gas heat transport and image decay.** Keep the prototype fix. The Fourier flux has the right sign, units and geometry. The largest published discrepancy is too little heat transport in dissociating air. The largest late external loss is heat going into the cold floor, overwhelmingly outside the target rings in a snapshot reconstruction. The early saturation change has a substantial camera-gain contribution. No physical basis emerged for a fitted multiplier, switching conduction off, or selecting a closure by the images.

# 1223-H | C1 transport and image audit, 23 December 2026

I read the archived fields, gates, budgets and binaries. No solver run. Below, times are solver ns except for camera labels. Code lines refer to frozen `91561f30` plus the C1 include. The archives are `D:/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15` and `D:/sim_runs/SYNC_1223/C1/run_16x1`. See also `results/SYNC_1223/C1_launch.md`, `C1/{scorecard.md,core_budget_comparison.csv,A7_return_comparison.md}` and the late 23 December entries in `docs/DECISIONS.md`.

## 1. What the tables establish

I solved the archived log-interpolated PVTE pressure for density at each (T,p,Y), then interpolated `lip_tables/opt.bin:kappa` on the same grid. Its SHA-256 starts `b132526adad5cbe9` in both archives and v1d_kz. Each entry below gives **published total → archive (archive/published)** in W m⁻¹ K⁻¹. These are comparisons to independent LTE calculations with their own chemistry and collision integrals. They are not measurements.

Sakuta, Kito & Miyachi, Trans. IEE Japan A **101**, 241–248 (1981), DOI 10.1541/ieejfms1972.101.241, Eqs. 1, 3 and Table 4 p.244. Multiply mW/(cm K) by 0.1. I matched 50% Cu **by heavy-particle number**, excluding electrons, by solving the local equilibrium composition with nine Cu ionisation stages. The corresponding mass fractions at 1 atm and 5, 7, 10 kK are 0.729, 0.790, 0.814. Their species set stops at doubly charged ions.

| atm | kK | Air | Half Cu by number | Cu |
|---:|---:|---:|---:|---:|
|1|5|.791 → .115 (.15)|.427 → .166 (.39)|.0913 → .172 (1.88)|
|1|7|3.35 → .207 (.062)|1.30 → .383 (.29)|.210 → .371 (1.77)|
|1|10|1.13 → .628 (.56)|.704 → .814 (1.16)|.529 → .816 (1.54)|
|1|16|2.15 → 1.94 (.90)|1.66 → 1.81 (1.09)|1.29 → 1.73 (1.34)|
|1|20|2.32 → 2.94 (1.27)|2.06 → 2.14 (1.04)|1.86 → 1.82 (.98)|
|1|30|4.74 → 4.14 (.87)|4.27 → 3.40 (.80)|4.04 → 3.01 (.75)|
|10|7|2.23 → .163 (.073)|1.15 → .384 (.33)|.158 → .402 (2.54)|
|10|10|1.46 → .564 (.39)|.779 → 1.02 (1.31)|.517 → 1.04 (2.01)|
|10|16|2.76 → 2.39 (.87)|1.98 → 2.54 (1.28)|1.60 → 2.64 (1.65)|
|10|30|6.21 → 7.08 (1.14)|5.38 → 5.12 (.95)|5.01 → 4.42 (.88)|
|30|7|1.70 → .150 (.088)|.901 → .370 (.41)|.141 → .402 (2.85)|
|30|10|2.01 → .495 (.25)|.875 → 1.03 (1.18)|.466 → 1.02 (2.19)|
|30|16|2.83 → 2.60 (.92)|2.08 → 3.07 (1.48)|1.75 → 3.10 (1.77)|
|30|30|7.01 → 8.98 (1.28)|6.11 → 6.36 (1.04)|5.69 → 5.49 (.96)|

Independent air cross-check from D’Angola et al., EPJ D **46**, 129–150 (2008), DOI 10.1140/epjd/e2007-00305-4, thermal conductivity fit (constant −12.83401, first amplitude 19.91839). I evaluated six sigmoids and four Gaussians in ln T, coefficients polynomial in ln(p/atm) with logs exponentiated as marked. Application ends at 100 atm and 60 kK.

| kK | 1 atm | 100 atm |
|---:|---:|---:|
|5|.756 → .115 (.15)|.615 → .0996 (.16)|
|7|4.33 → .207 (.048)|1.28 → .141 (.11)|
|10|1.36 → .628 (.46)|3.59 → .401 (.11)|
|16|3.26 → 1.94 (.59)|4.06 → 2.79 (.69)|
|20|2.91 → 2.94 (1.01)|6.58 → 5.20 (.79)|
|30|5.52 → 4.14 (.75)|12.2 → 11.4 (.94)|
|40|8.56 → 5.89 (.69)|18.6 → 13.8 (.74)|
|60|16.6 → 9.45 (.57)|33.2 → 19.8 (.60)|

Huo et al., AIP Advances **10**, 085324 (2020), DOI 10.1063/5.0012159, Fig. 2b, graphical readings at 1 atm, 7/10/30 kK give air ≈3.3/1.25/6.3 (ratios .063/.50/.66) and Cu ≈.28/.95/5.5 (1.3/.86/.55). The air dissociation deficit is robust. Even the sign of the Cu error at 10 kK depends on the reference. I found no verified equivalent Cu or mixture values above 30 atm or 30 kK, nor a matched, separately tabulated electron/heavy/reactive split across this range. At 100 atm, pure Cu archive values at 10/30/60 kK are .991/7.52/14.4, **unvalidated**. At 50 ns the saved C1 Y≥.9 maximum is 111 kK, beyond either reference. An independent split cannot be obtained by subtracting unlike totals.

### Components, units and double counting

- `src/lipsim/transport/kappa.py:1–57`, `tables/build.py` under the same package and `data/params/registry.yaml` (kappa_e_model, kappa_h_model, hs_diameter, sigma_en_Cu/air). Only the sum goes to RKL. Direct model electron + heavy values at 1 atm and 7 kK are .0275 + .180 in air, .224 + .159 in the half mixture, .242 + .129 in Cu. At 10 kK they are .382 + .246, .614 + .200, .662 + .154. Off-node totals differ slightly from the interpolated sum. **Reactive and molecular internal transport are zero**. The 7 kK air deficit is 3.1–4.1 W/(m K). It contains collision-model differences as well as missing channels. Sakuta Eq. 3 includes translation, internal and reaction terms.
- κe = 3.16 ne kB²T/[me(νei+νen)]. The NRL rate 2.91×10⁻⁶ uses ΣZ²nᵢ in cm⁻³ and T in eV, with SI in the outer expression. νen = √(8kBT/πme) Σn₀σ uses SI. Conversions check. Braginskii (1965), *Transport Processes in a Plasma*, gives the fully ionised Z=1 coefficient. Applying it to arbitrary mixtures by adding rates is approximate. The NRL Plasma Formulary electron-ion low-T expression here uses 23−ln(√ne,cm T_eV⁻³ᐟ²), omits Z inside the log and clamps at 2. At 100 atm in Cu the raw log is 1.15 at 10 kK and 1.33 at 16 kK. The floor **reduces** κe relative to literal extrapolation (about 39% at 10 kK including neutrals). Neither extrapolation has weak-coupling accuracy there. The code lacks the high-T branch above 10 Z² eV, relevant to hotter cells outside this comparison.
- Both neutral cross sections are 10⁻¹⁹ m², flagged unverified. Sakuta pp.242–243 used e–Cu and e–N collision integrals of 3×10⁻¹⁸ and 5×10⁻²⁰ m², respectively, over a limited energy range. These are 30 and 0.5 times the code area, with different averaging. Itikawa, JPCRD **35**, 31 (2006), treats energy-dependent N₂ scattering. D’Angola uses separate collision data for molecules and atoms. No single rescaling follows. Neutral collisions account for 80% of ν in 1 atm air at 7 kK, 4.4% in Cu, 71.5% and 8.0% at 100 atm, 10 kK. The heavy model mole-averages (75/64)kB√(kBT/πm)/d², using neutral diameters also for ions. Cu πd² ≈21.2×10⁻²⁰ m² versus Sakuta Table 1 viscosity integrals 27.6 and 24.1×10⁻²⁰ at 5 and 10 kK. This is an order check only.
- `transport/diffusion.py` supplies (∂h/∂Y) at fixed T,p. Its mass-flux term carries elemental exchange enthalpy. It vanishes for uniform Y even when a temperature gradient drives dissociation, ionisation and counterdiffusion of species. EOS cv stores reaction energy locally. I find no duplicate reactive flux, and no separate ambipolar closure. Require a consistent mixture calculation at common mass-average velocity and zero current, specifying which elemental fluxes are held zero in κ. Replace overlapping terms together. Adding an arbitrary ambipolar or total LTE κ on top of the present κ and dh flux can count transport twice.

## 2. Fixed operator and conservation

- In `D:/sim_tools/sync_v1x9/build_sync/fix_mpi`, executable SHA-256 starts `60969d99d1e7a25a`. `pluto/lip/parabolic_update.c:320` now receives the double in xmm0. it15 used an integer return from eax, effectively erasing gas temperature gradients. The table already affected the RKL stability estimate, the separate floor flux and parcel heat transfer. Cu diffusion also operated. C1 uses GCC 16.2/UCRT and it15 GCC 5.1/msvcrt. Identical input hashes isolate the drive, while a rebuilt OLD/FIX pair would isolate the include.
- `tc_kappa.c:6–14`, `lip_glue.c:98–134`. Code units are µm, ns, kg/m³, MPa, kelvin. κ_code = κ/(10⁻⁶ × 10⁶ × 10³) = κ/1000, cv_code = cv/10⁶, D_code = D/10⁻³, dh_code = dh/10⁶. The face stores +κ grad T + dh F_Y with RHS **plus** divergence. The physical heat flux has the opposite sign. `tc_flux.c:126–188,227–234` evaluates κ at the arithmetic mean **primitive state** (ρ,p,Y), inverting the EOS there. This is neither arithmetic nor harmonic averaging of κ. The normal gradient uses centre distance (upstream `Thermal_Conduction/tc_functions.c`). Only F_Y = ρD grad Y is kinetically limited with donor Jmax = ρY v̄Cu/4 and divisor 1+|F_Y|/Jmax. dh multiplies that same limited flux. The stage estimate uses max[κ/(ρcv), D_eff]. Fourier saturation is disabled.
- `tc_rhs.c:41–104`, `rkl.c:143–288`. Shared face flux differences with cylindrical areas over volumes telescope, including zero axis area. The common 2π cancels. Each RKL2 stage is an affine combination of conservative states (weights sum to one) and divergences including the initial RHS. Thus **the operator conserves integrated total energy** for equal MPI shared fluxes and closed boundaries. Stage monotonicity, post-conversion resets, mask changes and equality of MPI copies require separate checks. Combined rhoe/T-cut warnings in the archived rank logs number 73,187,502 for it15 and 14,985,835 for C1. These are repeated cell/stage messages, not counts of negative energy. C1 spans steps 50031–56236 (about 166–293 ns). See `results/T123/A1_vs_it15.md` for the ambiguity. Book signed and absolute ΔE of conversions per stage before claiming clean conservation.
- The staircase is adiabatic and Cu-tight by `init.c` and the final wall override. The reflected bottom has zero RKL normal flux. Separately `lip_glue.c:540–570` solves ρ[e(Tn)−e(T)] = κ(T) Δt (Ts−Tn)/(Δz²/2) at the open floor, clipping cooling to energy available after laser and radiation. B[8] positive means gas loss. `lip_physics.c:125–135` returns zero outside 27.5 µm, hence Ts = 293.15 K there. A gas-side energy sink is present in both archives. The frozen target receives no corresponding heat.

## 3. Where energy goes

Differences of nearest `budget.csv` rows in µJ. Source is the signed native E_src, radiation and wall are positive losses. U and K are gas internal and kinetic energies.

| Solver ns | Run | Laser | Source | Radiation | Wall | ΔU | ΔK |
|---|---|---:|---:|---:|---:|---:|---:|
|0–100|it15|168.013|−.447|15.555|31.533|99.227|21.254|
| |C1|173.456|−.967|19.313|40.012|93.602|19.563|
|100–200|it15|8.651|3.155|20.020|2.134|−7.625|−2.722|
| |C1|8.636|3.111|13.176|3.562|−2.572|−2.418|
|200–400|it15|0|.174|7.879|2.485|−5.849|−4.341|
| |C1|0|.158|2.502|6.488|−5.320|−3.512|
|400–800|it15|0|−.029|2.145|4.423|−2.489|−4.107|
| |C1|0|−.061|.690|12.320|−9.219|−3.852|
|0–800|it15|176.664|2.853|45.599|40.574|83.265|10.084|
| |C1|182.092|2.242|35.679|62.383|76.492|9.782|

Including refill/unplaced, input minus losses and inventory change is about −3.7/−2.7 nJ. This is a gas ledger check. It cannot establish target closure or bound cancelling errors. C1 loses **7.90 µJ more at the wall and 1.46 µJ less to radiation** after 400 ns. Its extra internal energy decline is 6.73 µJ. Net K falls in both. Local expansion cools parts of the plume, while compression elsewhere recovers energy. Gas-gas conduction redistributes energy internally.

**Independent interior estimate.** I integrated every ≈2.5 ns dump by trapezoids, excluding the ring, reconstructing T from ρ,p,Y, normal flux at crossing faces, full 2π annular area and midpoint velocity divergence. Positive entries mean outward transport or expansion cooling inside Y≥cut. Radiation uses saved q_rad. These moving composition regions have advective and membership changes, so the rows are contributions, not closed subvolume budgets. Do not add them to external losses.

| C1 ns | cut | Fourier out | dh J out | ∫p div u | Radiation | Fourier with series resistance / arithmetic κ |
|---|---:|---:|---:|---:|---:|---:|
|80–150|.5|33.53|−4.77|15.35|15.63|33.06 / 33.67|
|150–200|.5|5.13|−2.91|.72|2.56| — |
|400–800|.5|2.44|−2.42|.56|.38|2.44 / 2.50|
|400–800|.01|4.21|−.05|2.09|.69| — |

Late it15 expansion terms are .62 and 1.90 µJ at the two cuts. In C1 the Y≥.5 internal inventory goes from 14.33 to .84 µJ. Most of its change cannot be assigned to Fourier export alone. At the dilute edge, transfer to air is material. At .5, enthalpy countertransport largely offsets the late Fourier term. Series resistance used the two half widths divided by their respective κ. These frozen-field changes are small relative to the observed differences, even though individual discontinuous faces can be wrong. A layered steady conduction test on the actual stretched mesh is the appropriate check.

**Most important physical caveat.** Reconstructing κ(T₁)(T₁−Ts)/(0.125 µm) at the floor with annular areas gives 13.08 µJ net at 400–800 ns versus the actually booked 12.32. The snapshot estimate precedes backward Euler and clipping. Of 13.085 µJ gross cooling, **13.052 lies beyond 27.5 µm and 11.37 beyond 100 µm**. Almost all is below 2000 K, carried by heavy particles. Even at 700 K, 1 atm, air gives .0307 versus D’Angola .0532 W/(m K). The pressure and temperature directly above the floor vary, so a larger continuum κ alone could increase loss.

The wall spacing is comparable to a mean free path. Using λh ≈ 1/(√2 πd²nh), d = 3 Å for screening, 12.74 µJ of that gross estimate has λh |∇T|/T > .1. A second scale from a zero-drift Maxwellian is q₀ = (n v̄/4) 2kBT, v̄ = √(8p/πρ), n ≈ p/(kBT). About 10.62 µJ arises where the continuum demand exceeds even 2q₀. Integrating min(q⁺, 2q₀) gives 9.42 µJ. This is an order-of-magnitude **diagnostic**, allowing extra internal energy, with no accommodation data, species resolution or outgoing contribution. It is not a prescribed limiter or a prediction of energy saved. Test gas-surface temperature jump and accommodation or a kinetic boundary, with a free-molecular limit and grid study (Kennard, *Kinetic Theory of Gases*, 1938, heat transfer at low pressure). The strong near-wall gradient and the exterior reservoir deserve priority over changing hot-core κ.

For **interior** faces I estimated λe = v̄e/(νei+νen) from the saved population tables at the mean state, L = T/|∇ₙT|. With hotter side >3500 K and |ΔT|>.01 K, weighting by |κe ∇ₙT| A Δx, the fractions with λe/L>.1 at 100, 182.5, 432.5, 612.5 ns are .086%, .76%, 7.95%, 8.68%. Fractions above ne kBT v̄e are .0095%, .0087%, .46%, .091%. These are spatial diagnostics with approximate interpolated species, not fractions of energy lost. Classical local Fourier theory fails in parts of the plume. Use a kinetic/nonlocal reference or a physically derived saturation bound there (Luciani, Mora & Virmont, PRL **51**, 1664, DOI 10.1103/PhysRevLett.51.1664). No universal flux fraction follows. An electron-only cap misses the late heavy-particle wall problem. Leave dh J tied to mass.

## 4. Why the camera changes

I compared `image_C0_t28/frames_b_sa.npz` with `C1/C0_full/frame_b_sa_*.npz`, using `image/camera.py` and `pipeline/metrics.py`. The S4 plume comparison uses band b (510 ±12 nm), self-absorption, 500 µm defocus, 10.72 µm pixels, nominal solver gates [label+28,label+38] ns. The S14 montage is a separate observable. Each S4 run normalises at 300 ns, where C1 is already dimmer. Gains are .00363797 and .00532798, a **1.465×** difference.

| Label ns | Raw summed radiance C1/it15 | ≥250 pixels it15 | C1 at it15 gain | C1 at own gain |
|---:|---:|---:|---:|---:|
|80|1.052|756|896|1154|
|150|1.019|474|572|992|
|160|1.118|282|542|990|
|180|1.133|88|372|946|
|200|1.090|0|102|800|
|250|.833|0|0|0|
|300|.679|0|0|0|
|400|.460|0|0|0|
|500|.312|0|0|0|
|580|.222|0|0|0|
|630|.183|0|0|0|
|730|.140|0|0|0|

At 200 ns the higher gain accounts for 698 of 800 saturated pixels relative to the common-gain comparison. The underlying excess persists. At 80 ns the displayed σz is 93.3 → 101.4 µm, at 200 ns 111.5 → 111.6 µm, with the same 439.5 µm top above 27. The bright patch grows much more than the apparent plume height. At 580 and 730 ns C1 peaks are only 14 and 6. The >5 seed, opening, largest component and dilation leave only 172 pixels at 730. Raw radiance persists. Masked L730/L300 = .005 versus .204 and fitted decay time 111 versus 257 ns are instrument-dependent.

For a separate diagnostic I used saved T and C0 trace-linear level populations, dissolved levels excluded, all 498–522 nm lines plus band-centre continuum in active cells above 2000 K. Weight each cell by thin band emissivity × volume. τ is the 521.8202 nm Cu I Voigt line-centre optical depth through a diameter at each height, averaged by thin row power. This ignores velocity shifts and is a proxy for opacity, separate from the actual gated rays. Entries are it15 → C1.

| Solver ns | T (K) | ρ (kg/m³) | ne (10²³ m⁻³) | Cu I band share | τ |
|---:|---:|---:|---:|---:|---:|
|112.5|24400 → 21620|12.50 → 11.36|221 → 202|.322 → .343|1.28 → .84|
|182.5|17220 → 11700|.107 → .170|6.19 → 5.97|.481 → .945|1.55 → 1.37|
|232.5|12360 → 9813|.131 → .125|4.27 → 3.31|.808 → .986|2.36 → 2.48|
|432.5|9331 → 7124|.0414 → .0670|.985 → .407|.977 → .998|2.02 → 4.32|
|612.5|8583 → 6303|.0338 → .0535|.590 → .138|.990 → .999|2.00 → 3.74|
|762.5|8137 → 5875|.0315 → .0508|.414 → .073|.993 → .999|1.91 → 3.56|

Early redistribution cools the hottest Cu and heats a larger intermediate-temperature volume. For Y>.01 and 6–18 kK at 182.5 ns that volume grows from 12.49 to 22.62 million µm³. The neutral lines strengthen while ion emission falls. At 232.5 ns thin band power rises 23% with similar line opacity. Late C1 is denser in the emitting regions but much cooler, with fewer electrons and less excitation. At 612.5 ns thin power is .368 of it15, continuum τ <4×10⁻⁵, line opacity larger and the corresponding self-absorbed raw gate ratio .222. This supports line trapping and cooling together. These single dumps cannot partition the gated difference exactly. The cold Y≥.9 arithmetic core mean in the scorecard can even move oppositely, since emission has shifted to mixed gas.

## 5. Independent priorities and limits on inference

1. **Floor and transport.** Test the gas-surface jump, exterior heat collector and coupled heat return separately, then a consistent reaction/mixture transport model. The late floor discrepancy has a several-µJ kinetic scale. Reduced wall transfer tends to retain heat, while restoring missing air channels can spread it faster. The 33.5 µJ early redistribution and 4.2 µJ late transfer to dilute gas set scales, not correction factors. A brighter neutral band can accompany a cooler gas.
2. **Thin radiative cooling.** The gas removes optically thin emission even though the camera absorbs lines. Cressault et al., *Plasma Sources Sci. Technol.* **17**, 035016 (2008), treats finite-radius NEC in air–metal mixtures. In `results/T076/radius_selection.md` prior frozen-field static core escape fractions at 150/200/327/500 ns are .411/.398/.186/.212. Those fields differ from C1. Absorption can reduce net loss and heat cooler gas. Even suppressing all C1 radiation on the frozen 400–800 ns history could retain only .69 µJ, versus 35.68 µJ available over the whole run. Earlier history can matter much more. Neither the camera τ nor the T076 factors prescribe a bolometric multiplier.
3. **Interfacial first law.** `astra_1223F_review.md` and `astra_1223G_energy_spec.md` derive the common-reference it15 PE excess of 8.708 µJ (4.529 retained liquid enthalpy plus 4.180 mismatch). This is a first-law defect identified from the source ledger, independent of image data. E1 removes that free supply, tending to reduce available ejection energy. It also returns heat on supported rings, potentially increasing vapour. The 62.38 µJ total C1 wall loss includes the external bath. Do not deposit it all in the illuminated target or subtract 8.708 µJ directly from the C1 gas. No signed camera correction follows.
4. **Remaining controls.** Require a matched-toolchain comparison, conversion ledger, and floor/mesh/time refinement before assigning the entire difference to κ. The cold table, non-LTE populations, recombination kinetics, surface accommodation and actual filter response have no independently established signed image correction here. After 30 ns relative return differences are .00437 in transmission and .02996 in pressure, yet the C1 pressure residual against drive is 17.02 MPa. A feedback gain is undefined at zero drive perturbation. Neither the 0.099 shock score nor apparent image agreement selects transport physics.
