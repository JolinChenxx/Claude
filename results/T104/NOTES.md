# T104: VOF mode C (whole-interface it15 gas pressure), first results (2026-12-17 05:00)

**Runs.**
- bvrop8c, runall5, source ce34aeab… (commit 1a52476e), gas table sha256 99987255….
- X_L12_mC: complete to 800 ns.
- F_L12_mC: crashed at 262 ns (Poisson divergence; docs/DECISIONS.md 04:50). Reruns are F_L12_mC_r1, _dt5 and _dt25.

**Files.**
- `vof/X_mC/`: crown.log, modeC.log, all facets and pieces (every 10 ns).
- `vof/F_mC_crashed/`: crown.log and modeC.log up to 262 ns.
- `fig/X_mC/composite_4e2.png` and `composite_metrics.md`.
- `fig/height_vs_4e1.png`, made by scripts/height_compare.py.

## PREREG spatter metrics (scripts/spatter_metrics.py; experiment OLS 293 m/s digitised, 344 published)
| run | rise 130–440 (m/s) | RMSE 90–640 (µm) | plateau slope 480–640 (m/s) | plateau residual (µm) |
|---|---|---|---|---|
| X mode C | **170.7** | **34.0** | 99.7 | **−70.0** |
| X S-v0 (mode A, H_A 2) | 83.2 | 55.0 | 115.6 | −102.8 |
| F S-v0 | 391.3 | 35.2 | 358.6 | +48.0 |

## H_vis (branch D, 10.72 µm pixels) at the S14 times plus the plateau
| exp t (ns) | X mode C | X S-v0 | experiment (Fig. 4e1, nearest) |
|---|---|---|---|
| 150 | 32 | 21 | ≈ 21–52 (130 ns: 22; 180 ns: 52) |
| 210 | 43 | 32 | ≈ 47–58 |
| 330 | 64 | 43 | ≈ 98 |
| 500 | 86 | 54 | ≈ 160 |
| 760 | 107 | 86 | ≈ 160 |

## Ledger (X)
- The final invalid fraction is 0.1% and the far-field fraction 4.4%, far below the 20% kill rule.
- The time means over 50–800 ns are still to be computed from modeC.log.

## Reading
- Applying the it15 gas pressure on the whole liquid surface (and no longer the arbitrary H_A = 2 µm cut) doubles the X rise rate. It also bends the X curve toward a plateau: the slope falls from about 170 m/s mid-rise to about 100 m/s late.
- F mode C follows F S-v0 within a few µm up to 234 ns (exp). Its continuation is pending the reruns.
- The experiment still lies between X and F.
- Still one-way in the sense that the gas field is it15 (no feedback from the liquid to PLUTO). S-v1a closes that loop.

## Update 07:30: mode C grid ladder (L11 complete) and the F divergence
- **X_L11_mC.** Its H_any flickers between the L12 curve and a lower branch. At L11 the leading liquid is a marginal fragment, a few cells across, that is repeatedly created and lost. The upper envelope follows L12 to about 580 ns. Its metrics (rise 79 m/s, residual −114 µm) reflect the lower branch, so H_any is not grid-robust at L11. H_vis and the L13 pair (T103) decide.
- **F_L11_mC.** Complete with no crash: rise 439 m/s, residual +49 µm. It matches F_L12_mC within a few µm up to 234 ns.
- **F_L12 mode C.** Diverges deterministically at about 262 ns, independent of the dt cap. Diagnosis is running in F_L12_mC_diag (CROWN_DIAG). Details in docs/DECISIONS.md 07:20.
- **Figure:** fig/height_vs_4e1_L11L12.png.

## Update 08:10: H_vis corrected (ring tube thickness) and branch R (drop realisation)
See docs/DECISIONS.md 08:10. The H_vis table above used the old branch D, whose ring thickness was 5–9× too large. Corrected values (µm) at exp 150/210/330/500/760 ns:

| run | H_vis T | H_vis D (fixed) | H_vis R (drops) |
|---|---|---|---|
| X mode C | 32/43/43/64/64 | 10.7/21.4/21.4/42.9/64.3 | 32/43/43/54/64 |
| X S-v0 | 21/32/32/54/86 | 21/21/32/43/43 | 21/21/32/54/86 |
| F S-v0 | 32/54/96/150/236 | 32/54/96/150/225 | 32/54/96/150/225 |

Figures:
- fig/X_mC, fig/X_Sv0 and fig/F_Sv0, file composite_4e2.png;
- row 4 is the 0.25 µm liquid zoom.
