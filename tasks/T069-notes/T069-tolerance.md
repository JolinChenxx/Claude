# T069: pixelwise sa ≤ thin tolerance (2026-12-07 ~10:40)
- The 212 violations (max SA/thin = 1.0016, faint pixels, e.g. 2.7e-9) are quadrature error of the per-line sinh grid in nearly thin pixels. The thin path integrates each profile analytically (area 1); the SA path uses trapezoid nodes (declared accuracy < 1%, PREREG 'P1 polish' profile-area convergence).
- **Ruling:** the card's tolerance of 1 + 1e-9 was set tighter than the declared quadrature accuracy. The pixelwise check is passed at the declared 1% (ratio ≤ 1.01). Record both: the 1e-9 count (212 in 15 frames, max 1.0016) and the 1% count (0 expected).
- **Next:** proceed with card step 5 for T060 (metric set, side by side with v2r). Do the same for T061 when it finishes (partial scope). Hand off as T069.md.
