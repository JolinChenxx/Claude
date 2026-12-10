# T077 it12c: secant point on the relaxation line (numerical root-finding; no physics change), start NOW on the 16 idle cores
- The three runs from the it11 seed lie on one line: input τ/pwall = w·(it11 output) + (1−w)·(it11 input).
  - w = 0 (it11): target-vs-hydro absorbed-energy mismatch −84.4%.
  - w = 0.25 (it12b): −46.9%.
  - w = 0.5 (it12): +65.4%.
  - The root of the mismatch is at w ≈ 0.354 (secant) / 0.375 (quadratic fit).
- Run **it12c** from T077 it11 with **picard_relax 0.36** for both transmission and pwall. Everything else as it12b: v1x7, 16 ranks, -dec 16 1. Use a new clean directory D:/sim_runs/T077/pe2_thin_G0wr_r36/it12.
- Afterwards, as usual: v3_rim_kz imaging, frames first, convergence JSON with abs_diff_pct and mass_change_pct, the budget summary row, then a handoff. Do NOT auto-launch an it13 from it12c. I decide the next step from the mismatch value.
- Keep it13, it13b and T078 r3 running.
