# SI table: model parameters

Written by `scripts/paper_param_table.py` from `data/params/registry.yaml`; do not edit by hand. "Checked": compared with the original source. Entries marked no are open and are not to be printed as checked.

## Physical constants

| Name | Value | Unit | Uncertainty | Source | Checked |
|---|---|---|---|---|---|
| `k_B` | 1.380649e-23 | J/K | 0 | CODATA 2018 (exact) | yes |
| `h` | 6.62607015e-34 | J s | 0 | CODATA 2018 (exact) | yes |
| `c` | 299792458.0 | m/s | 0 | CODATA 2018 (exact) | yes |
| `e` | 1.602176634e-19 | C | 0 | CODATA 2018 (exact) | yes |
| `m_e` | 9.1093837015e-31 | kg | 3e-10 | CODATA 2018 | yes |
| `amu` | 1.6605390666e-27 | kg | 3e-10 | CODATA 2018 | yes |
| `eps0` | 8.8541878128e-12 | F/m | 1.5e-10 | CODATA 2018 | yes |
| `sigma_SB` | 5.670374419e-08 | W/(m2 K4) | 0 | CODATA 2018 (derived from exact constants) | yes |

## Atomic and molecular data

| Name | Value | Unit | Uncertainty | Source | Checked |
|---|---|---|---|---|---|
| `A_Cu` | 63.546 | g/mol | 0.003 | IUPAC standard atomic weight of Cu | no |
| `IP_Cu_I` | 7.72638 | eV | 1e-05 | NIST ASD ionization energies, Cu I | yes |
| `IP_Cu_II` | 20.29239 | eV | 0.0001 | NIST ASD ionization energies, Cu II | yes |
| `IP_Cu_III` | 36.841 | eV | 0.01 | NIST ASD ionization energies, Cu III | yes |
| `IP_Cu_IV` | 57.38 | eV | 0.1 | NIST ASD ionization energies, Cu IV | yes |
| `nist_asd_tables` | data/atomic/nist/manifest.json | - | per-line accuracy codes in tables | NIST Atomic Spectra Database (physics.nist.gov/asd), retrieved 2026-11-15 by T007 | yes |
| `atomic_weights_air` | {'N': 14.007, 'O': 15.999, 'Ar': 39.948} | g/mol | 0.001 | IUPAC/CIAAW standard atomic weights (conventional values) | no |
| `mol_N2` | {'D0_eV': 9.7594, 'we_cm': 2358.57, 'Be_cm': 1.99824, 'sigma': 2, 'elec': [[0.0, 1]]} | eV, cm-1 | D0 ±0.001 eV | Huber & Herzberg 1979 / NIST WebBook (N2 X1Sigma_g+; D0 = 941.64 kJ/mol) | no |
| `mol_O2` | {'D0_eV': 5.1156, 'we_cm': 1580.19, 'Be_cm': 1.44563, 'sigma': 2, 'elec': [[0.0, 3], [0.98169, 2], [1.63597, 1]]} | eV, cm-1 | D0 ±0.001 eV | Huber & Herzberg 1979 / NIST WebBook (O2 X3Sigma_g-, a1Delta_g, b1Sigma_g+) | no |
| `mol_NO` | {'D0_eV': 6.4968, 'we_cm': 1904.2, 'Be_cm': 1.67195, 'sigma': 1, 'elec': [[0.0, 2], [0.014856, 2]]} | eV, cm-1 | D0 ±0.002 eV | Huber & Herzberg 1979 / NIST WebBook (NO X2Pi_1/2, X2Pi_3/2 at 119.82 cm-1) | no |
| `watson_exponent` | 0.38 | 1 | 0.375-0.38 (Thek-Stiel variants) | Watson, Ind. Eng. Chem. 35, 398 (1943): L_v(T) = L_v(T_b) [(1 - T/T_c)/(1 - T_b/T_c)]^0.38 | yes |
| `lotz_a_cu` | 4.5e-18 | m2 eV2 | factor ~1.5 near threshold (Lotz) | Lotz, Z. Phys. 206, 205 (1967) / 216, 241 (1968): semi-empirical a = 4.5e-14 cm^2 eV^2 for outer s/p shells; Cu 4s, q = 1, P = IP_Cu_I. Maxwellian rate closed form a q/P sqrt(8/(pi m_e kT)) E1(P/kT) | yes |
| `cu_spatter_speed_high` | 344.0 | m/s | edge-height speed, no per-droplet distribution | Chen et al. LPR 2025 main p.5 l.97-103 and SI p.13 l.11-12 (data/exp/paper/droplets_notes.md): rise speed of the molten-copper spatter top, pump-probe shadowgraphy (independent of the plume images), high fluence; height stable after 500 ns | yes |
| `cu_spatter_speed_low` | 190.0 | m/s | approximately; edge-height speed | Chen et al. LPR 2025 main p.5 l.17-18 and l.97-99: rise speed of the molten-copper spatter top, low fluence, pump-probe shadowgraphy | yes |
| `cu_spatter_plateau_high` | 5e-07 | s | approximately | Chen et al. LPR 2025 main p.5 l.102-103: spatter height stable after 500 ns (high fluence) | yes |
| `rp_drop_over_jet` | 1.89 | - | inviscid; satellite drops ignored | Rayleigh (1878) capillary instability of a liquid cylinder: fastest-growing wavelength 9.02 r_j, one drop per wavelength -> drop diameter 1.89 x jet diameter | yes |
| `stark_cu1_lines` | {'wl_nm': [510.554, 515.324, 521.82], 'w_fwhm_pm': [17.0, 152.0, 180.0], 'ne_ref_m3': 1e+23} | pm FWHM at ne_ref | ±0.7 / ±9 / ±30 pm (4% / 6% / 17%); T dependence not given (used at 9-25 kK: extrapolation, sensitivity); no ion-broadening parameter; hyperfine structure affects 510.55 nm | Popov et al. 2019 (arXiv:1907.02920), Sect. 3.3 / Fig. 6: experimental FWHM (2w_e) scaled to N_e = 1e17 cm^-3 at a mean T of 6850 K (measured 5800-7700 K, 5e16-2.9e17 cm^-3); verified from the paper in T017a (docs/DATA_NOTES.md) | yes |

