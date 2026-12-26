# C1 imaging and scorecard

| Metric | it15 | C1 |
|---|---:|---:|
| L trend log-RMSE 80-250 ns | 0.25 (n=6) | 0.49 (n=6) |
| L730/L300 (exp 0.107) | 0.204 | 0.005 |
| decay time 300-630 ns (exp 182) | 257 | 111 |
| shock log-RMSE vs Fig. 3d (limit 0.10) | 0.096 (n=21) | 0.099 (n=21) |

Band b, self-absorbed, strict C0 v3, high defocus (500 ?m), +28 ns offset and exact 10 ns gates. One gain per model from the 300 ns experimental brightness. it15 gain 0.00363797190317, C1 gain 0.00532798268486. The C1 render log reports a provisional it15 gain; the montage and scorecard were computed again from the raw gates with the C1 gain.

The early and late plume montages use the 29 archived high-fluence S4 intensity frames in data/exp/frames/high. Each row uses the full 81 x 84 camera grid at 10.72 um per pixel, a fixed 0-255 inferno scale and the same panel times. Panel annotations give sigma-z in um.

The core table uses saved temperature at common dump times and an arithmetic mean over cells with Y_Cu >= 0.9. C1 was built with MSYS2 GCC 16.2.0 and the archived it15 executable was built with TDM GCC 5.1.0, so the comparison includes the toolchain change alongside the conduction fix.

The emission-temperature series uses the C0 EOS inversion on the saved density, pressure and Cu fraction. The emission-weighted temperature is an intrinsic optically thin band-b diagnostic, weighted by cell volume times the line and continuum emissivity inside the 700 um imaging radius. It uses the C0 population tables, level dissolution and band-centre continuum. It does not apply ray attenuation or camera gain. The sample timestamps are the actual saved dump times.
