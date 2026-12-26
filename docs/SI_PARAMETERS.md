# Model parameters

Table S13 gives physical constants. Table S14 lists irradiation and imaging settings. Table S15 gives copper and surface parameters. Table S16 gives temperature-dependent properties. Table S17 describes the gas mixture and Table S18 the molecular data. Table S19 lists Stark widths. Ranges describe the input data or adopted sensitivity settings. They do not bound the error in the calculated observables. In the source column V means checked against the cited source, P means partially checked and U means unverified. A check of an input does not validate a model assumption. A unit of 1 denotes a dimensionless quantity.

## Table S13. Physical constants.

| Quantity | Symbol | Value | Unit | Basis or range | Source |
| --- | --- | --- | --- | --- | --- |
| Boltzmann constant | $k_B$ | 1.380649 × 10⁻²³ | J K⁻¹ | Exact | V |
| Planck constant | $h$ | 6.62607015 × 10⁻³⁴ | J s | Exact | V |
| Speed of light | $c$ | 2.99792458 × 10⁸ | m s⁻¹ | Exact | V |
| Elementary charge | $e$ | 1.602176634 × 10⁻¹⁹ | C | Exact | V |
| Electron mass | $m_e$ | 9.1093837015 × 10⁻³¹ | kg | Relative 3 × 10⁻¹⁰ | V |
| Atomic mass constant | $m_u$ | 1.6605390666 × 10⁻²⁷ | kg | Relative 3 × 10⁻¹⁰ | V |
| Vacuum permittivity | $\varepsilon_0$ | 8.8541878128 × 10⁻¹² | F m⁻¹ | Relative 1.5 × 10⁻¹⁰ | V |

## Table S14. Irradiation, initial state and observation settings.

| Quantity | Symbol | Value | Unit | Basis or range | Source |
| --- | --- | --- | --- | --- | --- |
| Nominal pulse energy | $E$ | 400 | µJ | High fluence | V |
| Laser wavelength | $\lambda$ | 1064 | nm | Normal incidence | V |
| Pulse duration | $\tau$ | 60 | ns | Gaussian full width at half maximum assumed | V |
| Beam diameter | $2w$ | 22 | µm | See Sec. 1.1 for the radius ambiguity | V |
| Initial pressure | $p_0$ | 101325 | Pa | Adopted range ±2% | V |
| Initial temperature | $T_0$ | 293.15 | K | Adopted range ±5 K | V |
| Exposure time | $\Delta t$ | 10 | ns | Gate opens at the stated delay | V |
| Numerical aperture | $\mathrm{NA}$ | 0.4 | 1 | Collection objective | V |
| Image scale | $s_{\mathrm{px}}$ | 10.72 | µm per pixel | Reading precision ±0.15 µm per pixel | V |
| Area threshold | $I_{\mathrm{min}}$ | 27 | gray levels | Separate from the level 250 flag | V |
| Clock offset | $\Delta t_0$ | 28 | ns | Earlier shock fit | U |
| Gain reference | $t_{\mathrm{ref}}$ | 300 | ns | One gain per calculation | V |

The main band is 498–522 nm. The instantaneous checks used 510–520 and 480–520 nm. The main defocus was 500 µm. Separate checks used 0 and 250 µm. Section 1.5 describes the gain and masking.

## Table S15. Copper properties and surface parameters in the main case.

| Quantity | Symbol | Value | Unit | Basis or range | Source |
| --- | --- | --- | --- | --- | --- |
| Copper molar mass | $M_{\mathrm{Cu}}$ | 63.546 | g mol⁻¹ | ±0.003 g mol⁻¹ | P |
| Melting temperature | $T_m$ | 1357.77 | K | ±0.1 K | V |
| Boiling temperature | $T_b$ | 2835 | K | ±10 K at normal pressure | P |
| Critical temperature | $T_c$ | 7800 | K | Adopted value [@Scale] | P |
| Latent heat of fusion | $L_m$ | 205 | kJ kg⁻¹ | ±3% | P |
| Latent heat of vaporization | $L_v$ | 4730 | kJ kg⁻¹ | ±3% at boiling | P |
| Target density | $\rho_s$ | 8960 | kg m⁻³ | ±0.5% | P |
| Liquid model density | $\rho_l$ | 8000 | kg m⁻³ | ±2% | P |
| Surface tension | $\gamma$ | 1.3 | N m⁻¹ | Constant in the liquid model | P |
| Liquid heat capacity | $c_{p,l}$ | 495 | J kg⁻¹ K⁻¹ | Adopted constant | P |
| Room-temperature absorptivity | $A_0$ | 0.021 | 1 | Adopted range 0.015–0.05 | P |
| Conduction electron density | $n_e$ | 8.47 × 10²⁸ | m⁻³ | ±2% | V |
| Removal volume per energy | $\eta$ | 2 × 10⁻¹² | m³ J⁻¹ | Droplet mass estimate only | U |
| Launch speed | $u_0$ | 344 | m s⁻¹ | Measured edge speed [@DATA] | V |
| Drop to jet diameter ratio | $d_d/d_j$ | 1.89 | 1 | Inviscid breakup assumption | V |
| Condensation coefficient | $\beta$ | 1 | 1 | Assumed kinetic limit | U |
| Latent heat exponent | $b$ | 0.38 | 1 | See Sec. 1.2 | V |
| Lower release limit | $T_{\mathrm{min}}/T_c$ | 0.9 | 1 | Upper limit 0.999 | V |

