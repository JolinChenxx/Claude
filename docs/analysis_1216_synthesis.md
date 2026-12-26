# Panel 1216 synthesis and work plan: spatter–plasma coupling toward Fig. 4e2

**Inputs:**
- docs/brief_1216_coupling.md (fact pack);
- docs/analysis_1216_claude.md (written first, blind);
- astra 1216-D (gpt-6.3-astra, high, Junlin account);
- Carbon 1216 (gemini-4-carbon). Its text was read at item 11 of about 12; the remainder is appended if it changes anything.

**Milestones:**
- **M1:** 2026-12-18 12:00, a good intermediate result.
- **M2:** 2026-12-21 12:00, the best near-final result.

## 1. Where the three agree
1. **Whole-interface gas pressure (mode B) is the first coupling to add.**
   - It removes the arbitrary H_A, the largest S-v0 weakness. Its effect is Δv of about 40–190 m/s (Claude) and 38–125 m/s (astra) on a 1 µm sheet, the same order as the spatter speed.
   - crown.c already has a mode-B branch. Missing: a validated gas-sampling mask (artificial walls, below-floor queries, out-of-domain cells), and a (t, z, r) drive built from the it15 dbl output every 2.5 ns.
2. **The synthetic Fig. 4e2 composite should be built now, independently of new hydro.** It gives the M1 deliverable a guaranteed image.
   - **Liquid shadow:** the revolved VOF, including detached pieces, treated as opaque and supersampled.
   - **Shock shadow:** the transverse Laplacian of the line-of-sight refractive-index integral. Carbon adds Gladstone–Dale for air and Cu⁰, and the free-electron term.
   - **Background:** pump+probe minus pump.
   - **Emission:** the C0 camera.
   - **Times:** exp 150 / 210 / 330 ns, which are solver 178 / 238 / 358 ns; plus 500 ns for the plateau.
3. **Visibility matters.** The paper measures a shadowgraph extinction edge; the VOF H_any is the single highest liquid cell. Both reviewers stress an optically detectable top H_vis. The leading F liquid at 180–240 ns has an equivalent radius of only about 0.15 µm, which is resolution-limited. **H_vis is a new primary observable.** H_any and H_conn are kept.
4. **S-v1a moving-wall feedback is for M2, not M1.** M1 gets only the gates.
5. **Drag on drops of 1 µm or more is negligible** (Δv ≲ 15 m/s). Marangoni, a late shock re-hit and NP formation are neglected, each with a bound.

## 2. Disagreements and how they are resolved (by computation, not opinion)

**(a) Can plasma heating evaporate the leading liquid and produce the plateau?**
- **astra:** kinetic Knudsen flux with the repo v1r closure gives at most about 2 GW/m². A 1 µm drop needs microseconds, so bulk evaporation is unlikely to explain the plateau.
- **Claude:** same order, unless the hot core early on gives about 1e11 W/m².
- **Carbon:** ion-sheath heating (γ_s 6.5–8.5) plus surface recombination (7.73 eV per Cu⁺) gives q_net about 1e9–4e10 W/m² after vapour shielding. 200–400 nm rim drops then burn off in about 300 ns, which yields a visibility horizon at about 150–165 µm.
- **Resolution:** W2 integrates the actual thermal dose along the actual VOF surfaces and pieces in the it15 fields, under **two pre-registered heat-flux brackets**: K = kinetic/v1r only (astra), and S = kinetic + Bohm sheath + recombination with vapour shielding (Carbon).
- **Kill rule:** if even bracket S cannot remove the leading resolved liquid by 500 ns, plasma evaporation is rejected as the plateau mechanism, and that negative result is reported. Both reviewers value a negative result.

**(b) Laser interception by the rising liquid.**
- **astra:** the F facets at solver 50–70 ns intercept about 23–25% of the beam geometrically; the pulse peaks at 54.7 ns.
- **Carbon:** the pulse is over while H_top < 7 µm, so this is negligible.
- These are not contradictory: the interception is radial coverage at low height. **Resolution:** W2 computes the intercepted energy, which feeds back on the source only if it exceeds 5% of the absorbed energy. It is reported in M1 as a budget item.

**(c) Unphysical liquid tension (−88 / −74 MPa) in the incompressible VOF** (Carbon).
- This could bias the X rise low. It is a real model limitation.
- **Resolution:** a registered sensitivity (a cavitation clamp p_l ≥ p_sat(T), or a tension cutoff) for M2. It is not the production default.

**(d) Cu I emission from evaporated cold Cu⁰ at the spatter top** (Carbon): a 1.0–1.3 eV Saha–Boltzmann emission peak, possibly explaining "the bright core coincides with the top".
- This is novel and testable.
- **Resolution:** only if W2 shows non-negligible Cu addition near the top (> 0.05 ng). Then the M2 two-way source run (W6) is imaged with and without the added Cu. This is a registered branch.

## 3. Work plan

### M1: 12-18 12:00, about 40 h

