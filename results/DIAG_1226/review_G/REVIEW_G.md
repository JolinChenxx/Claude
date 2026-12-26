# Review 1226-G | Independent second referee report

**Recommendation — major revision of methods and reporting.** The distinction between relatively insensitive late shock radii and more discriminating image measurements is supportable within the reported comparisons. The reader would implement different transport, evaporation, diffusion and camera operators from the current supplement. The run history also requires two disclosures. These are documentary revisions that can be made from existing records. No additional simulation, fitted offset or adjustment to the measurements is a condition.

I reviewed branch `ws` at `57ba164c6240c92d81590160d04d72aae85da6fd`. Line numbers refer to that revision unless a historical commit precedes the path. The manuscript and supplement PDFs are the 17- and 25-page versions dated 26 December 2026. Below, M means `docs/MANUSCRIPT_DRAFT.md`, C means `docs/PAPER_FIGURE_CAPTIONS.md`, SI means `docs/SI_METHODS.md`, SC means `docs/SI_COMPARISONS.md`, Cu means `docs/SI_COPPER_DATA.md`, P means `docs/SI_PARAMETERS.md` and SW means `docs/SI_SOFTWARE.md`. Run paths starting with S or C and followed by a run file are under `results/SYNC_1223/`. Alternative copper cases are under `results/PARAM2_1225/`.

## 1. Disposition of the previous referee's major points

I used the numbered requests in `results/DIAG_1226/referee/Part-1-referee.md` and checked the response at `docs/MANUSCRIPT_NOTES.md` lines 73–92 against the revised text. “Resolved” concerns the referee's requested interpretation within the available data. It implies no new independent validation.

| Prior request | Disposition | Revised location and remaining issue |
|---|---|---|
| B1. Resolving power of the shock | **Resolved** | M II C and IV A, lines 60 and 82–94, SI §3.3, SC S5a and S6–S8. The shared calibration, duplicate markers, split, missing outer front, spatial rule and grid-scale comparison delimit the claim. |
| B2. Relative fading and early radiance | **Resolved** | M IV B, 98–110, SI §§1.5 and 3.3, SC S5b, Fig. 2. Processing and the two decay windows separate the relative result from absolute radiometry. Narrow the generalization across all delays as in R5. |
| B3. Surface prescription and energy | **Partly resolved** | M II B and III, SI §§1.2, 1.4 and 3.2, S4. The excess-energy calculation and limits of the short trial are given. The gas-side ordinary flux remains missing and the offset needs a case qualifier. See M2 and R3. |
| B4. Refinement and fixed inputs | **Partly resolved** | M Table I, III and VI, SI §3.1, S3. The two series and pressure failures are visible. The 0.05 ns input failure, separate rebuild, other failed checks and score definitions still matter. See M5–M6 and R1. |
| B5. Interpretation of the conduction comparison | **Resolved** | M V and VIII, SI §§1.3 and 1.6, S9 and SW S20. The prose acknowledges confounded builds and the limits of a temperature decomposition. The artwork still needs R6. The transport omission in M1 emerged in this review. |
| B6. Measured edge and sample times | **Resolved** | M VII, 142–148, SI §2, SC S10–S11 and Fig. 6. The revised comparisons distinguish geometric, connected and projected heights and the sampling dependence. R7 specifies the projection and denominators. |
| B7. Reproducible methods and provenance | **Partly resolved** | SI §§1–2, S1–S2 and S13–S20, M data availability. Important implementation choices and the actual camera version cannot be recovered from this description alone. See M1–M4, R2, R4 and R8. |

**Four resolved, three partly resolved, none wholly open.** The placement of the liquid sections and composite is outside this decision.

## 2. How I checked the supplement and manuscript

**Scripted audit.** `audit.py` writes `audit.csv` next to this report. There are **3,719 assertions, 3,699 passed and 20 failed**. A row may be a value, unit, label, threshold, decision, match between documents or disclosure test. The failures comprise four NO string-key lookups across two historical registries, nine missing text calls to tables including Table I, three run-check disclosures, two 0.05 ns droplet disclosures and two publication placeholders. The last seven tests use text or status predicates that I adjudicated by reading. They are flags, not 20 independent scientific mistakes. No matched numerical table entry failed at the reported precision. The number of manual findings is separate. There are six must-fix, eight should-fix and two optional items.

