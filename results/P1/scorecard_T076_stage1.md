# T076 Stage 1 scorecard

Run labels are descriptive radius/source-group labels; internal case identifiers are omitted. Source manifest SHA-256 values are recorded below. All solver members completed at 800 ns with return code 0; each image job exited successfully and produced 29 frames (0-740 ns).

## Fluid budget at 800 ns

| member | E_inc (J) | E_gas_abs (J) | E_gas_abs/E_inc | E_targ_abs (J) | E_esc (J) | E_rad (J) | E_rad_limited (J) | M_pe accepted (kg) | M_pe suppressed (kg) | M_bp_suppressed (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PE R50 | 3.93620720e-04 | 1.10864450e-04 | 0.281653 | 4.10982849e-05 | 2.41657986e-04 | 1.74977724e-05 | 8.114e-76 | 4.11520718e-13 | 2.69497269e-12 | 1.17483264e-12 |
| PE R100 | 3.93620663e-04 | 1.10829510e-04 | 0.281564 | 4.11030535e-05 | 2.41688100e-04 | 1.65254536e-05 | 5.544e-76 | 4.11257040e-13 | 2.69523692e-12 | 1.17503803e-12 |
| C R100 | 3.93619030e-04 | 8.82339519e-05 | 0.224161 | 4.38510297e-05 | 2.61534048e-04 | 1.18345225e-05 | 6.741e-76 | 0.00000000e+00 | 0.00000000e+00 | 8.26424417e-13 |

`E_rad_limited` is transcribed from the cumulative solver budget column at final time. The available budget does not expose a separate instantaneous radiative power for clamped cells; that quantity is therefore not inferred. `M_pe` is admitted PE mass, `M_pe_suppressed` the suppressed PE mass, and `M_bp_suppressed` the separate back-pressure suppression column.

## Camera scorecard vs experiment

| member | shock log-RMSE (+28 ns), n=21 | L_rad(300) pre-gain | unrounded L730/L300 | tau_L(300-630) ns | L trend log-RMSE >=150 / all | median sigma_x >=150 (um) | median sigma_z/sigma_x (80-300) |
|---|---:|---:|---:|---:|---:|---:|---:|
| PE R50 | 0.099 | 20536200 | 0.148041352333 | 211.847 | 0.245883 / 0.265671 | 136.69 | 0.766725 |
| PE R100 | 0.097 | 23601600 | 0.142635260464 | 205.437 | 0.209107 / 0.225065 | 134.47 | 0.786999 |
| C R100 | 0.125 | 16229900 | 0.196052807935 | 245.093 | 0.321428 / 0.323509 | 133.34 | 0.778855 |

Reference light/width metrics use the requested thin-cooling channel; each reference and Stage 1 image uses its own 300 ns gain for figures.

| thin reference | L_rad(300) pre-gain | L730/L300 | tau_L(300-630) ns | median sigma_x >=150 (um) | median sigma_z/sigma_x (80-300) |
|---|---:|---:|---:|---:|---:|
| PE reference thin | 26766500 | 0.115468847770 | 185.786 | 130.68 | 0.782622 |
| C reference thin | 15072900 | 0.175943512167 | 248.544 | 126.18 | 0.777253 |

## Saturation counts by frame (`n_sat`)

| member | 0 | 20 | 30 | 50 | 60 | 70 | 80 | 150 | 160 | 180 | 200 | 250 | 260 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PE R50 | 0 | 0 | 570 | 842 | 940 | 990 | 1030 | 726 | 724 | 786 | 672 | 0 | 0 |
| PE R100 | 0 | 0 | 470 | 770 | 860 | 916 | 958 | 612 | 618 | 534 | 404 | 0 | 0 |
| C R100 | 0 | 0 | 586 | 814 | 926 | 998 | 1040 | 882 | 908 | 852 | 688 | 0 | 0 |

## Pixelwise SA <= thin check

Test: compare `frames_b_sa.npz:radiance` against `frames_b_thin.npz:radiance` for each corresponding frame and each finite pixel pair; violation means SA-thin > 0. The full per-frame counts and I_thin quantiles are in `results/T076/sa_thin_pixel_check.csv`.

| member | frames | finite pixel pairs | violations | max absolute excess | frame peak (thin, same frame) | max excess / frame peak | I_thin across violating pixels: min / median-of-frame-medians / max |
|---|---:|---:|---:|---:|---:|---:|---|
| C R100 | 29 | 197316 | 136 | 3.14325408e-08 at 60 ns | 2244761.8 | 1.400262e-14 | 1.70649e-124 / 1.84861e-124 / 6.1869e-05 |
| PE R100 | 29 | 197316 | 302 | 4.97962935e-08 at 250 ns | 334110.25 | 1.490415e-13 | 1.69664e-124 / 1.76147e-124 / 6.25667e-05 |
| PE R50 | 29 | 197316 | 202 | 6.64321177e-06 at 740 ns | 10978.201 | 6.051276e-10 | 1.69664e-124 / 4.06673e-10 / 0.00709517 |

All three runs have nonzero measured SA-thin pixels. Their normalized magnitudes are reported as measured above; this table alone does not establish a physical or numerical cause. No image calculation was modified.

## Fixed-source provenance

| member | fixed_source_manifest.json SHA-256 |
|---|---|
| PE R50 | `689ab79a080a77fb87291699e334edb77b045fa4beef47818b2847c89ea1b75d` |
| PE R100 | `4b83db2baa04d39e9158bc34e75fa7fae8b66efc670a578a927b4349c96ed673` |
| C R100 | `b0a13d4d8370bce6a0f443dea49feb038861fc97e1bc287c7bd39d021e65a13c` |

## Preregistered closure / hygiene summary

- Frozen radius selection: primary 100 um; bracket 50 um. Frozen-field ranking was stable under high-quadrature and 40x48 refinement; overlap monotonicity check recorded 0 violations. See `results/T076/radius_selection.md`.
- Table build verification: finite and strictly positive values; monotonic ordering and off-node checks passed for the three candidate tables. See `results/T076/table_verification.md`.
- Stage 1 only. No Stage 2 recoupling was started.
