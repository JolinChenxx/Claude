# T110 Part 0b: archived it15 floor impact

Six solver-time targets use the closest native DBL from T078 r3 it15 (no camera time offset). The archived build defines `T_CUT_RHOE = 1.0 K`. Its EOS table starts at **200.000002 K**. The archived DBL temperature is computed from stored primitives by the table inverse, which reports the lower table endpoint for sub-range pressures. The literal 1.1 K mask and the saved-temperature EOS-edge proxy are therefore distinct. An EOS-edge cell can be physical or clamped. Neither mask identifies a repair event.

None of the six frames contains a gas cell at the literal cutoff or below the density threshold. The largest EOS-edge proxy occurs at 199.9886 ns: 2,196 cells carry 4.29e-10 J, or 2.38e-7 of domain gas internal energy. Across these frames the largest archived qrad fraction in or face-adjacent to the EOS-edge proxy is 1.10e-16.

Gas cells exclude the archived growing-crater ring reconstructed from crater.txt, crown.txt and the native grid at the printed DBL time. Volumes use exact annular cell volumes, 2πr Δr Δz in SI. All counts and integrals use the native grid. The PNG crops the view to r ≤ 65 µm and z ≤ 150 µm.

## Cell counts and volumes

| Target ns | DBL | Saved ns | Min T K | Min rho kg/m³ | T ≤ 1.1 K count | Volume m³ | rho < 1e-5 count | Volume m³ | T ≤ 200.1 K count | Volume m³ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 150 | 0060 | 149.9845 | 293.15 | 0.0106912 | 0 | 0 | 0 | 0 | 0 | 0 |
| 200 | 0080 | 199.9886 | 200 | 0.005490842 | 0 | 0 | 0 | 0 | 2196 | 9.600773e-14 |
| 250 | 0100 | 249.993 | 200 | 0.003616233 | 0 | 0 | 0 | 0 | 501 | 6.800763e-15 |
| 300 | 0120 | 299.9935 | 200 | 0.004440045 | 0 | 0 | 0 | 0 | 363 | 6.752068e-15 |
| 400 | 0160 | 399.9862 | 200 | 0.005700572 | 0 | 0 | 0 | 0 | 10 | 6.440265e-17 |
| 600 | 0240 | 599.994 | 276.7971 | 0.006486112 | 0 | 0 | 0 | 0 | 0 | 0 |

The cutoff-energy diagnostic evaluates the archived log-interpolated EOS at 1 K, with the same axis clamping as PLUTO. This evaluates the **200 K table endpoint**, not a physical 1 K extrapolation. The union counts overlapped cells once. The total plume energy here is domain gas internal plus kinetic energy, including ambient gas. The last column is the actual saved-state internal energy in the EOS-edge proxy. Neither value measures cumulative repair energy.

## Energy inventory

| Target ns | Cutoff energy, T mask J | Cutoff energy, rho mask J | Cutoff energy, union J | Gas internal J | Gas internal + kinetic J | Union / internal | Union / total | Saved EOS-edge internal J |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 150 | 0 | 0 | 0 | 0.001810514 | 0.001830769 | 0 | 0 | 0 |
| 200 | 0 | 0 | 0 | 0.001804659 | 0.001823191 | 0 | 0 | 4.288829e-10 |
| 250 | 0 | 0 | 0 | 0.001802195 | 0.001818874 | 0 | 0 | 3.237474e-11 |
| 300 | 0 | 0 | 0 | 0.001800682 | 0.001816339 | 0 | 0 | 2.285431e-11 |
| 400 | 0 | 0 | 0 | 0.001798811 | 0.001813002 | 0 | 0 | 1.888121e-13 |
| 600 | 0 | 0 | 0 | 0.001796072 | 0.001807914 | 0 | 0 | 0 |

The T101 archive stores projected, gated camera radiance, without a native-grid emissivity export. The fallback below is the archived hydro qrad, integrated over gas-cell volumes. It is net radiative power loss, not C0 band emissivity or emergent camera radiance. Face adjacency uses the four r-z neighbors and the mask itself.

## Radiation overlap

| Target ns | Total qrad W | Literal floor | Literal floor + faces | Low density + faces | EOS edge | EOS edge + faces |
| --- | --- | --- | --- | --- | --- | --- |
| 150 | 213.3269 | 0 | 0 | 0 | 0 | 0 |
| 200 | 105.1901 | 0 | 0 | 0 | 0 | 2.431735e-24 |
| 250 | 56.40466 | 0 | 0 | 0 | 0 | 1.101476e-16 |
| 300 | 30.78011 | 0 | 0 | 0 | 0 | 5.205811e-58 |
| 400 | 12.7535 | 0 | 0 | 0 | 0 | 4.794331e-17 |
| 600 | 4.48116 | 0 | 0 | 0 | 0 | 0 |

[Two-panel temperature map](T110_it15_floor_impact.png)
