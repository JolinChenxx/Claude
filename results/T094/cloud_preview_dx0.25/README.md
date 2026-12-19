# S-v0 cloud preview at dx = 0.25 µm (the PREREG primary grid; Linux build of crown.c eaafe4c3, 2 threads, about 20 min each)
Same layout as ../cloud_preview_dx0.5. Window r ±68 µm, z −14…286 µm; tick marks every 50 µm. Label C, one-way.

H_any (µm), experiment clock:

| scenario | 80 | 130 | 150 | 200 | 300 | 440 | 500 | 640 | 730 | M_above (ng) | M_det (ng) | crater (µm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X dx 0.5 | 5 | 9 | 11 | 1 | 1 | 0 | 0 | 0 | 0 | 9.85 | 0.78 | 9.8 |
| X dx 0.25 | 8 | 14 | 16 | 23 | 34 | 40 | 57 | 74 | 85 | 9.64 | 1.28 | 10.6 |
| F dx 0.5 | 6 | 18 | 27 | 47 | 86 | 140 | 163 | 212 | 243 | 10.20 | 7.43 | 10.2 |
| F dx 0.25 | 8 | 29 | 40 | 66 | 112 | 165 | 187 | 240 | 273 | 10.46 | 8.66 | 10.9 |
| Fig. 4e1 (exp.) | ~7 | 22 | 21 | 47 | 82 | 110 | 160 (480) | 160 | — | — | — | — |

- H is **not converged** between 0.5 and 0.25 µm: small drops are unresolved on the coarse grid.
- M_above (about 10 ng) and the crater depth (about 10–11 µm) change by less than about 3–8%.
- The 0.125 µm runs (cloud and workstation T094) decide.
- The experiment lies between X and F. Neither is selected (PREREG).

## range.h memory-index check (2026-12-15 ~03:00)
- X at dx 0.25 µm, rebuilt with memindex/range.h (the workstation production build) and CROWN_FIELDS=2: ran to 800 ns.
- Against the default (virtual.h) build at 800 ns: V_up 1218.6 vs 1205.0 µm³ (1.1%), M_det 1.31 vs 1.28 ng; H, crater depth and R_conn identical. Adaptive-mesh detail differs during late breakup; acceptable.
- `liquid_speed_X_range.png` shows liquid speed |u| (0–400 m/s, mirrored; grey = frozen Cu) at experiment-clock 82/132/202/302 ns.
  - Max liquid speed: 325 → 245 m/s.
  - Liquid pressure: up to 353 MPa early.
  - Transient tension down to −88 MPa. The incompressible model allows tension; real liquid may cavitate (declared limitation).
