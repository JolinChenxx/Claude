# Review brief 2026-12-06: code and derivation audit of the adopted S4 model

**Project:** reproduce, by simulation, Fig. S4 (SI) of Chen et al., *Laser Photonics Rev.* 2025, 19, 2400388. The figure shows band-b (510 ± 12 nm) side-view emission of the Cu plume from 1064 nm ns-laser ablation of Cu in 1 atm air, at high fluence (0.4 mJ, 60 ns FWHM, 22 µm spot). Repository: GitHub `JolinChenxx/Claude`, branch `ws`.

**Status:** the comparison work is finished and paused. The final report is `docs/final_report_S4.md`; the last review is `docs/review_1205.md`. The user now asks for something different from earlier reviews: **a line-by-line audit of the code and of the mathematical and physical derivations behind the current best model.** The goal is to find anything unphysical, inconsistent, wrong in units or limits, numerically fragile, or simply incomplete, and to polish the model into a finished, defensible state.

**Rules that bind any fix:**
- No tuning to the comparison data; physics only.
- Every change that alters results needs a PREREG entry before results are seen (`docs/PREREG_v0.md`).
- Low fluence is reference only.
- Bugs are different: a coding error, a wrong unit, or a formula that departs from its cited source is fixed regardless of the direction it moves the result. The fix is still declared before the rerun.

## 1. The adopted model (T060 `high_xg4_G0wr`, convergence member T061 `G0wrr`)
- **Case:** `configs/cases/v1rsxg_high.yaml`. **Tables:** `configs/tables/v1d.yaml`. **Batch:** `configs/batches/T060.yaml`. **Imaging:** `configs/imaging/v2_rim.yaml`. **Parameters:** `data/params/registry.yaml`, the only source of numbers.
- **Governing equations:** `docs/PLAN.md` §3.7, the v1 form. The case and table headers say which upgrades are on.

| Block | What it does | Main files |
|---|---|---|
| EOS | LTE Saha–Boltzmann for Cu I–IX, N, O, Ar and ions; N₂/O₂/NO molecules (RRHO plus electronic states); Debye–Hückel lowering; tables in (ρ, T, Y_Cu) | `src/lipsim/eos/{saha,mixture,thermo,nist_io}.py`, `src/lipsim/tables/build.py`, `pluto/lip/{lip_tables,thermal_eos,internal_energy,pvte_law}.c` |
| Opacity, emission | 1064 nm absorption: e–i and e–neutral inverse bremsstrahlung, excited-state photo-ionisation, stimulated-emission correction. Net emission coefficient (optically thin, `nec: thin`). Band spectra 480–540 nm. | `src/lipsim/optics/props.py` |
| Transport | Electron and heavy-particle conductivity (no reactive part). Binary Cu–air diffusion with its enthalpy flux. RKL super-time-stepping. | `src/lipsim/transport/{kappa,diffusion}.py`, `pluto/lip/{tc_flux,tc_rhs,tc_kappa,rkl,parabolic_update}.c` |
| Laser, sources | Per radial column, ray marching down and the reflected ray back up. Q_las, Q_rad, evaporation and recondensation source terms in the first fluid cell. Budgets. | `pluto/lip/{lip_glue,lip_physics,split_source,init}.c` |
| Target | 1D enthalpy conduction per ring; A(T); Knight Knudsen layer with back-pressure; Hertz–Knudsen recondensation; surface-temperature cap at 0.9 T_c; droplets; growing-crater geometry from the melt history. One-way coupling through Picard iterations it0→it2 (transmission and wall pressure fed back). | `src/lipsim/target/{model,build}.py`, `src/lipsim/batch.py` |
| Walls | Crater as conservative internal boundary: mirror states, zero conduction and diffusion flux on wall faces | `pluto/lip/{plm_states,fluid_interface_boundary,tc_flux}.c`, `pluto/overrides/README.md` |
| Forward imaging | Axisymmetric field → side-view line-of-sight transfer with self-absorption, Voigt/Stark lines, rim shield, 10 ns gate, defocus disk R = 218 µm, gain, 8-bit | `src/lipsim/image/{forward,run,camera}.py` |
| Metrics | Shared by experimental and synthetic frames | `src/lipsim/pipeline/{metrics,expframes}.py` |

**Tests and verification:** `tests/`, `pluto/tests/`, `verify/`, and `docs/STATE.md`, which records earlier verification results.

**Known, declared limitations (do not re-report them as findings unless you think the declared treatment is wrong):**
- single-temperature LTE;
- optically thin NEC for the hydro radiation loss;
- no reactive conductivity;
- one-way target coupling via Picard;
- surface-temperature cap at 0.9 T_c;
- 2D axisymmetric geometry;
- no melt-pool flow.

## 2. What to check
1. **Derivations:** whether each implemented formula matches its physics and its cited source, including factors of 2, 4π, g-factors, ħ vs h, cgs vs SI, per-unit-frequency vs per-unit-wavelength, and the sign of the stimulated-emission and back-pressure terms. Check the limits too: thin vs thick, T → 0, fully ionised, Y → 0 or 1.
2. **Consistency between blocks:**
   - the EOS internal energy vs the energy that the sources deposit;
   - the opacity and emission used in the hydro vs those used in the imaging;
   - Kirchhoff and detailed balance (emission vs absorption at the same T);
   - partition functions and lowering used identically everywhere;
   - table interpolation and clipping at the table edges (ρ, T, Y). Clipping at the table edges was found to matter once already (E6).
3. **Conservation and coupling:**
   - mass, energy and Cu-tracer conservation through the sources, the walls and the open boundaries;
   - the Picard fixed point and its under-relaxation;
   - the clock and timing of the source terms;
   - operator-splitting order.
4. **Numerics:**
   - CFL and source-term stiffness;
   - RKL stage counts with the table c_v;
   - positivity and floors;
   - axis treatment (r = 0) in both the hydro and the Abel/line-of-sight integration;
   - resolution of the evaporation layer and of the shock.
5. **Forward imaging and metrics:**
   - radiative transfer along the chord (exact formal solution vs approximation);
   - the units of emission (per sr, per nm);
   - the order of the operations: gate integration, then blur, then gain, then 8-bit clipping;
   - the rim shield;
   - whether metric code is truly identical for experiment and model.
6. **Anything incomplete or missing** that a referee would expect for this regime, ranked by its likely effect on the S4 metrics (σz, σx, L(t), the detached core).

## 3. Output (English; your final reply; about 1.5–3 pages)
- **A. Findings table**, most severe first. Each row has:
  - `file:line`;
  - what is wrong, with the correct form and a reference;
  - severity: **bug** (wrong as coded), **physics** (defensible but inconsistent or incomplete), or **numerics/polish**;
  - estimated direction and size of the effect on S4 metrics. Say how you estimated it.
  - fix cost: cloud-only, re-table, or hydro rerun on the 76-core workstation; with a time estimate.
- **B. Items you checked and found correct.** Brief, so that we know what was covered.
- **C. Recommended polishing plan:** which fixes to bundle into one pre-registered rerun (if any), and which only need a note in the report.

If you verify a number by running code, say how. Be critical; do not just agree with the code comments or the docs. Do not commit or push anything.