| Material | Scripted checks and evidence | Reading and limits |
|---|---|---|
| I, S1–S2, S20 | Grouped `results/PAPER_1228/tables/cases.csv`, checked grid edges from saved arrays, examined 11 temperature diagnostics, checked the archived liquid source digest and the recorded executable prefix. | Compared solver settings, boundaries, source switches and units with historical source, configurations, run metadata and build records. S1, S2 and S20 contain descriptive settings without a corresponding scalar CSV for every entry. The external Basilisk revision and its effective default CFL could not be audited independently. |
| S3–S4 | Checked eight pair JSON files, five measures, limits and printed flags. For seven cases recomputed both surpluses and percentages from `score.json` and wall losses from `budget.csv`. | S4 condensation is an indirect consistency check. The archived main native removal of 3.31302 µJ in `results/DIAG_1226/interface/interface.md` line 73 anchors a common specific droplet energy in the source balance. The inferred column in row order is 5.432, 5.079, 5.196, 4.691, 4.491, 5.443 and 4.479 µJ. The anchor is not an independent recovery of that main value. |
| S5–S12 | Checked printed rows against all seven comparison CSVs, rescored 15 archived tracks and budgets, image metrics, 41 offsets, 210 front positions grouped by ratio and rule, temperature-bin powers, four liquid logs and projected medians. S12 uses histories and budgets for both property repeats and both reference cases. | Traced front extraction and fitting code. The 321 original full fields were unavailable in the comparison archive. Recalculation starts with saved front positions. No extrapolation from these checks to raw pressure fields. |
| S13–S19 | Compared constants, units, status codes, property nodes and blanks, species and molecule entries, widths and uncertainties with `data/params/registry.yaml`, `results/PAPER_1228/param_publication.csv` and `scripts/paper_param_table.py`. Parsed both historical registries separately. | Compared use in the historical loaders and physics routines. V/P/U flags were checked against project records, without independently certifying the underlying publications. |
| PDFs, captions and figures | Checked PDF table rows or their numerical and unit fields, captions and calls in both directions, the 13 figure files against Word media and Fig. 4 and Fig. 6 summaries against underlying tables. Reprocessed 87 linear frames from S4r, S5r and C1 through disk blur, gain, rounding, clipping, the mask, high-level counts and both widths. | Read extracted text from all 42 pages, inspected displayed equations and all 13 figures against the captions, including supplementary sheet order and the differently rendered main PDF artwork. Checked ranges and grouped references by hand. The artifact check does not recreate any simulation or independently synthesize spectra. |

**Formula audit by reading.** I traced the laser normalization and time origin, target enthalpy update, Drude and saturation laws, Knight branches, rapid-release cubic, pressure stop, remapping, feedback and final correction in `83b49f23:src/lipsim/target/{model,sync_server}.py` and `pluto/lip/`. I compared the equation of state, continuum, transport and trace tables with `e7f9db81:src/lipsim/`, and the series and parallel wall conductances, temperature evaluation and energy limits with the `4b847d22` and `f7a530dd` records. For the camera I compared the formal solution, source functions, widths, grid, quadrature, gate and image statistics in both available trees, then checked the power and liquid reductions, geometry, volume mapping and fits. I also inspected `2126881a:scripts/score_sync.py`. Source and archived metadata establish different levels of evidence from the actual loaded binaries. The distinction matters in M1 and M4. The next sections list discrepancies only.

## 3. Must fix

### M1. Specify which transport sums actually contain nitric oxide

**Location.** SI §1.3, lines 65–94, especially 67, 74, 76 and 83. P S17, lines 79–89. M Table I.

**Problem and evidence.** The stated molecular conductivity and the normalization of the heavy-particle sums include an extra species. The bare NO keys in `e7f9db81:data/params/registry.yaml` lines 104 and 112 and `4b847d22` lines 110 and 118 become Boolean false under the loader in `src/lipsim/params.py` lines 19–22. All four string lookups fail. The publication generator explicitly repairs this key for display at `scripts/paper_param_table.py` lines 103–108. The historical builders skip species missing from the diameter dictionary in `transport/kappa.py` lines 38–58 and `transport/diffusion.py` lines 113–132, including them in neither the sum nor its denominator. The separate molecular accommodation calculation retains all three number densities in `wall_air.py` and `lip_wall.c`. The wall reconstruction record in `results/SYNC_1223/astra_1223M_wall_jump.md` line 7 reports agreement at 181,440 nodes. This is a source-based inference about the archived build. I could not inspect the loaded binary table or quantify an observable bias.

**Replacement**