## Material and transport properties

| Name | Value | Unit | Uncertainty | Source | Checked |
|---|---|---|---|---|---|
| `air_mole_fractions` | {'N2': 0.78084, 'O2': 0.20946, 'Ar': 0.00934} | mole fraction (dry air, CO2 and trace gases neglected; renormalised in code) | 1e-4 | US Standard Atmosphere 1976, dry-air composition | no |
| `cu_T_melt` | 1357.77 | K | 0.1 | ITS-90 fixed point (Cu freezing point) | yes |
| `cu_T_boil` | 2835.0 | K | 10 | CRC Handbook of Chemistry and Physics (normal boiling point) | no |
| `cu_L_melt` | 205000.0 | J/kg | ±3% | CRC Handbook (13.26 kJ/mol) | no |
| `cu_L_vap` | 4730000.0 | J/kg | ±3% | CRC Handbook (300.4 kJ/mol at T_boil) | no |
| `cu_rho_solid` | 8960.0 | kg/m3 | ±0.5% | CRC Handbook (293 K) | no |
| `cu_rho_liquid` | 8000.0 | kg/m3 | ±2% | Mills, Recommended values of thermophysical properties for selected commercial alloys (2002), Cu at T_m (≈7990) | no |
| `cu_surface_tension_liquid` | 1.3 | N/m | about 5% at T_m; falls with T (~ -0.2 mN/m/K) | liquid Cu near T_m, recommended ~1.30 N/m (Mills & Su, Int. Mater. Rev. 51 (2006) 329; levitation data of Brillo & Egry 1.29-1.35) | no |
| `cu_cp_solid` | {'T': [300, 600, 900, 1200, 1357], 'cp': [385, 407, 427, 451, 470]} | J/(kg K) | ±3% | NIST-JANAF / Mills 2002 (piecewise-linear table) | no |
| `cu_cp_liquid` | 495.0 | J/(kg K) | ±5% | NIST-JANAF (32.8 J/mol/K) | no |
| `cu_k_solid` | {'T': [300, 600, 900, 1200, 1357], 'k': [398, 379, 360, 341, 330]} | W/(m K) | ±5% | Ho, Powell & Liley, J. Phys. Chem. Ref. Data 1 (1972) recommended values | no |
| `cu_k_liquid` | {'T': [1357, 2000, 3000], 'k': [165, 180, 200]} | W/(m K) | ±15% | Mills 2002 / Wiedemann–Franz from Matula 1979 resistivity | no |
| `cu_resistivity` | {'T': [293, 600, 900, 1200, 1357, 1357.01, 2000], 'rho_e': [1.68e-08, 3.9e-08, 6e-08, 8.4e-08, 9.9e-08, 2.1e-07, 2.67e-07]} | ohm m | ±5% solid, ±10% liquid | Matula, J. Phys. Chem. Ref. Data 8, 1147 (1979) recommended values (liquid extrapolated linearly) | no |
| `cu_A1064_RT` | 0.021 | 1 | [0.015, 0.05] | Normal-incidence absorptance from Cu optical constants at 1064 nm (Johnson & Christy 1972: n≈0.27, k≈7.0) | no |
| `cu_free_electron_density` | 8.47e+28 | m-3 | ±2% | Kittel, Introduction to Solid State Physics (1 conduction electron per atom) | yes |
| `cu_T_crit` | 7800.0 | K | [5000, 8500] | Estimated critical temperature of Cu (literature estimates 5000–8500 K; e.g. Hess 1998) | no |
| `cu_removal_efficiency` | 2e-12 | m3/J | order of magnitude: wavelength, pulse length and spot differ from this experiment; used only as the upper bound of the v1j droplet test | Semerok et al., SPIE 4423 (2001) p.155: Cu ablation efficiency 2000 um^3/mJ, 532 nm, 6 ns, single shot (DATA_NOTES) | no |
| `sigma_en_Cu` | 1e-19 | m2 | [3e-20, 3e-19] | electron momentum-transfer cross-section of Cu atoms, order of magnitude (to be checked; e.g. Itikawa compilations) | no |
| `sigma_en_air` | 1e-19 | m2 | [5e-20, 2e-19] | electron momentum-transfer cross-section of N2/O2/N/O at ~1 eV, order of magnitude (Itikawa, J. Phys. Chem. Ref. Data 35 (2006) for N2) | no |
| `polarizability` | {'Cu': 6.89e-30, 'N2': 1.74e-30, 'O2': 1.58e-30, 'NO': 1.7e-30, 'N': 1.1e-30, 'O': 8e-31, 'Ar': 1.64e-30} | m3 | ±15% | static dipole polarizability volumes (CRC Handbook 'Atomic and molecular polarizabilities'; Cu: Schwerdtfeger & Nagle 2018 table, 46.5 a.u.) | no |
| `hs_diameter` | {'Cu': 2.6e-10, 'N2': 3.7e-10, 'O2': 3.5e-10, 'NO': 3.5e-10, 'N': 3e-10, 'O': 2.9e-10, 'Ar': 3.4e-10} | m | ±15% | Hard-sphere / Lennard-Jones sigma values (Hirschfelder, Curtiss & Bird 1954 tables; Cu: metallic diameter estimate) | no |

