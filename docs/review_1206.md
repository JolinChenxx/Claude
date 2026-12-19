# Review 1206: code and derivation audit of the adopted model (consolidated)
**Request (user, 2026-12-06):** "a three-way review of the current best result's code and its mathematical and physical derivations: is anything unphysical, or in need of improvement or optimisation? Polish the model into a complete state."

**Inputs:**
- brief: docs/brief_1206_code.md;
- independent analyses: analysis_1206_claude.md (committed before reading the others), analysis_1206_astra.md, analysis_1206_carbon.md.

## Verdict
The adopted model is **not yet a finished, defensible code state**. The three audits found genuine coding errors in three places: the forward imaging, the target source, and the source and wall coupling. They also found one physics data gap that makes the radiative loss non-monotone in T. Several of these touch exactly the open discrepancies: the early σz and morphology, and the slow late decay. **The S4 comparison numbers in final_report_S4.md therefore stand as provisional until the bug-fix reruns below are done.** Nothing here is tuning. Bugs are fixed regardless of the direction they move the result.

## Agreed findings, with status

| # | Finding | Found by | Effect (evidence) | Status |
|---|---|---|---|---|
| I1 | Voigt grid and filter: one row-wide uniform grid set by the broadest Stark profile; narrow profiles sampled at line centre; wings integrated beyond 498–522 nm | claude, astra | **T060 frames: unblurred self-absorbed/thin = 1.26 / 1.35 / 1.62 at 20 / 30 / 50 ns (physically impossible).** Synthetic rows: outer columns ×25–32, σx 27 → 41 µm. Only 54% of Cu I 521.8 nm is inside the band at n_e = 1.2e24. | **Fixed** (spectral v3, 2dc402ed) |
| I2 | Lines and continuum transferred separately; lines beyond 99% added thin (diverges when thick) | claude, astra | Up to 46% high locally; thick slab ×2.7 B before the fix | **Fixed** (v3: joint κ_c + κ_l; all significant lines exact) |
| I3 | Log interpolation in Y of populations (1e-300 placeholder) | astra, carbon | n at Y = 5e-4 is 1e-160× true; −45% at Y = 0.0055: the dilute halo vanishes | **Fixed** (trace_linear) |
| I4 | Gate integrates ~7.5 ns, not 10 | astra | ~6% on the early rise | **Fixed** (gate_exact) |
| I5 | Imaging uses the uservar T, which predates RKL conduction and diffusion | carbon | Local, at fronts | **Fixed** (T_from_p) |
| I6 | Dissolved levels emitted in imaging but excluded in the hydro NEC | astra | Dense cells | **Fixed** (v3) |
| S1 | Target table ends at 400 ns, PLUTO at 800: T_s frozen at its 400 ns value for half the run (conduction exchange, evaporation and recondensation switch) | carbon | Axis T_s(400 ns) ≈ 1700–3400 K depending on shielding (commander replay) | **Fixed** (batch passes tstop, 9d6f1578) |
| S2 | Knight state evaluated before the T_s cap is applied | astra, carbon | Vapour mass over 0–150 ns +16% at 20% transmission (+111% unshielded) | **Fixed** (99464e37) |
| S3 | Target axis rings outside the feedback grid: transmission 1, p_w 0 | astra | 5.2% of the beam energy | **Fixed** (even continuation) |
| S4 | Evaporated mass keeps the cell's radial velocity (creates radial momentum) | astra, carbon | Near the spot edge, ~1–2% on widths | **Fixed** |
| S5 | Wall geometry re-evaluated in RKL sub-stages: pushed content lost; budgets count wall cells | carbon | ~2% of the near-rim Cu early | **Fixed** (frozen per step) |
| S6 | Droplet vapour energy from LTE-ionised vapour at the cell density | carbon | Small for the adopted size (<0.5% evaporates), but wrong in sign | **Fixed** |
| S7 | Recondensation p/ρ with ρ below the table floor | carbon | Trace cells | **Fixed** |
| S8 | D_cuair = 0 at Y = 0 (tracer limit finite) | astra | Mixing front | **Fixed in tables** (needs re-table) |
| N1 | **NEC non-monotone in T:** NIST has 37 Cu I lines with A and no Cu III+ lines, so the hottest Cu radiates least (×4.9 drop from 23 to 40 kK at ρ = 0.1) | claude, carbon | Directly relevant to the too-hot core and the slow late decay | **Open: needs complete line data** (see below) |
| P1 | T060 Picard seeded from T026 G0 it1 (another configuration): no self-consistent fixed point; p_wall unrelaxed | astra, carbon | 3–8% on vapour mass (est.) | **Open: same-configuration Picard in the rerun** |
| R1 | Audit (f) "no occlusion" bracket contradicts the stated optics (the face edge is in the focal plane, so the cut is sharp); the physical correction is Cu reflection | claude | Under the stated optics the instrument bracket is 34.4–35.8 µm, not 8–27 | **Report to be corrected** |
| R2 | Conservation and convergence claims need qualifiers: silent T > T_max clips, 21,945 recovery warnings, T061 is radial-only refinement | astra | — | **Report** |

**Disagreement:** on N1, carbon recommends a caveat only, citing T059 as the bound. The commander and astra's general standard (a pre-declared completeness item, already listed in PLAN v3 §3.2 v1 and in STATE 11-15, never done) favour fixing it. **Decision:** fix it, if the user approves the data download. T059 bracketed a blackbody scaling of Cu-cell losses; it does not repair a radiative loss that decreases with T inside the hot core.

**Noted, not acted on:**
- the Knudsen-layer L_v(T) and surface recession;
- the Z̄ > 1 Braginskii coefficient and Eucken factor;
- the non-hydrogenic Unsöld bf;
- Debye–Hückel consistency, the ion-sphere radius from the heavy-particle density, g_top;
- depth-dependent defocus;
- the rim mask on foreground gas;
- edge derivatives and s == 2 clips;
- wall sources at JBEG on raised rims (not the adopted ring);
- hydro-table log interpolation for fields with zeros (the C code falls back to linear, so it is not catastrophic).

All are within the declared uncertainties or <1–2%.

## Plan (P1 polish; declared in PREREG_v0 'P1 polish' before any rerun)
1. **Stage A (workstation, post-processing only, ~2–4 h):**
   - re-image T060 high_xg4_G0wr it2 and T061 G0wrr with `configs/imaging/v3_rim.yaml`;
   - metrics with the unchanged definitions, side by side with v2r. This shows how much of the early discrepancy was the imaging bug.
2. **Stage B (workstation, ~1–1.5 days):**
   - new PLUTO build (v1x5: S4, S5, S6, S7);
   - re-table with the trace-D fix;
   - target with S1, S2 and S3;
   - the adopted configuration (xg4 G0wr) through a same-configuration Picard chain to the declared < 10% target/PLUTO absorption criterion, plus the G0wrr member;
   - imaging v3_rim.
3. **Stage C (needs the user's download approval):**
   - complete Cu I–III line data (Kurucz gfall) for NEC thin/trap and for the band lines;
   - run as a parallel member of Stage B with the same fixes, so the effect of N1 is separable.
4. **Then:**
   - rewrite final_report_S4.md from the Stage B/C results, with R1 and R2 included;
   - the primary metric definitions and every past verdict on mechanisms stay as they are.
