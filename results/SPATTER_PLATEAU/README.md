# PLATEAU-1: does visibility explain the 160 um plateau?

**Verdict by the registered rule: not supported.** No single coverage threshold and pixel gives a visible top that stops rising (|slope| < 50 m/s, 474-642 ns) in both X and F.
- X: stays low. At 25% coverage the visible top stalls, but near 26 um and with frame-to-frame jumps. This is not the measured plateau.
- F: keeps rising through 160 um at 208-447 m/s (2.5 um pixel, droplet variant).

**Side result.** In F the visible top follows Fig. 4e1 much better than the highest liquid of any size: RMSE 90-645 ns 11-15 um against 52 um, for coverage 10-50% (28 um at 5%); rise 130-446 ns 256-273 m/s against 288-291 m/s measured. At the 5 um pixel all thresholds give 14.5-15.3 um. This holds for the droplet variant only (ring variant 26-55 um). X stays too low for every choice (34 um or more).

**Limits.** Rings are turned into droplets by the Rayleigh-Plateau rule, which is assumed, not computed. The coverage threshold of the camera is unknown. X and F are two drives of the unconverged it15; neither is preferred because of this comparison. The liquid model has no evaporation in the hot plume, the cause the authors propose. F_L13_mC was at 727 ns (solver) when first scored; the complete run (800 ns, added 2026-12-25) changes no score and no earlier row.

Files: score.csv, visible_top.csv, visible_top.png/pdf. Scripts: scripts/spatter_visible_top.py, scripts/plot_visible_top.py. Registration: PREREG PLATEAU-1.