| ID | Work | Who / where | Ready by |
|---|---|---|---|
| W0 | Freeze the PREREG items below. Codex card T100: export the it15 native fields from the dbl. (i) Full (ρ, p, T, n_e, v, Cu fraction) at solver 178/238/358/528 ns, plus the S4 frame times. (ii) The p(t, z, r) drive over z ≤ 400 µm, r ≤ 200 µm, all 321 dbl, for mode B. | Claude, Codex | 12-17 02:00 |
| W1 | **Synthetic Fig. 4e2 renderer** (scripts/composite_4e2.py): liquid shadow, shock shadow, background subtraction, C0 emission, plus a first-opaque occlusion branch. Composite in S14 style with component panels. Metrics: H_any / H_conn / H_vis, B80 − H_vis (sensitivity at thresholds 40/120), top-to->100 distance, shock radius. First version on S-v0 Linux X/F + it15. | Claude (cloud); renders on a workstation | first images 12-17 midday |
| W2 | **Interaction budget along actual trajectories**: pressure impulse, thermal dose (brackets K and S), evaporated mass, surface T, recoil, drag, laser interception, Cu added against the contemporaneous plume Cu. | Claude (cloud script, it15 fields from T100) | 12-17 evening |
| W3 | **Mode-B VOF.** Gas-validity mask, a gate (static-pressure test plus a comparison with mode A below H_A), then X and F at 0.125 µm to 800 ns on bvrop8c (2 × OMP 8, about 4–15 h). | Claude code; bvrop8c | runs start 12-17 morning, done 12-17 night |
| W4 | **S-v1a PLUTO moving wall**: code, then astra review, then 3 gates (ledger, static regression, analytic piston). Reconcile the Ḋ issue (astra). The PREREG amendment for the cell raster is already used. | Claude code; Codex runs the gates | gates by 12-18 morning |
| W5 | **M1 package**: composites at 150/210/330/500 ns for S-v0 and mode B (X, F); the budget table; mechanism verdicts; an honest list of which feedback channels actually ran. | Claude | 12-18 11:00 |

### M2: 12-21 12:00

| ID | Work |
|---|---|
| W6 | **S-v1a paired runs**: control vs moving wall, X and F, three 16-rank PLUTO jobs at a time on the main workstation. Then imaging, G, and composites. |
| W7 | **Causal parcel module**: detached pieces become parcels with heat, evaporation, condensation and drag, with conservative exchange into PLUTO (Cu source, cooling). In that branch it replaces the legacy DROP scalars and never adds on top of them. Run it if W2 shows the exchange above 1% of the inventory. |
| W8 | **If W2 says evaporation is significant**: S-v1b surface-following source plus the Cu I emission branch (d). |
| W9 | **VOF sensitivities**: the cavitation clamp (c) and σ(T). Registered; reported, not adopted by agreement. |
| W10 | **One pressure-return Picard pass** on the early window (stretch). Final composites and metrics. A blind low-fluence check if time allows. |

**Fallback order (astra):**
1. verified moving-wall composite;
2. verified one-way mode-B composite with the thermal budget;
3. the registered one-way composite.

Always state which channels ran.

## 4. PREREG items to freeze before the corresponding code runs
- **Mode B:** the gas-validity mask, the interpolation, the treatment of cells below the floor or in walls, and a no-clamping rule. Kill if valid gas pressure cannot be established on the pressure-bearing interface.
- **Thermal brackets K and S:**
  - registry Cu properties: L_v(T) with Watson exponent 0.38, σ(T);
  - accommodation 0.65–1, sheath factor 6.5–8.5, recombination 0.85–1;
  - back-flux 0.18, vapour-shielding f_vs from ln(1+B)/B.
- **H_vis definition:** a projected extinction τ ≥ 0.1 at the probe wavelength, Mie extinction for pieces, PSF from the camera registry. Plus the H_vis falsifiers.
- **Mechanical falsifier:** a mechanism that cannot change the speed by 10% or the height by about 10 µm across its brackets is deprioritised for the height claim.
- **Exchange omission:** below 1% of the global and near-wall budgets.
- **S-v1a:** as already registered, plus the cell-raster amendment and the Ḋ reconciliation.
- **Adoption gates** (frozen jointly):
  - shock ≤ 0.10, early light ≤ 0.28, axial error ≤ 32 µm, aspect error ≤ 0.264, width within 10%, L730/L300 ≤ 0.201;
  - spatter: rise 275–413 m/s, RMSE ≤ 25 µm, |plateau slope| < 50 m/s, against both the digitised (293) and the published (344 m/s) values.

## 5. Compute
- **Main workstation:** three 16-rank PLUTO jobs (S-v1a gates, then the paired runs).
- **bvrop8c:** up to 6 OMP-8 VOF members (mode B X/F, the S-v1a geometry export, sensitivities).
- **Cloud:** scripts and light tests only.
- **Weekend:** if the workstations follow the Friday–Sunday shutdown, M2 has about 60–70 h of compute. W10 is dropped first, then W9; W6 is kept.