> The equilibrium calculation, electron–neutral collision rate and molecular accommodation sum include NO. The archived table builder read the unquoted NO keys as Boolean false. The heavy-particle conductivity and Cu–air diffusion sums and their normalizations therefore omit NO. The molecular conductivity κₘ contains N₂ and O₂. Table S17 gives nominal NO collision parameters. The effect of this omission on the observables is unknown.

### M2. Separate the two receiving rules for copper vapor

**Location.** M II B, lines 39–45. SI §§1.2 and 1.4, lines 32, 41 and 100–106, especially step 2.

**Problem and evidence.** Applying the overlap rule to both sources would suppress the live Knight calculation. See `83b49f23:src/lipsim/target/model.py` lines 300–313 and 353–382, `target/sync_server.py` lines 121–155 and `pluto/lip/lip_glue.c` lines 223–298 and 581–640. The main ledger in `results/DIAG_1226/interface/interface.md` line 69 distinguishes 0.376187 ng predicted and +0.013498 ng reconciled, totaling 0.389685 ng. Capacity and exposed area enter rapid release. Instantaneous pressure exceedance for this source is diagnostic.

**Replacement**

> The target predicts ordinary evaporation using the returned mean pressure and exports a sonic reference state. At the start of each gas step the receiving cell reconstructs the saturation state from the interpolated sonic state and solves the Knight relation at its local pre-source pressure. Its received flux is ρᵥ M√(5RTᵥ/3), with exit density ρᵥ, Mach number M and exit temperature Tᵥ. The target later reconciles the latent heat. For rapid release we integrate mass and energy over overlapping times and annuli, redistribute over exposed area and apply the receiving capacity. Local pressure exceedances are recorded without vetoing that transfer.

### M3. Replace the vector diffusion limiter with the face rule

**Location.** SI §1.3, lines 65 and 90–94.

**Problem and evidence.** A single vector magnitude and one unspecified state give a different multidimensional operator and leave the zero-copper branch undefined. See `83b49f23:pluto/lip/tc_flux.c` lines 126, 159–188 and 227–230, `lip_glue.c` lines 131–136 and `e7f9db81:src/lipsim/tables/build.py` lines 42–66. The sign below denotes the physical flux.

**Replacement**

> At each face evaluate ρD at the arithmetic mean primitive state and set J_F = −(ρD)₍face₎ ΔY/Δn, where Δn is the center spacing normal to the face. For the donor cell u on the higher-Y side, J_max = ρᵤ clip(Yᵤ,0,1)√[8k_B Tᵤ/(πm_Cu)]/4. Use Jₙ = J_F/(1 + |J_F|/J_max) for J_max > 0 and zero otherwise. The energy flux includes (h_Cu − h_air)Jₙ. At Y = 0 the table uses D evaluated at Y = 10⁻⁶.

### M4. Describe the camera selection rule and identify the limits of its provenance

**Location.** SI §1.5, lines 114–118. SW S20, line 14.

**Problem and evidence.** “For each line” and “Version 3” obscure a row-dependent omission and conflate the spectral algorithm with an atomic dataset. See `configs/imaging/v3_kz_C0.yaml` lines 15–26, `src/lipsim/image/run.py` lines 189–217 and `forward.py` lines 197–220 and 390–465. The 10⁻⁶ criterion sets grid resolution. It does not select lines. The optically thin shortcut requires a bound below 10⁻⁸ and both filter edges more than 1,000 maximum half widths away. Native shells end at about 686.9 µm under the 700 µm cutoff. The Stark lookup in `83b49f23:src/lipsim/image/forward.py` lines 180–186 uses a 50 pm wavelength window without a species test. At the reviewed revision lines 180–194 permit a 5 pm window for Cu I only. I found no camera execution manifest linking the saved series to one rule and one population-table digest. Supply that link if available. Do not infer the camera checkout from the solver revision.

**Replacement**

> Spectral transfer v3 uses the NIST and observed Kurucz lists (2900–2902). In each native axial row we retain lines contributing at least 10⁻⁴ of the optically thin line sum over distinct absolute ray offsets. We add each retained line’s excess over continuum independently, neglecting overlap between lines. We use the thin limit when the optical-depth bound is below 10⁻⁸ and both band edges are more than 1,000 maximum half widths away. The 10⁻⁶ cutoff sets the width scale for quadrature, with transformed spacing at most 0.15. We use pixel-center rays, complete shells within 700 µm and axial overlap weights. The archived configuration alone does not identify the executed Stark matching rule or population-table checksum.

### M5. Disclose the independent 0.05 ns input failure and its repeat

