# Supplementary model parameters

Checked indicates comparison with the original source. Adopted ranges describe input choices. They do not quantify experimental uncertainty. See the copper data comparison for partial checks.

## Physical constants

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `k_B` | 1.380649e-23 | J/K | 0 | CODATA 2018 (exact) | plume, camera | yes |
| `h` | 6.62607015e-34 | J s | 0 | CODATA 2018 (exact) | plume, camera | yes |
| `c` | 299792458.0 | m/s | 0 | CODATA 2018 (exact) | plume, camera | yes |
| `e` | 1.602176634e-19 | C | 0 | CODATA 2018 (exact) | plume, camera | yes |
| `m_e` | 9.1093837015e-31 | kg | 3e-10 | CODATA 2018 | plume, camera | yes |
| `amu` | 1.6605390666e-27 | kg | 3e-10 | CODATA 2018 | plume, camera | yes |
| `eps0` | 8.8541878128e-12 | F/m | 1.5e-10 | CODATA 2018 | plume, camera | yes |

## Atomic and molecular data

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `A_Cu` | 63.546 | g/mol | 0.003 | IUPAC standard atomic weight of Cu | plume, camera | partly, see note |
| `nist_asd_tables` | NIST atomic data | - | per-line accuracy codes in tables | NIST Atomic Spectra Database [@ASD], archived 15 November 2026. | plume, camera | yes |
| `atomic_weights_air` | {'N': 14.007, 'O': 15.999, 'Ar': 39.948} | g/mol | 0.001 | IUPAC/CIAAW standard atomic weights (conventional values) | plume, camera | partly, see note |
| `mol_N2` | {'D0_eV': 9.7594, 'we_cm': 2358.57, 'Be_cm': 1.99824, 'sigma': 2, 'elec': [[0.0, 1]]} | eV, cm-1 | D0 ±0.001 eV | Huber & Herzberg 1979 / NIST WebBook (N2 X1Sigma_g+; D0 = 941.64 kJ/mol) | plume, camera | partly, see note |
| `mol_O2` | {'D0_eV': 5.1156, 'we_cm': 1580.19, 'Be_cm': 1.44563, 'sigma': 2, 'elec': [[0.0, 3], [0.98169, 2], [1.63597, 1]]} | eV, cm-1 | D0 ±0.001 eV | Huber & Herzberg 1979 / NIST WebBook (O2 X3Sigma_g-, a1Delta_g, b1Sigma_g+) | plume, camera | partly, see note |
| `mol_NO` | {'D0_eV': 6.4968, 'we_cm': 1904.2, 'Be_cm': 1.67195, 'sigma': 1, 'elec': [[0.0, 2], [0.014856, 2]]} | eV, cm-1 | D0 ±0.002 eV | Huber & Herzberg 1979 / NIST WebBook (NO X2Pi_1/2, X2Pi_3/2 at 119.82 cm-1) | plume, camera | partly, see note |
| `watson_exponent` | 0.38 | 1 | 0.375-0.38 (Thek-Stiel variants) | Watson, Ind. Eng. Chem. 35, 398 (1943): L_v(T) = L_v(T_b) [(1 - T/T_c)/(1 - T_b/T_c)]^0.38 | plume | yes |
| `cu_spatter_speed_high` | 344.0 | m/s | edge-height speed, no per-droplet distribution | Reported edge rise speed before 500 ns [@DATA]. Used as the droplet launch speed. | plume | yes |
| `rp_drop_over_jet` | 1.89 | - | inviscid; satellite drops ignored | Rayleigh (1878) capillary instability of a liquid cylinder: fastest-growing wavelength 9.02 r_j, one drop per wavelength -> drop diameter 1.89 x jet diameter | plume | yes |
| `stark_cu1_lines` | {'wl_nm': [510.554, 515.324, 521.82], 'w_fwhm_pm': [17.0, 152.0, 180.0], 'ne_ref_m3': 1e+23} | pm FWHM at ne_ref | ±0.7 / ±9 / ±30 pm (4% / 6% / 17%); T dependence not given (used at 9-25 kK: extrapolation, sensitivity); no ion-broadening parameter; hyperfine structure affects 510.55 nm | Measured full widths scaled to 10²³ electrons m⁻³ [@HFS]. The measurement temperatures span 5800–7700 K. | camera | yes |