## Conditions stated in the experimental paper

| Name | Value | Unit | Uncertainty | Source | Checked |
|---|---|---|---|---|---|
| `cu_condensation_coeff` | 1.0 | - | 0.1-1 reported for contaminated surfaces; 1 declared (upper bound) | Marek & Straub, Int. J. Heat Mass Transfer 44 (2001) 39: evaporation/condensation coefficients of liquid metals measured close to 1 (clean surfaces); kinetic-theory upper bound | no |
| `E_pulse_high` | 0.0004 | J | unknown | SI Table 1 (high fluence) | yes |
| `E_pulse_low` | 0.00032 | J | unknown | SI Table 1 (low fluence) | yes |
| `tau_fwhm` | 6e-08 | s | unknown | SI Table 1, pulse duration 60 ns (FWHM assumed, see QUESTIONS B5) | yes |
| `wavelength_laser` | 1.064e-06 | m | 0 | SI Table 1 | yes |
| `D_beam_high` | 2.2e-05 | m | unknown | SI Table 1 'beam waist radius' corrected to DIAMETER by the author (DECISIONS 2026-11-12); 1/e2 definition assumed (QUESTIONS B6) | yes |
| `D_beam_low` | 3.1e-05 | m | unknown | as D_beam_high (low fluence) | yes |
| `gate_width` | 1e-08 | s | 0 | SI S2: intensifier gating time minimum 10 ns used for plume images | yes |
| `NA_objective` | 0.4 | 1 | 0 | SI S2: MY20X-824 M Plan Apo NIR 20x, NA 0.4 | yes |
| `threshold_paper` | 27.0 | gray | 0 | SI S2 step 1 (luminance threshold 27) | yes |
| `target_purity` | 0.9999 | 1 | 0 | Main text Experimental Section: C1100, 99.99% Cu | yes |