**Location.** M Table I and VI line 132, SI §3.1 line 159 and S3a, SC S5a line 7.

**Problem and evidence.** The coarse endpoint contributes to the quoted evaporation reduction and phase-explosion sequence. Its fixed inputs missed a separate registered check. `S1_S2_pair_method.md` line 20 gives 5.434793 ng and 5.501596 µm used. `S1r/score.json` gives residual fractions 0.000541887 and 0.0000005234. `docs/PREREG_v0.md` lines 1922 and 1929 require reporting this repeat while preserving the original matched pair. The rebuild from the original 0.00625 ns case is a different operation.

**Replacement**

> At 0.05 ns the original droplet mass and radius differed from the target-derived values by 8.17% and 24.42%, both above 5%. A separate repeat with 5.87881 ng and 4.15808 µm reduced the discrepancies to 0.0542% and 0.000052%. We retain the original 0.05 ns case in Tables I and S3–S5 to keep its inputs matched to 0.025 ns. The repeat is outside the 14-case comparison.

### M6. Separate comparison limits, launch checks and journal recovery

**Location.** SI §3.1 lines 182–189 and S3. Applies also to S4–S5 and the finer liquid forcing.

**Problem and evidence.** “Passed with little margin” can be read as an overall verdict. `S3r/close_check.json` records a failed fresh-start command check with dependent checks blocked. The separate exchange record passed its source comparison. `S5r`, `S5W_lo` and `S5W_hi` each record a killed server in `score.json`. The recovery statement in `docs/PREREG_v0.md` lines 1969–1970 covers all three. Their original exit checks remain failed. The current disclosure covers only one. These are separate from the physical pressure test and do not imply corrupted gas fields.

**Replacement**

> The rebuilt 0.0125/0.00625 ns no-jump pair met the five numerical comparison limits. The archived 0.0125 ns launch-command check failed, although its recorded exchanges agree with the source history. At 0.003125 ns the launcher terminated all three target processes at its 600 s limit. We recovered their target outputs from the exchange journals. The original exit checks remain failed. The plume fields and images are from the original gas calculations.

## 4. Should fix

### R1. Define the measures behind Table S3

**Location.** SI §3.1 lines 159–184, Cu line 30, SC S5e and C Fig. 4(c).

**Problem and evidence.** “Copper vapor” can be mistaken for gross evaporation or the final inventory. The pressure shares and running mean also describe different series. See `2126881a:scripts/score_sync.py` lines 547–596, `docs/STAGE_1225.md` line 24 and `scripts/diag_wall_pressure_pairs.py` lines 22–53. The registered score is 0.126881. The lagged target series at the coarser step gives 0.147969 and shares of 74.63% and 65.69% in `wall_pressure_pairs_1225.md`. Those figures do not invalidate the reported 76% and 84% on 0.5 ns bins.

**Replacement**

> We compare gas histories in 0.5 ns bins at target rings. Pressure uses an unweighted relative L₂ norm and transmission an area–duration weighted absolute rms. For impulse we integrate pressure in time first and use an area-weighted relative L₁ norm. Vapor error is the larger target-side or gas-side relative difference in cumulative ordinary plus rapid release, before recondensation and excluding droplets. Relative errors use the finer case. In the finest no-jump pair, 76% of the binned squared pressure difference lies within 3 µm of the axis and 84% occurs at 72–172 ns experimental delay. These subsets overlap. A 10 ns running mean of the lagged pressure used by the target gives 0.117.

### R2. Define the target heat update, density and reused symbols

**Location.** SI §§1.2–1.5, lines 13–23, 32–34, 67–74, 96 and 120. P S14–S16. SI §3.2 line 199.

**Problem and evidence.** Both copper densities are listed. Choosing the liquid density on melting would change the target solve. The draft omits the fusion interval and capped optical temperature. The collision rate and optical frequency share ν, conductance and Planck’s constant share h, and s denotes pitch, noise and a reference shift. α is introduced after its first use in the SI equation. See `83b49f23:src/lipsim/target/model.py` lines 81–109 and 299–334. Apply the new subscripts to the corresponding equations and columns.

**Replacement**

> The target uses 8960 kg m⁻³ in both phases. The separate liquid calculation uses 8000 kg m⁻³. Each implicit sweep adds Lₘ/(2 K) to the specific heat within 1 K of melting. We apply the final sweep’s energy increment to stored enthalpy and invert the sharp fusion jump. For absorptivity and evaporation Tₛ is the lower of the surface temperature and the release limit. Set ω = 2πc/λ and ωₚ² = nₑe²/(ε₀mₑ), with nₑ the metal conduction electron density. Denote the Drude collision frequency by ν_D and the molecular conductance by hₘₒₗ, with α the accommodation coefficient. In the continuum law h is Planck’s constant and ν is optical frequency. Use s_px for image pitch, s_B for background noise and s_E for the energy shift.

