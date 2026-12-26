# Copper data against the original tables (25 December 2026)

Script: `scripts/param_check_cu.py`. The register and the model were **not** changed. The main calculation uses the registered values; the two later sensitivity runs (PARAM-2) replace part of them.
Sources read: NIST-JANAF table Cu-001 (janaf.nist.gov/tables/Cu-001.txt); Matula, J. Phys. Chem. Ref. Data 8, 1147 (1979), Table 2 and Eq. 17 (NIST reprint);
Johnson & Christy, Phys. Rev. B 6, 4370 (1972), as tabulated by refractiveindex.info (the paper itself was not opened).

| Quantity | Registered | Original table | Deviation | Within the stated uncertainty |
|---|---|---|---|---|
| Latent heat of melting | 2.05e5 J/kg | 2.068e5 (13.138 kJ/mol) | -0.8% | yes; the register text says 13.26 kJ/mol |
| Latent heat of vaporization | 4.73e6 J/kg | 4.732e6 (300.68 kJ/mol) | 0.0% | yes |
| Boiling point | 2835 K | 2843 K (1 bar fugacity) | -8 K | yes |
| Heat capacity, liquid | 495 J/(kg K) | 516.9 (32.844 J/mol/K) | -4.2% | yes (5%), but the register names 32.8 J/mol/K, which is 516 J/(kg K): conversion slip |
| Heat capacity, solid 300 / 600 / 900 / 1200 / 1357 K | 385 / 407 / 427 / 451 / 470 | 385 / 417 / 441 / 480 / 525 | 0 / -2.3 / -3.3 / -6.1 / -10.4% | **no** at and above 900 K among the sampled temperatures (3% stated) |
| Resistivity, solid 293 to 1357 K | 1.68 to 9.9 | 1.68 to 10.16 (1e-8 ohm m) | -3 to +3% | no uncertainty comparison made |
| Resistivity, liquid 1358 / 2000 K | 21.0 / 26.7 | 21.0 / 27.4 (Eq. 17; table ends at 1700 K) | 0 / -2.5% | source gives 5 to 6% |
| Absorptance at 1064 nm, room temperature | 0.021 (n 0.27, k 7.0) | 0.027 (n 0.35, k 7.03) | -23% | yes (0.015 to 0.05), but n does not agree with the source named |

Effect on what the target model uses
- Enthalpy from 300 K: 2.9% low at 1400 K, 3.6% at 3000 K, 4.0% at 7020 K (lower bound of the pressure-dependent surface limit). The model heats copper slightly too easily.
- Absorptance A(T) with the table values instead: 0.083 against 0.076 at 1400 K, 0.123 against 0.112 at 3000 K, 0.207 against 0.189 at 7000 K (model 8 to 9% low).
  Measured values for liquid copper (Mattern 2023, docs/STATE.md) are 0.061 to 0.066, below both.
- The two deviations act in opposite directions on heating. The effect on the plume has since been computed (PARAM-2, docs/SI_COPPER_DATA.md); an earlier test with absorptance 0.015 and 0.05 (T033 to T035) covers the absorptance range but was run with an earlier version of the model.

## Further checks (26 December 2026)

| Quantity | Registered | Source read | Finding |
|---|---|---|---|
| Density, liquid copper at melting | 8000 kg/m3 | 7992 kg/m3 at 1356 K (Cahill & Kirshenbaum, J. Phys. Chem. 66 (1962), abstract, osti.gov/biblio/4812993) | +0.1%, within the stated 2%. The same abstract gives 6792 kg/m3 at 2855 K, extrapolated beyond the measured range (to 2500 K): the liquid model uses the melting value at all temperatures |
| Polarizability, Cu | 6.89e-30 m3 | 46.5 +/- 0.5 a.u. = 6.89e-30 m3 (Schwerdtfeger & Nagle, as cited in arXiv 2410.01493, Table 3; the paper itself was not opened) | agrees |
| Critical temperature | 7800 K, range 5000 to 8500 K | estimates from 5100 to 8900 K (survey in arXiv 2108.10391; its own simulation gives 5430 K); 8900 +/- 900 K (Cahill & Kirshenbaum) | value inside the spread; the upper end of the registered range is lower than the highest estimate. It sets both bounds of the surface temperature limit (0.9 to 0.999 of it) and enters the latent heat; its effect was not tested |
| Beam quality M2 | 1.5 | not needed | not used by any code (search of src, scripts, configs, pluto/lip). To be left out of the SI table |

Still not checked against an original source: solid density, thermal conductivities, surface tension, condensation coefficient, hard-sphere diameters, and the electron-atom cross-sections of copper and air. The search found no recommended momentum-transfer cross-section for copper near 1 eV; the registered 1e-19 m2 (3e-20 to 3e-19) stays an order-of-magnitude value and has to be called that in the SI.