## Independent measurements

| Name | Value | Unit | Uncertainty | Source | Checked |
|---|---|---|---|---|---|
| `um_per_px_S4` | 10.72 | um/px | 0.15 | 400 um scale bar on SI p.6 measured to sub-pixel (DATA_NOTES) | yes |
| `um_per_px_S3` | 9.24 | um/px | 0.11 | 400 um scale bar on SI p.5 measured to sub-pixel (DATA_NOTES) | yes |
| `t0_offset_shock` | 28.0 | ns | ±5 ns (fit), plus the ignition-physics difference | PREREG 2026-11-26 t0 alignment: log least squares of the high-fluence axial shock radius (main-text Fig. 3d, pump-probe, all 23 points) against the model shock track; identical for v1n (T026 it2) and v1rs (T031 it2); within the declared t0_convention uncertainty (±30 ns). Fixed for both fluences (same timing chain). Not fitted to plume images. | no |

## Declared choice of closure

| Name | Value | Unit | Uncertainty | Source | Checked |
|---|---|---|---|---|---|
| `phase_explosion_model` | energy-limited explosive boiling: the enthalpy flux that would raise T_s above f_Tcap*T_c vaporises m_pe = q_over/L_v at T_cap (Knight state at T_cap); droplet fraction neglected (vapour upper bound) | - | vapour fraction of the ejecta 0-1 (droplets not modelled): bracketed by pe off/on | Miotello & Kelly 1999 (phase explosion near 0.9 T_c); energy conservation of the over-cap flux that v0 discarded | no |
| `phase_explosion_v2_model` | near-critical ablation (P2-PE): over-cap flux q_over removes liquid at T_cap as saturated vapour, m_pe = min(q_over / L_v(T_cap), rho_sat(T_cap) c_s(T_cap)), L_v(T_cap) by Watson; ejecta state T_cap, rho_sat(T_cap) (Clausius-Clapeyron through T_b), u = m_pe/rho_sat (<= c_s); suppressed where the wall-cell pressure >= p_sat(T_cap); energy beyond the sonic capacity stays booked as over-cap | - | vapour fraction of the ejecta (droplets not modelled): vapour upper bound | Miotello & Kelly, Appl. Phys. A 69, S67 (1999); Bulgakova & Bourakov, Appl. Surf. Sci. 197, 41 (2002) (phase explosion near 0.9 T_c); PREREG_v0 'P2-PE' (user approved 2026-12-07) | no |
| `droplet_bound_model` | v1j upper bound: condensed ejecta mass = removal - vapour; it evaporates instantly into the Cu core (Y > 0.5) over the pulse FWHM, arrives at rest with e_vap(T_cap) - L_v. The lower bound is no droplets (v1i). | - | bracket: none vs all evaporated | PREREG 2026-11-24 (user choice 1, 2026-11-24) | no |
| `f_Tcap` | 0.9 | 1 | scenario | PLAN v3 §3.2: surface temperature capped at 0.9 T_c (phase-explosion onset, Miotello & Kelly 1999) | yes |
| `knight_M1` | {'Tv_over_Ts': 0.669, 'rhov_over_rhos': 0.308} | 1 | model form | Knight, AIAA J. 17, 519 (1979), sonic (M=1) Knudsen layer for monatomic vapour (gamma=5/3) | no |
| `gaunt_ff` | 1.0 | 1 | [1.0, 1.5] | Kramers approximation (Zel'dovich & Raizer, Physics of Shock Waves, ch. V); thermally averaged Gaunt factor ~1-1.5 in this regime | yes |
| `unsold_bf` | kappa_ff+bf = K n_e n_i (exp(h nu/kT) - 1) | - | factor ~2 (model form) | Kramers-Unsold quasi-hydrogenic photoionisation of excited levels (Zel'dovich & Raizer ch. V; Raizer, Laser-Induced Discharge Phenomena) | yes |
| `droplet_size_model` | v1r: launch radius a0 = (rp_drop_over_jet/2) x h_melt, h_melt = area-mean (over molten rings) of the maximum contiguous liquid depth of the target model of the same Picard iteration; the crown rim diameter is taken equal to the melt-layer thickness | - | rim thickness vs melt depth unknown (factor ~2); paper gives no in-flight droplet size; scanned with fixed radii 10/30/100 nm as sensitivity only | PREREG 2026-11-25 (user decision 2026-11-25: droplet distribution from flight and evaporation time) | no |
| `droplet_size_scan_10n` | 1e-08 | m | scan value, not a measurement or fit | PREREG 2026-11-25 v1r sensitivity scan (droplet_size_model uncertainty: fixed launch radii 10/30/100 nm) | no |
| `droplet_size_scan_30n` | 3e-08 | m | scan value, not a measurement or fit | PREREG 2026-11-25 v1r sensitivity scan (droplet_size_model uncertainty: fixed launch radii 10/30/100 nm) | no |
| `droplet_size_scan_100n` | 1e-07 | m | scan value, not a measurement or fit | PREREG 2026-11-25 v1r sensitivity scan (droplet_size_model uncertainty: fixed launch radii 10/30/100 nm) | no |
| `droplet_heat_model` | v1r: 1/q = 1/q_FM + a/K; q_FM = (1/4) rho vbar_heavy [eps(T)-eps(T_b)], eps = e + p/(2 rho), accommodation 1; K = int_{T_b}^{T} kappa dT (Nu = 2, opt.bin kappa); droplet held at T_b, evaporated mass dm = Q dt / L_v carrying e_vap(T_cap) - L_v (as v1j/v1n); mixture energy-limited at T_b (v1n); drag-free flight at the measured spatter speed; radiation heating neglected | - | accommodation <= 1 (upper bound); no convective Nu enhancement (Re ~ 1-10, factor <= 1.5); radiation absorbed by droplets estimated small | PREREG 2026-11-25; Fuchs-type series interpolation of free-molecular and continuum heat transfer | no |
| `recondensation_model` | v1s: net Hertz-Knudsen Cu mass flux into the target from the first gas cell, j = sigma [rho Y sqrt(kT/(2 pi m_Cu)) - p_sat(T_s) sqrt(m_Cu/(2 pi k T_s))], only when the Knight source is not evaporating; p_sat Clausius-Clapeyron (p_ambient, cu_T_boil, cu_L_vap) as the target model; removes e_Cu + p_Cu/(2 rho_Cu) + kinetic energy per kg; latent heat in the target not fed back (surface rise < 10 K estimated) | - | Schrage bulk-flow factor 2 not applied (strong condensation); sigma upper bound | PREREG 2026-11-25 v1s; Hertz-Knudsen (kinetic theory) | no |
| `fb_over_ff` | P_fb = P_ff * chi_z / kT (hydrogenic recombination continuum, all levels) | - | factor ~2 | Zel'dovich & Raizer ch. V (integrated Kramers-Unsold continuum) | yes |
| `nec_trap_rule` | resonance lines (lower level = ground level of the ion) removed entirely | - | scenario | PLAN v3 §3.2: two parameter-free NEC limits (thin / resonance fully trapped) | yes |
| `kappa_e_model` | kappa_e = 3.16 n_e k^2 T / (m_e (nu_ei + nu_en)); nu_ei NRL formulary, lnLambda NRL (T_e < 10 eV), floor 2 | - | factor ~1.5 (partially ionised Lorentz-gas transition) | Braginskii (1965) Z=1 coefficient 3.16; NRL Plasma Formulary (2019) collision rate and Coulomb logarithm | no |
| `kappa_h_model` | kappa_h = (75/64) k_B / d^2 * sqrt(k_B T / (pi m)) per species (hard spheres), mole-fraction mixing | - | factor ~1.5 (no reactive conductivity, no Lennard-Jones collision integrals) | Chapman & Cowling, first Chapman-Enskog approximation for hard spheres | no |
| `diff_cuair_model` | J_Cu = -rho D grad(Y); D = 3/(8 n d12^2) sqrt(kT/(2 pi mu)), Cu (atoms+ions) vs air (mole-fraction mean), d12=(d_Cu+d_air)/2; energy flux (h_Cu - h_air) J_Cu with h_Cu - h_air = dh/dY at fixed p,T | - | factor ~2-3 (ions as hard spheres: no polarisation cross-section or ambipolar field; no thermal diffusion) | Chapman & Cowling, first Chapman-Enskog approximation for hard spheres (binary); Hirschfelder, Curtiss & Bird 1954 for the interdiffusion enthalpy flux | no |
| `diff_cuair_limiter` | J = J_Fick / (1 + /J_Fick/ / J_max), J_max = rho Y v_th / 4 on the upwind side, v_th = sqrt(8 k T / (pi m_Cu)) | - | form of the interpolation between Fick and free streaming (factor ~2 in the transition, Kn ~ 1) | one-way Maxwellian (free-streaming) flux bound; harmonic flux limiting as in saturated conduction (Cowie & McKee 1977 form, no free coefficient) | no |
| `diff_cuair_model_v2` | 1/D = sum_ij x_i x_j / D_ij over Cu species i (all stages) and air species j; neutral-neutral hard sphere (diff_cuair_model); ion-neutral max(hard sphere, polarisation: D = kT/(mu n 1.105 k_L), k_L = 2 pi sqrt(alpha e^2 z^2/(4 pi eps0 mu))); ion-ion Coulomb, first Chapman-Enskog: D = 3 (4 pi eps0)^2 (kT)^(5/2) / (4 sqrt(2 pi mu) n Z_i^2 Z_j^2 e^4 lnLambda), lnLambda as kappa_e_model | - | factor ~2 (no ambipolar field, no thermal diffusion, Blanc-type mixture rule) | Chapman & Cowling; Langevin polarisation (McDaniel & Mason 1973, momentum-transfer factor 1.105); Spitzer/NRL Coulomb collisions | no |
| `p_ambient` | 101325.0 | Pa | ±2% | Paper: ablation in air; standard atmosphere assumed | yes |
| `T_ambient` | 293.15 | K | ±5 K | Room temperature assumed | yes |
| `t0_convention` | t=0 at 10% of peak power on the pulse leading edge; frame label = gate start, gate [t, t+10 ns] | - | ±30 ns | PLAN v2 §1.3 | yes |
| `pulse_shape_baseline` | gaussian | - | scenario | PLAN v2 §1.3; scenario: MOPA waveform from the laser datasheet | yes |
| `M2_beam` | 1.5 | 1 | [1.2, 2.0] | PLAN v2 §1.3 baseline (to be replaced by the IPG YLPN datasheet nominal value) | no |
| `filter_scenarios_nm` | {'a': [515, 5], 'b': [510, 12], 'c': [500, 20]} | nm [centre, half-width] | scenario | PLAN v2 §1.3: three parallel scenarios, all containing 515 nm (SI: filter shared with the 515 nm probe) | yes |
| `defocus_um_scenarios` | {'baseline': 250, 'low': 0, 'high': 500} | um | scenario | PLAN v2 §1.3: SI says focus on the camera-side front edge; 0.5 mm wide end face, spot centred | yes |
| `t_ref_norm` | 3e-07 | s | 0 | PLAN v2 §1.3/§8.4: earliest time at which the experimental frames are no longer clipped | yes |
| `preion_bracket_k3` | 3 | 1 | scenario | docs/PREREG_v0.md, Pre-ionisation bracket (v1y, T065), 2026-12-03; fixed scenario, not fitted | yes |
| `preion_bracket_k10` | 10 | 1 | scenario | docs/PREREG_v0.md, Pre-ionisation bracket (v1y, T065), 2026-12-03; fixed scenario, not fitted | yes |