### R3. Qualify the energy reference and what agrees in the copper repeats

**Location.** SI §3.2 lines 199–201 and 214–226, Cu line 13 and S12.

**Problem and evidence.** Applying the single printed shift to all S4 rows changes the tabulated-property result. `T_r2/score.json` gives −5.240183 MJ kg⁻¹, versus −5.189761 for `S4r` and `Lstar_r2`. The condensation column uses another reference. The two repeats differ substantially in S12. Their respective rebuilt-to-input mass ratios are 0.999688 and 0.999951, with radius ratios of one.

**Replacement**

> For each case we use its own liquid enthalpy at boiling in s_E = 5RT_b/2 − Lᵥ − Hₗ(T_b). The shift is −5.24018 MJ kg⁻¹ with tabulated copper data and −5.18976 MJ kg⁻¹ in the other S4 rows. Condensation heat equals the positive native energy removed less the condensed mass times (5RT_b/2 − Lᵥ). In each property repeat the prescribed droplet mass and radius agree with the values inferred from that repeat’s own target history to within 0.04%.

### R4. Give the droplet source rule and distinguish its latent cost

**Location.** SI S1 line 60, §§1.3 and 3.2 lines 96 and 210, P S15 line 52.

**Problem and evidence.** The input table does not explain how a volume per joule becomes an injected mass, which energy is used or which cells feed the droplets. See `83b49f23:src/lipsim/batch.py` lines 65–97, `target/build.py` line 77 and `pluto/lip/lip_glue.c` lines 204–210, 361–424 and 705–719. Using the 393.6 µJ integral in place of 400 µJ would change the prescribed mass. A separate source term carries energy with evaporated copper.

**Replacement**

> We prescribe M_d = max(ηEρₛ − M_v, 0), with nominal E = 400 µJ, removal volume per energy η and cumulative vapor mass M_v from the preceding target solution. The initial radius is 0.945 times the area-weighted mean maximum melt depth over molten rings. We inject mass at a constant rate over 84.7–300 ns solver time in 1 ns parcel bins. Only cells with copper mass fraction above 0.5 supply droplet heating. The 0.032 µJ estimate covers latent heat alone. The doubled-mass estimate holds the gas history fixed.

### R5. Restrict the image claims to the demonstrated delays

**Location.** M IV B lines 100 and 108–110, discussion and conclusion lines 154 and 168, SI §3.1 line 187.

**Problem and evidence.** The broad axial-deficit wording fails at three late delays. From `S4r/metrics_b_sa_high.csv` and `data/exp/metrics_high.csv`, calculated and measured widths in µm are 121.3 and 108.0 at 580 ns, 117.1 and 108.0 at 730 ns, and 117.6 and 89.5 at 740 ns. `S3W_lo` and `S5W_hi` lose both final detections. The archived `frames_b_sa.npz` sums give 18.24% at 330 ns, so “at most 18%” is too strict. At 730 and 740 ns the corresponding differences are 28.57% and 31.47% before processing and 23.78% and 28.25% afterwards.

**Replacement**

> All 14 conducting cases give too small an axial width at 300 ns and too large a 200-to-450 ns signal ratio. The main width exceeds the measured width at 580, 730 and 740 ns. Two cases (0.0125 ns, α = 0.698 and 0.003125 ns, α = 0.823) yield no detection at either 730 or 740 ns, leaving 26 common nonreference delays. Relative to the finer no-jump case, the main radiance sum differs by up to 18.24% through 630 ns. The differences reach 28.6% and 31.5% at 730 and 740 ns. The last two processed differences are 23.8% and 28.2%.

### R6. Identify the defective comparator in the artwork

**Location.** M PDF pp. 9 and 11, Figs. 3 and 4, C lines 11–13. Source labels in `scripts/paper_hotcore.py` lines 20–22 and `scripts/paper_runs.py` lines 16–26.

**Problem and evidence.** “No gas conduction” and “no cond.” suggest a deliberate switch and invite a false inference about the wall. The archived defective case transfers 40.6 µJ to the wall in SC S5d. The captions already distinguish the status-code error and changed build. Replace the embedded labels, including repeated map labels. Preserve wall-jump and coupling identifiers.