## Table S16. Temperature-dependent copper properties.

Heat capacity and conductivity are tabulated separately for solid and liquid. A dash means there is no node at that temperature. Interpolate each column between its own nodes. The resistivity uses the slope of the final segment above 2000 K. All four columns are partially checked.

| T (K) | Solid heat capacity (J kg⁻¹ K⁻¹) | Solid conductivity (W m⁻¹ K⁻¹) | Liquid conductivity (W m⁻¹ K⁻¹) | Resistivity (10⁻⁸ Ω m) |
| --- | --- | --- | --- | --- |
| 293 | – | – | – | 1.68 |
| 300 | 385 | 398 | – | – |
| 600 | 407 | 379 | – | 3.9 |
| 900 | 427 | 360 | – | 6 |
| 1200 | 451 | 341 | – | 8.4 |
| 1357 | 470 | 330 | 165 | 9.9 |
| 1357.01 | – | – | – | 21 |
| 2000 | – | – | 180 | 26.7 |
| 3000 | – | – | 200 | – |

The solid heat capacity is approximate and differs by about 10% from the alternative curve near melting. Adopted conductivity ranges are ±5% for solid and ±15% for liquid. Resistivity ranges are ±5% and ±10%, respectively. Table S12 gives the repeat calculations.

## Table S17. Gas composition and collision parameters.

Dry-air mole fractions precede normalization. We omit trace gases and divide the three entries by their sum, 0.99964. The NO diameter and polarizability are nominal values omitted from transport (Sec. 1.3). Molar masses, mole fractions and polarizabilities are partially checked. Collision diameters are estimates. The adopted ranges for the last two columns are ±15%.

| Species | Atomic molar mass (g mol⁻¹) | Input mole fraction | Diameter (10⁻¹⁰ m) | Polarizability volume (10⁻³⁰ m³) |
| --- | --- | --- | --- | --- |
| Cu | – | – | 2.6 | 6.89 |
| N₂ | – | 0.78084 | 3.7 | 1.74 |
| O₂ | – | 0.20946 | 3.5 | 1.58 |
| NO | – | – | 3.5 | 1.7 |
| N | 14.007 | – | 3 | 1.1 |
| O | 15.999 | – | 2.9 | 0.8 |
| Ar | 39.948 | 0.00934 | 3.4 | 1.64 |

The electron momentum-transfer cross sections for neutral copper and air are 1 × 10⁻¹⁹ and 1 × 10⁻¹⁹ m², respectively. Both are order-of-magnitude estimates. Copper molar mass is given in Table S15.

## Table S18. Molecular constants for the equilibrium mixture.

The last column pairs electronic excitation energy in eV with degeneracy in parentheses. Dissociation energies have assigned ranges of ±0.001 eV for N₂ and O₂ and ±0.002 eV for NO. The constants are partially checked.

| Species | Dissociation energy (eV) | Vibrational constant (cm⁻¹) | Rotational constant (cm⁻¹) | Symmetry number | Electronic levels |
| --- | --- | --- | --- | --- | --- |
| N₂ | 9.7594 | 2358.57 | 1.99824 | 2 | 0 (1) |
| O₂ | 5.1156 | 1580.19 | 1.44563 | 2 | 0 (3), 0.98169 (2), 1.63597 (1) |
| NO | 6.4968 | 1904.2 | 1.67195 | 1 | 0 (2), 0.014856 (2) |

## Table S19. Neutral copper line widths.

Full widths at half maximum at an electron density of 1 × 10²³ m⁻³ [@HFS]. The measurements span 5800–7700 K. Use at higher temperatures is an extrapolation.

| Wavelength (nm) | Width (pm) | Reported uncertainty (pm) |
| --- | --- | --- |
| 510.554 | 17.0 | 0.7 |
| 515.324 | 152.0 | 9 |
| 521.82 | 180.0 | 30 |

The free–free Gaunt factor is 1. Section 1.3 gives the transport and continuum models. Sections 1.2 and 1.5 describe the release rule and spectral data.