## Material and transport properties

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `air_mole_fractions` | {'N2': 0.78084, 'O2': 0.20946, 'Ar': 0.00934} | mole fraction (dry air, CO2 and trace gases neglected; renormalised in code) | 1e-4 | US Standard Atmosphere 1976, dry-air composition | plume, camera | partly, see note |
| `cu_T_melt` | 1357.77 | K | 0.1 | ITS-90 fixed point (Cu freezing point) | plume, liquid | yes |
| `cu_T_boil` | 2835.0 | K | 10 | CRC Handbook of Chemistry and Physics (normal boiling point) | plume | partly, see note |
| `cu_L_melt` | 205000.0 | J/kg | ±3% | CRC Handbook (13.26 kJ/mol) | plume | partly, see note |
| `cu_L_vap` | 4730000.0 | J/kg | ±3% | CRC Handbook (300.4 kJ/mol at T_boil) | plume | partly, see note |
| `cu_rho_solid` | 8960.0 | kg/m3 | ±0.5% | CRC Handbook (293 K) | plume | partly, see note |
| `cu_rho_liquid` | 8000.0 | kg/m3 | ±2% | Mills, Recommended values of thermophysical properties for selected commercial alloys (2002), Cu at T_m (≈7990) | plume, liquid | partly, see note |
| `cu_surface_tension_liquid` | 1.3 | N/m | about 5% at T_m; falls with T (~ -0.2 mN/m/K) | liquid Cu near T_m, recommended ~1.30 N/m (Mills & Su, Int. Mater. Rev. 51 (2006) 329; levitation data of Brillo & Egry 1.29-1.35) | liquid | partly, see note |
| `cu_cp_solid` | {'T': [300, 600, 900, 1200, 1357], 'cp': [385, 407, 427, 451, 470]} | J/(kg K) | Adopted curve. Deviation near melting about 10% | Approximate piecewise-linear curve. The tabulated repeat replaces the heat capacities, resistivity and room-temperature absorptivity. | plume | partly, see note |
| `cu_cp_liquid` | 495.0 | J/(kg K) | Adopted constant | Main calculation, 495 J kg⁻¹ K⁻¹. Tabulated repeat, 516.9 J kg⁻¹ K⁻¹ from JANAF (32.844 J mol⁻¹ K⁻¹). | plume | partly, see note |
| `cu_k_solid` | {'T': [300, 600, 900, 1200, 1357], 'k': [398, 379, 360, 341, 330]} | W/(m K) | ±5% | Ho, Powell & Liley, J. Phys. Chem. Ref. Data 1 (1972) recommended values | plume | partly, see note |
| `cu_k_liquid` | {'T': [1357, 2000, 3000], 'k': [165, 180, 200]} | W/(m K) | ±15% | Mills 2002 / Wiedemann–Franz from Matula 1979 resistivity | plume | partly, see note |
| `cu_resistivity` | {'T': [293, 600, 900, 1200, 1357, 1357.01, 2000], 'rho_e': [1.68e-08, 3.9e-08, 6e-08, 8.4e-08, 9.9e-08, 2.1e-07, 2.67e-07]} | ohm m | Adopted ranges ±5% solid and ±10% liquid | Approximate inputs for the main calculation. The copper data comparison gives the alternative table and interpolation. | plume | partly, see note |
| `cu_A1064_RT` | 0.021 | 1 | Adopted range 0.015–0.05 | Adopted value 0.021 at 1064 nm. The tabulated repeat uses 0.0274. | plume | partly, see note |
| `cu_free_electron_density` | 8.47e+28 | m-3 | ±2% | Kittel, Introduction to Solid State Physics (1 conduction electron per atom) | plume | yes |
| `cu_T_crit` | 7800.0 | K | Adopted temperature | Literature estimates span 5100–8900 K [@Scale]. The adopted temperature was held fixed. | plume | partly, see note |
| `cu_removal_efficiency` | 2e-12 | m3/J | order of magnitude: wavelength, pulse length and spot differ from this experiment; used only as the upper bound of the v1j droplet test | Semerok et al., SPIE 4423 (2001) p.155: Cu ablation efficiency 2000 um^3/mJ, 532 nm, 6 ns, single shot (DATA_NOTES) | plume | no |
| `sigma_en_Cu` | 1e-19 | m2 | [3e-20, 3e-19] | electron momentum-transfer cross-section of Cu atoms, order of magnitude (to be checked; e.g. Itikawa compilations) | plume | no |
| `sigma_en_air` | 1e-19 | m2 | [5e-20, 2e-19] | electron momentum-transfer cross-section of N2/O2/N/O at ~1 eV, order of magnitude (Itikawa, J. Phys. Chem. Ref. Data 35 (2006) for N2) | plume | no |
| `polarizability` | {'Cu': 6.89e-30, 'N2': 1.74e-30, 'O2': 1.58e-30, 'NO': 1.7e-30, 'N': 1.1e-30, 'O': 8e-31, 'Ar': 1.64e-30} | m3 | ±15% | static dipole polarizability volumes (CRC Handbook 'Atomic and molecular polarizabilities'; Cu: Schwerdtfeger & Nagle 2018 table, 46.5 a.u.) | plume | partly, see note |
| `hs_diameter` | {'Cu': 2.6e-10, 'N2': 3.7e-10, 'O2': 3.5e-10, 'NO': 3.5e-10, 'N': 3e-10, 'O': 2.9e-10, 'Ar': 3.4e-10} | m | ±15% | Hard-sphere / Lennard-Jones sigma values (Hirschfelder, Curtiss & Bird 1954 tables; Cu: metallic diameter estimate) | plume | no |

