# Imaging sampling and Stark assignment checks

Date: 2026-12-10 (UTC+8). The requested image comparison is **partially pending**: at inspection there were four live MPI parents / 64 PLUTO ranks (three active iterations plus the current confirmation run), so no spare solver capacity was available. The handoff explicitly says to do the image only after solver needs and limits it to six workers. No job was stopped or modified, and no oversubscribed imaging worker was started.

## Existing single-ray baseline (before subpixel rerun)

Source: `D:/sim_runs/T077/pe2_thin_G0wr_r25/it12/image_v3r_t28/metrics_b_sa_high.csv` (29-row output from the existing v3 run). Ratios below use the existing 300 ns row. `L_radiance` is pre-gain integrated radiance; `L` and `n_sat` are camera-metric values.

| t (ns) | pre-gain L_radiance/L_radiance(300) | camera L/L(300) | n_sat |
|---:|---:|---:|---:|
| 80 | 3.5078043 | 2.2245099 | 1080 |
| 150 | 2.2512401 | 2.0507900 | 650 |
| 180 | 1.8160869 | 1.7988430 | 288 |
| 200 | 1.6724069 | 1.6751634 | 90 |
| 250 | 1.2887278 | 1.2906186 | 0 |
| 300 | 1.0000000 | 1.0000000 | 0 |

The requested 4-ray rerender and the same ratio comparison remain outstanding until capacity is available.

## Stark-width assignment (read-only)

For filter b = 498–522 nm, `forward.stark_fwhm_m` uses nearest configured wavelength within 0.05 nm, without checking ionization stage. Enumerating the merged `nist+kurucz` band catalog gives **14 matched transitions** across the three configured wavelengths: Cu I 6, Cu II 6, and Cu III 2. This is 8 non-neutral matches in this checkout/catalog, not the 11 extra reported in the review note; the full measured catalog matches are:

| Configured λ (nm) | Catalog ion stages and λ (nm) matched by the current 0.05 nm rule |
|---:|---|
| 510.554 | Cu I 510.554800; Cu II 510.575212; Cu III 510.541732 |
| 515.324 | Cu I 515.323800, 515.281684, 515.293875; Cu II 515.290183, 515.291033, 515.357415 |
| 521.820 | Cu I 521.820200, 521.854104; Cu II 521.789468, 521.826155; Cu III 521.782469 |

No Stark assignment behavior was changed. The count discrepancy with the review note should be reconciled against its catalog/version before any physics change.

## Subpixel implementation and checks

Added optional `numerics.subpix` to the imaging path (default 1; supported values 1 or 4). Four-ray mode uses offsets −3/8, −1/8, +1/8, +3/8 pixel from each pixel centre, averages radiance samples back to detector pixels **before blur**, and is wired through both native and rebinned transfer paths. For `subpix=1`, the coordinate formula is the original expression and image averaging returns the original array unchanged.

Focused tests: `pytest -q tests/test_image.py -k subpix` → **2 passed, 16 deselected**. The test checks exact equality with the old pixel-centre coordinates and exact identity of the default image path, plus the four-ray locations and averaging.

## Remaining action

When solver capacity frees, run the requested four-ray imaging of the completed 800 ns member using its existing v3 settings, compare pre-gain radiance ratios, camera L/L300 and n_sat at 80, 150, 180, 200, 250 and 300 ns against the baseline table above, append results here, and hand off. Do not alter the Stark line assignment in this diagnostic pass.
