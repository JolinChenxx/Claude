# Panel 1216, Claude's independent view (written before reading astra 1216-D and Carbon 1216)

The estimates are order of magnitude only. Assumed plume state near the spatter top at z = 50–200 µm, t = 150–500 ns:
- T ≈ 1–2 eV;
- n_heavy ≈ 1e24–1e25 m⁻³, so ρ_g ≈ 0.1–1 kg/m³;
- p ≈ 0.2–3 MPa.
These must be replaced by it15 field values (export_plume) before any PREREG number is frozen.

## 1. Ranked interactions

**(1) Gas pressure on the whole liquid surface (mode B).** Plasma → spatter, momentum.
- A net pressure difference of 1–5 MPa across a 1 µm sheet gives a = Δp/(ρ_l h) ≈ 1e8–6e8 m/s², so Δv ≈ 40–190 m/s over 300 ns.
- This is the same order as the spatter speed (90–400 m/s), so it can decelerate or accelerate the crown and set a plateau.
- It also removes the arbitrary H_A, whose non-monotonic sensitivity is the largest S-v0 weakness.
- **Needed by 12-18.**

**(2) Heating and evaporation of the liquid in the plume.** Plasma → spatter energy, plus Cu vapour → plume.
- Heat flux: kinetic (Knudsen) q ≈ ¼ n v̄ · 2kT ≈ 1e9–1e10 W/m² at 1–2 eV. Ion-sheath heat flux is of the same order. Radiative absorption from an optically thick 1 eV core is ≲ 1e9 W/m².
- Energy to heat and boil off Cu from melt: ρ(cΔT + L_v) ≈ 4e10 J/m³.
  - A 1 µm drop or a 0.5 µm sheet holds about 1e4 J/m² per exposed area.
  - Full evaporation therefore takes about 1–10 µs at 1e9–1e10 W/m², and about 100 ns only if q ≈ 1e11 (the hot core, early).
- **Implication:** complete evaporation within 500 ns needs the hot-core conditions. Partial evaporation of thin rims and sheet edges, and the loss of their shadowgraph contrast, is plausible. This must be computed, not assumed.
- **Plume Cu inventory:** the vaporised mass in the source is 0.3–0.7 ng (P2-SR records), while the spatter above the face is about 10 ng.
  - Evaporating only 5% of the spatter would roughly double the plume's Cu, and remove about 3 µJ (about 7% of the plume energy).
  - This feedback on brightness and late light (L730/L300 is already too high) is potentially large.
- **Diagnostic by 12-18; in the loop by 12-21.**

**(3) Vapour recoil from evaporating liquid surfaces.**
- p_r ≈ 0.54 p_sat(T_s): about 0.05 MPa at 3000 K and about 0.5 MPa at 3500 K.
- On a 1 µm sheet that gives Δv ≲ 20 m/s per 300 ns, unless T_s exceeds 4000 K.
- **Secondary.** It is booked inside model (2).

**(4) Moving liquid geometry → plume (S-v1a).**
- It confines and shields the near-wall plume. It is the only channel that changes the near-wall morphology directly.
- It needs new PLUTO wall code, with 4 astra blockers.
- **Needed by 12-21.** By 12-18 only the gates can be expected.

**(5) Drag and heat exchange of detached drops with the gas.**
- Δu ≈ 1e3 m/s gives a ≈ (3/8) C_D ρ_g Δu² / (ρ_l a) ≈ 5e7 m/s² for a = 1 µm, so Δv ≈ 15 m/s per 300 ns. Small for the top height; relevant for drop trajectories only.
- **Neglect by 12-18; include as a parcel bound by 12-21.**

**(6) Shock–liquid interaction, Marangoni, cavitation, NP formation, drops absorbing or scattering plume light:**
- **Neglect, with a bound.** Drop shadowing of emission is part of the composite image, so it is handled by imaging, not dynamics.

## 2. Synthetic Fig. 4e2
- **Shadowgraph channel:**
  - the liquid is opaque, so the line-of-sight optical depth through the revolved VOF geometry is taken as binary;
  - the shock comes from the line-of-sight integral of ∇²n_gas (refractive index), or a simpler projected |∇ρ| proxy;
  - pump–probe background subtraction follows the paper.
- **Emission channel:** the existing C0 camera model (band b, 500 µm defocus) at the same times.
- **Composite:** the paper style (emission colour map plus shadow overlay) at 150, 210 and 330 ns (S14), and at 760 ns for the plateau.
- **Quantitative comparisons:**
  - spatter top against the plume bottom at threshold 80 (S12b);
  - the distance between the bright-core centroid and the spatter top;
  - the shock radius;
  - h(t) against Fig. 4e1.

## 3. Plan
**By 12-18 12:00:**
- **A1:** the synthetic e2 renderer on the existing one-way S-v0 + it15 (labelled one-way).
- **A2:** VOF mode B. PLUTO it15 gas pressure on the whole interface, with a gas-validity mask, to 800 ns at 0.125 µm on X and F. This removes H_A.
- **A3:** a heating/evaporation post-processor over the VOF surface and pieces in the it15 plume field. Output: evaporated mass, surface T, recoil, and whether the top recedes.
- **A4:** S-v1a code and gates.

**By 12-21 12:00:**
- **B1:** PLUTO with the moving wall plus a spatter-evaporation Cu source (from A3, conservative).
- **B2:** VOF mode B on the updated gas field (one Picard pass).
- **B3:** the final composites and metrics.

**Kill criteria:**
- If A3 shows less than 1% of the spatter evaporates by 800 ns, evaporation cannot make the plateau. Drop it from the loop and report.
- If A2 changes the top by less than 10%, mode B is not the plateau mechanism either.
- S-v1a G < 3 µm → as in PREREG.

## 4. PREREG now
- **Mode B definition:** the gas-validity mask and the pressure interpolation; physical, with no free number.
- **Heat-flux model:** Knudsen kinetic + sheath. The coefficients come from the literature (accommodation 0.5–1, as a bracket). Cu p_sat(T), L_v and c_p are from the registry.
- **Evaporation:** Hertz–Knudsen–Langmuir with a 0.82 back-flux factor bracket.
- **Falsifiers:**
  - the top height and plateau against Fig. 4e1;
  - the bright-core–top coincidence;
  - L730/L300 not made worse by more than 0.05.

## 5. Risks
- **Weekend shutdown:** 12-19/20 are inside the 12-21 window. Ask the user.
- The PLUTO moving wall may not pass its gates in time. Fallback: B1 without the moving wall, with the evaporation source only.
- The mode B pressure from a non-converged it15 (P2-SR not converged) is itself uncertain. Bracket X and F.