## Conditions stated in the experimental paper

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `E_pulse_high` | 0.0004 | J | unknown | SI Table 1 (high fluence) | plume | yes |
| `wavelength_laser` | 1.064e-06 | m | 0 | SI Table 1 | plume | yes |
| `gate_width` | 1e-08 | s | 0 | SI S2: intensifier gating time minimum 10 ns used for plume images | camera | yes |
| `NA_objective` | 0.4 | 1 | 0 | SI S2: MY20X-824 M Plan Apo NIR 20x, NA 0.4 | camera | yes |
| `threshold_paper` | 27.0 | gray | 0 | SI S2 step 1 (luminance threshold 27) | camera | yes |

## Independent measurements

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `um_per_px_S4` | 10.72 | um/px | 0.15 | 400 um scale bar on SI p.6 measured to sub-pixel (DATA_NOTES) | camera | yes |

## Declared choice of closure

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `phase_explosion_v2_model` | At the pressure-dependent limit Tₗ solve J[Lᵂ + (J/ρ⋆)²/2] = qₑₓ for J ≥ 0. Cap J at ρ⋆√(5RTₗ/3). Set J to zero when the preceding mean pressure reaches p⋆(0.999T꜀). Retain unused enthalpy. The gas records local exceedances without rejecting the source. | - | Assumed vapor release | Implemented target and gas rules in Sec. 1.2 of the supplementary methods. | plume | no |
| `f_Tcap` | 0.9 | 1 | Lower limit | Minimum release temperature as a fraction of the adopted critical temperature. The upper limit is 0.999. | plume | yes |
| `knight_M1` | {'Tv_over_Ts': 0.669, 'rhov_over_rhos': 0.308} | 1 | model form | Knight, AIAA J. 17, 519 (1979), sonic (M=1) Knudsen layer for monatomic vapour (gamma=5/3) | plume | partly, see note |
| `gaunt_ff` | 1.0 | 1 | [1.0, 1.5] | Kramers approximation (Zel'dovich & Raizer, Physics of Shock Waves, ch. V); thermally averaged Gaunt factor ~1-1.5 in this regime | plume, camera | yes |
| `unsold_bf` | kappa_ff+bf = K n_e n_i (exp(h nu/kT) - 1) | - | factor ~2 (model form) | Kramers-Unsold quasi-hydrogenic photoionisation of excited levels (Zel'dovich & Raizer ch. V; Raizer, Laser-Induced Discharge Phenomena) | plume, camera | yes |
| `droplet_size_model` | The launch radius is half the adopted drop-to-jet diameter ratio times the mean melt depth. | - | Assumed relation between rim diameter and melt depth | The droplet inputs are prescribed. Table S1 distinguishes original and rebuilt inputs. | plume | no |
| `droplet_heat_model` | The model places free-molecular and continuum heat transfer resistances in series. Droplets at the boiling temperature evaporate by heat transfer from the gas. | - | Unit accommodation assumed | Ballistic flight at the reported edge speed [@DATA]. Drag and radiative heating are omitted. | plume | no |
| `cu_condensation_coeff` | 1.0 | - | Unmeasured for this surface | We assumed unity, the kinetic upper limit. | plume | no |
| `recondensation_model` | Hertz–Knudsen net inward copper flux at wall cells without a vapor source. At most half the cell copper is removed per step. | - | Unit condensation coefficient assumed | The gas loses energy with returning copper. The target receives no recondensation heat. | plume | no |
| `fb_over_ff` | P_fb = P_ff * chi_z / kT (hydrogenic recombination continuum, all levels) | - | factor ~2 | Zel'dovich & Raizer ch. V (integrated Kramers-Unsold continuum) | plume | yes |
| `kappa_e_model` | kappa_e = 3.16 n_e k^2 T / (m_e (nu_ei + nu_en)); nu_ei NRL formulary, lnLambda NRL (T_e < 10 eV), floor 2 | - | factor ~1.5 (partially ionised Lorentz-gas transition) | Braginskii (1965) Z=1 coefficient 3.16; NRL Plasma Formulary (2019) collision rate and Coulomb logarithm | plume | no |
| `kappa_h_model` | kappa_h = (75/64) k_B / d^2 * sqrt(k_B T / (pi m)) per species (hard spheres), mole-fraction mixing | - | factor ~1.5 (no reactive conductivity, no Lennard-Jones collision integrals) | Chapman & Cowling, first Chapman-Enskog approximation for hard spheres | plume | no |
| `diff_cuair_model` | J_Cu = -rho D grad(Y); D = 3/(8 n d12^2) sqrt(kT/(2 pi mu)), Cu (atoms+ions) vs air (mole-fraction mean), d12=(d_Cu+d_air)/2; energy flux (h_Cu - h_air) J_Cu with h_Cu - h_air = dh/dY at fixed p,T | - | factor ~2-3 (ions as hard spheres: no polarisation cross-section or ambipolar field; no thermal diffusion) | Chapman & Cowling, first Chapman-Enskog approximation for hard spheres (binary); Hirschfelder, Curtiss & Bird 1954 for the interdiffusion enthalpy flux | plume | no |
| `diff_cuair_limiter` | J = J_Fick / (1 + /J_Fick/ / J_max), J_max = rho Y v_th / 4 on the upwind side, v_th = sqrt(8 k T / (pi m_Cu)) | - | form of the interpolation between Fick and free streaming (factor ~2 in the transition, Kn ~ 1) | one-way Maxwellian (free-streaming) flux bound; harmonic flux limiting as in saturated conduction (Cowie & McKee 1977 form, no free coefficient) | plume | no |
| `diff_cuair_model_v2` | 1/D = sum_ij x_i x_j / D_ij over Cu species i (all stages) and air species j; neutral-neutral hard sphere (diff_cuair_model); ion-neutral max(hard sphere, polarisation: D = kT/(mu n 1.105 k_L), k_L = 2 pi sqrt(alpha e^2 z^2/(4 pi eps0 mu))); ion-ion Coulomb, first Chapman-Enskog: D = 3 (4 pi eps0)^2 (kT)^(5/2) / (4 sqrt(2 pi mu) n Z_i^2 Z_j^2 e^4 lnLambda), lnLambda as kappa_e_model | - | factor ~2 (no ambipolar field, no thermal diffusion, Blanc-type mixture rule) | Chapman & Cowling; Langevin polarisation (McDaniel & Mason 1973, momentum-transfer factor 1.105); Spitzer/NRL Coulomb collisions | plume | no |
| `tau_fwhm` | 6e-08 | s | Pulse shape and width convention assumed | Chen et al. [@DATA], supplementary Table 1 gives a duration of 60 ns. We assume a Gaussian of this full width at half maximum. | plume | yes |
| `D_beam_high` | 2.2e-05 | m | Radius or diameter ambiguous | Chen et al. [@DATA], supplementary Table 1 labels 22 µm as a beam waist radius. We use a 1/e² diameter to recover 105 J cm⁻² from 400 µJ divided by the nominal disk area. | plume | yes |
| `p_ambient` | 101325.0 | Pa | ±2% | Paper: ablation in air; standard atmosphere assumed | plume, liquid | yes |
| `T_ambient` | 293.15 | K | ±5 K | Room temperature assumed | plume | yes |
| `t0_convention` | Solver time starts at 10% of peak on the rising edge. The simulated gate opens at the labeled experimental delay plus 28 ns. | - | Timing convention | See supplementary methods and Table S2. | plume, camera | yes |
| `pulse_shape_baseline` | gaussian | - | scenario | Assumed temporal profile for the reported duration [@DATA]. | plume | yes |
| `filter_scenarios_nm` | {'a': [515, 5], 'b': [510, 12], 'c': [500, 20]} | nm [centre, half-width] | scenario | The main rectangular band has center 510 nm and half width 12 nm. The other bands are sensitivity settings. | camera | yes |
| `defocus_um_scenarios` | {'baseline': 250, 'low': 0, 'high': 500} | um | scenario | The main calculation uses 500 µm defocus selected using 0, 20 and 30 ns. | camera | yes |

## Calibration choices

| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |
|---|---|---|---|---|---|---|
| `t0_offset_shock` | 28.0 | ns | Sensitivity tested at integer offsets of 0–40 ns | Fitted to the same shock measurements using two earlier trajectories. Add to the experimental delay to sample solver time. Held fixed throughout. | camera | no |
| `t_ref_norm` | 3e-07 | s | Chosen reference | Each calculation has its own gain at 300 ns. Recovered experimental levels there are below 250. | plume, camera | yes |

## Liquid model

Material constants in the liquid calculation.

| Property | Value | Unit |
|---|---|---|
| Copper density | 8000 | kg/m³ |
| Copper dynamic viscosity | 4 × 10⁻³ | Pa·s |
| Copper–gas interfacial tension | 1.30 | N/m |
| Gas density | 1 | kg/m³ |
| Gas dynamic viscosity | 1 × 10⁻⁴ | Pa·s |
