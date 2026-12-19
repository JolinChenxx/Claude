# Independent code and derivation audit: carbon, 2026-12-06 (retry thread; transcribed and condensed, numbers verbatim)
The first carbon thread was interrupted by the commander at ~16 min, on a wrong reading of the wait timer. The retry audited `ws` at 3cc2866 with focus files assigned to avoid overlap with astra (lip_glue/init/lip_tables/EOS C; mixture/saha/tables; target/batch; props). The Python checks ran on the workstation lipsim env (<10 s each).

## A. Findings (severity as given by the reviewer; commander's verification in brackets)
1. **bug: evaporated droplet mass carries LTE-ionised vapour energy** (`lip_glue.c:509, 535`).
   - `einj = e(ρ_cell, T_cap = 7020 K, Y = 1) − L_v` gives +7.92 / +3.16 / −0.35 / −1.83 MJ/kg at ρ = 1e-4 / 1e-3 / 1e-2 / 1e-1, vs −4.15 MJ/kg for a liquid at T_b. Rarefied cells are heated instead of paying L_v.
   - Reviewer's estimate: τ_L −15 to −40 ns.
   - [Verified in code. The effect is likely much smaller than estimated: with the adopted melt_rp droplet size, <0.5% of the launched mass evaporates (STATE, v1r). Fixed: vapour energy at the saturated-vapour density at T_cap.]
2. **bug: growing-crater wall** (`init.c`, `rkl.c:225–289`).
   - (a) RKL advances g_time at its sub-stages and calls Boundary() → wall_update(). Pushed content written to Vc is overwritten from Uc, so it is lost. RK2 stage 2 loses half.
   - (b) Cells released at the inner face re-enter holding cold ambient air.
   - (c) lip_analysis counts solid cells.
   - Estimate: 2–10% of near-rim Cu, σz −2 to −5%.
   - [Verified (a) and (c); fixed: geometry frozen per full step, set only at the end of LipSource; solid cells skipped in the budget. (b) is negligible in mass, ~1e-15 kg of air; noted.]
3. **bug: target cap applied after the inner loop** (`model.py:242–295`; `lip_glue.c:452`).
   - Peak axis ṁ is 7.0× the capped value (unshielded); the vapour mass over 0–150 ns is +111% unshielded and +15.8% at 20% transmission.
   - [Same as astra #5; fixed by evaluating the fluxes at min(T_s, T_cap). The record at n = 0 is cosmetic.]
4. **physics: NEC lacks z ≥ 2 line spectra and is non-monotone in T** (`props.py:30, 72–102`).
   - At ρ = 0.1 the NEC peaks at 2.43e12 near 22.9 kK and falls ×4.9 to 39.7 kK. Air also falls ×2.85 between 45.6 and 79.3 kK.
   - The f-b term uses unlowered χ.
   - [Same as commander #1.] The reviewer suggests a caveat only, citing T059 as the bound. The commander disagrees; see review_1206.
5. **bug (a): the target source table ends at 400 ns while PLUTO runs to 800 ns.** lip_src_get holds the 400 ns row, so T_s is frozen, the conduction exchange uses it, and Knight evaporation can stay on and block recondensation.
   - **physics (b):** no surface recession; constant L_v.
   - [Verified (a): v1rsxg `t_end_ns: 400` vs `tstop_ns: 800`. Axis T_s(400 ns) is 3389 / 2392 / 1741 K for transmission 1 / 0.3 / 0.1 (commander replay). Fixed: batch passes tstop to the target build.]
6. **bug: Y log-interpolation** (`forward.py:77`; also `lip_tables.c` for fields with zeros).
   - nQ_Cu0 is 2.9e-160× true at Y = 5e-4 and 0.548× at Y = 0.0055.
   - [Same as astra #6; imaging fixed (trace_linear). The hydro table path is open: fields with zeros fall back to linear interpolation in the C code.]
7. **bug, small:**
   - (a) wall conduction and recondensation use pre-radiation rhoe/T;
   - (b) p_Cu/r_c with r_c below the table floor is inflated up to 5000×;
   - (c) wall sources use j == JBEG rather than the first fluid cell (affects raised rims).
   - [(b) fixed. (a) and (c) noted: the effect on the adopted xg4 ring is small, because the floor inside the ring is at JBEG.]
8. **bug: imaging reads uservar T, which predates RKL conduction and diffusion.** [Fixed as the T_from_p option: the solver's EOS inverse on (ρ, p, Y).]
9. **numerics: the T060 Picard chain was seeded from T026 G0 it1** (different walls, grid, tables), so no self-consistent loop exists for T060. p_wall is not relaxed. [Same as astra #3; open: needs a same-configuration rerun.]
10. **bug: radial momentum on evaporation.** [Same as astra #4; fixed.]
11. **physics: hydrogenic Unsöld bf** without g_0/Q_z, Biberman ξ or threshold gaps. Inside the declared ×2.
12. **numerics/polish:**
    - the ion-sphere radius uses the heavy-particle density instead of the ion density;
    - g_top = 1 for top stages;
    - Debye–Hückel thermodynamic inconsistency (c² differs by <0.9%);
    - registry text says max(D_hs, D_pol) where the code has min.

    All <1%.
13. **numerics/polish:** extensive p tabulated with ρ clamping; the s == 2 (T > T_max) inversion is accepted silently; edge derivatives are halved. <0.5%.

## B. Checked and found correct
- Saha prefactor and molecular RRHO (symmetry numbers, D₀ reference, NO formation enthalpy);
- e(T) and p(T) monotone at all v1d nodes;
- Kramers and free–free prefactors;
- laser column closure;
- Knight relations (0.6691 / 0.3081 / 0.2062);
- Drude surface optics and the Voller–Swaminathan conservation;
- EOS inversion and RKL coupling;
- droplet heat flux;
- wall-face fluxes;
- formal solution.

## C. Plan (reviewer)
1. Cloud-only fixes now: #6, #8, the doc typos.
2. One pre-registered bug-fix bundle on the workstation (~4–5 h): #1, #2, #3, #5a, #6, #7, #8, #10, plus a self-consistent Picard for xg4/xc4/x4 in parallel.
3. Caveat only: #4, #5b, #11.