**Replacement**

> Fig. 3 — Defective bulk conduction, prescribed source · Restored bulk conduction, prescribed source · Restored bulk conduction, stepwise source. Wall exchange is active in all three.
>
> Fig. 4 — Prescribed, bulk defect · Prescribed, bulk active · Stepwise, bulk active.

### R7. Specify the projected-height rule and the samples in Table S10

**Location.** SI §2 lines 151–153, SC line 223, C Fig. 6 line 17.

**Problem and evidence.** Including the connected contribution could mean taking the union of all projected liquid before thresholding. `scripts/spatter_visible_top.py` lines 25–74 thresholds two constructions separately. The S10 wording can also assign the 17 markers to the late mean. `scripts/paper_fig4.py` lines 69–88 uses line style only in panel (a), point shade in (b) and coverage shade in (c).

**Replacement**

> We clip interface segments at the connected height and measure occupied vertical intervals on a 1/64 µm grid. Separately we rasterize the union of projected droplet disks at 0.125 µm. At each threshold we take the higher of the two qualifying 2.5 µm row edges before computing the median over seeds. Native and matched late means use 169 outputs and four measured delays, respectively. Only the geometric rms difference uses all 17 markers. In Fig. 6 grid spacing is encoded by line style in (a), point shade in (b) and symbol fill in (d). Shade in (c) denotes coverage.

### R8. Complete the data and image provenance statements

**Location.** M lines 172–184, C lines 9 and 25, SW S20 and both PDF credit lines.

**Problem and evidence.** Instructions to the authors remain in the reader-facing versions. The comparison CSVs establish a derivation path for the reported scores. They do not establish access terms for raw fields, a camera population table or rights in third-party supplementary images. A general article credit cannot establish those rights. The following is a factual interim replacement. Supply the authorized credit, access terms and deposit identifier before release, and avoid asserting permission until confirmed.

**Replacement**

> The comparison tables and derived front positions are in JolinChenxx/Claude, revision 57ba164c, under results/PAPER_1228/tables. This directory excludes the full set of 321 pressure fields and the camera population tables. Experimental frames were adapted from Chen et al. [@DATA], Supplementary Fig. S4. We inferred gray levels from the published color scale and replotted them.

## 5. Optional editorial items

### O1. Add calls to the standalone tables and time units to the comparison tables

**Location.** M II B before Table I, SI §§1–2 and the opening of P, SC lines 149, 153, 165, 177, 181, 195 and 209.

**Problem and evidence.** The caption and text scan found no inbound prose call to Table I or S1, S2, S13, S14, S16, S17, S18 or S19. S8 and S9 require the reader to infer time units from nearby examples. The other calls were checked as ranges as well as individual references. Place these sentences at their respective introductions.

**Replacement**

> Table I groups the 14 conducting cases by source, exchange interval and wall condition. Tables S1 and S2 specify the plume and liquid grids. Tables S13 and S14 give the constants and observation settings. Tables S15 and S16 give the copper inputs. Tables S17 and S18 describe the gas mixture and molecular data. Table S19 gives the adopted line widths. In S8 label the column “Delay (ns)” and in S9 label the time columns “t₁ (ns)” and “t₂ (ns)”.

### O2. Mark the composition entries as pre-normalization values

**Location.** P S17, lines 79–89.

**Problem and evidence.** The N₂, O₂ and Ar entries sum to 0.99964, although the introductory sentence implies a normalized column. The registry supplies these three inputs before normalization in `e7f9db81:src/lipsim/eos/mixture.py` lines 96–102.

**Replacement**

> Table S17 lists dry-air mole fractions before normalization. We divide the N₂, O₂ and Ar entries by their sum, 0.99964, after omitting trace gases.

## 6. Future work outside this decision

Independent trigger and radiometric data, a conserving full-duration interface calculation, independent refinement of the gas and target grids, and an otherwise matched comparison of transport implementations would test the physical interpretation. None is required for this revision. The present data do not determine the sign or size of the change from including NO in the missing transport terms.

## Audit trail

The review materials are confined to `D:\sim_runs\DIAG_1226\review_G`. The local clone is `repo`. Historical source extracts, the score script, registry snapshots, rendered pages, `audit.py` and the final assertion log `audit.csv` are alongside this report. The log columns record the check, displayed or expected value, reference or observed value, tolerance and outcome. Text checks use the two middle columns as Boolean predicates. The audit script reads the existing archive and runs numerical reductions only. No solver was started, no manuscript or repository file was edited, and no result was committed or pushed.

