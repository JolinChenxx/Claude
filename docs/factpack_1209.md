# Fact pack 1209: state of the bug-fixed S4 reproduction (objective; no commander preference)

**Goal of the current stage (user):** from 80 ns on, reproduce the band-b brightness and morphology of Fig. S4 at least as well as the pre-bug-fix model T060. Constraints:
- fast;
- nothing unphysical or mathematically unsound;
- no tuning to the experiment;
- every new mechanism pre-registered (docs/PREREG_v0.md);
- major physics changes reviewed by astra.

**Hardware:** workstation with 64 physical cores. One G0wr hydro iteration takes ~6–8 h on 16 ranks (G0wrr is much slower). One v3 imaging takes ~1–2 h on 16 workers.

## History in brief
- **T060 (pre-fix, adopted earlier):** it ignited only because of a bug. The surface-temperature cap was bypassed, which gave super-critical vapour at T_v ≈ 7000 K. Fixing it (review_1206) removed ignition.
- **Bug-fixed model + v1m two-temperature avalanche breakdown (T071):** ignites, but couples half the laser energy (gas 85 vs 172 µJ). The shock is 0.87× T060 = E^(1/5).
- **+ P2-PE near-critical ablation source (T072):** the over-cap energy is turned into near-critical ejecta at T_cap with sonic capacity and a wall-pressure gate. PE alone ignites.
  - The Picard target↔hydro loop 2-cycled because p_wall was unrelaxed. T075 adds pure numerical relaxation; pwall_rel_l2 is 0.17 → 0.08 → 0.04 at it9–it11.
  - Mass ≈ 3.5 ng Knight + 0.43 ng admitted PE (2.8 ng PE suppressed by the live gate). E_gas_abs/E_inc ≈ 0.28.
- **T076:** self-absorbed NEC (uniform-sphere escape over Voigt profiles, Kurucz lines, R_p = 100 µm chosen by a pre-registered frozen-field benchmark) replaces optically-thin cooling. Stage 1 uses a fixed source (PE it8); Stage 2 (re-coupled) has not been launched.

## Results (v3 imaging, scorecard_p1, metrics shared with the experiment; gain set per model at 300 ns)

| metric | exp | T060 (pre-fix) | T072 PE it8 (thin NEC) | T076 PE R100 (self-absorbed NEC, fixed source) | T072 PE+v1m it8 |
|---|---|---|---|---|---|
| shock log-RMSE vs Fig. 3d (≤ 0.10) | – | 0.082 | 0.098 | 0.097 | 0.097 |
| L(t)/L300 log-RMSE ≥150 / all | – | 0.24 / 0.26 | 0.22 / 0.25 | 0.21 / 0.23 | 0.29 / 0.33 |
| L730/L300 | 0.107 | 0.168 | 0.128 | 0.143 | 0.093 |
| decay time 300–630 ns (ns) | 182 | 245 | 195 | 205 | 179 |
| σx ≥150 ns median error | – | −1.6% | −6.2% | (σx 134 µm) | −5.4% |
| primary-window mean \|Δσz\| (80–300 ns), µm | – | 36.6 | 43.6 | n/a | 41.5 |
| σz at 80 / 300 / 730 ns, µm | 148 / 151 / 108 | 94 / 127 / 143 | 91 / 117 / 121 | 91 / 116 / – | 92 / 119 / 122 |
| E_gas_abs / E_inc | – | 0.44 | 0.28 | 0.28 | – |

**L/L300 and saturated pixels n_sat (8-bit) at 80–250 ns:**

| t (ns) | exp L/L300 (n_sat) | T060 | T072 PE it8 | T076 PE R100 | PE+v1m it8 |
|---|---|---|---|---|---|
| 80 | 1.26 (29) | 1.78 (682) | 1.99 (1040) | – (958) | 2.10 (1150) |
| 150 | 1.29 (17) | 1.47 (0) | 1.67 (468) | – (612) | 1.88 (720) |
| 160 | 1.35 (44) | 1.44 (0) | 1.56 (262) | – (618) | 1.83 (676) |
| 180 | 1.28 (0) | 1.34 (0) | 1.41 (0) | – (534) | 1.81 (598) |
| 200 | 1.40 (0) | 1.27 (0) | 1.32 (0) | – (404) | 1.83 (512) |
| 250 | 1.26 (0) | 1.15 (0) | 1.20 (0) | – (0) | 1.55 (0) |

## Known diagnostics (results/P1/diag/, T060 vs bug-fixed v1m model)
- **20–50 ns:** thin band-b power is 2–5× its 300 ns value (exp L ratio 0.8–1.2). 51–63% of it comes from z < 10 µm above the face (the laser-absorbing layer); continuum is 38–62%, Cu II lines 22–40%.
- **80–200 ns:** the light comes from the core above 50 µm. In the energy-starved v1m model the core cools from 34 to 12 kK over 100–200 ns, and Cu I lines dominate (up to 73–97%). L peaks near 200 ns, then falls 2.4× to 300 ns.
- **Laser absorption** happens in the first 2–7 µm above the face in all runs.
- **Hydrogenic Kramers–Unsöld bf continuum:** it lacks the parent-ion factor g0/Q_z. With the factor, the Cu continuum at 510 nm is 0.43–0.65× and α1064 0.6–0.8×.
- **Imaging-chain bug fixes** (v3) change T060's declared metrics by ≤ 1–2.4%.
- **Instrument (stated optics):** defocus disk R = 218 µm. The face edge is in the focal plane, so the cut is sharp. Experimental frames are a JPEG LUT inversion, 8-bit, with no background or raw frames available.
- **Long-standing morphological gap (all models, including T060):** the experiment shows a detached, round bright core with a dark band near the face; the model is brightest at the face. σz is ~45–55 µm short early.
- **Running:** T075 it11 (pwall relaxation; converging). Being prepared: T075 it10 v3 frames; species/height diagnostics of T075 it10 vs T060.

**Question to reviewers:** given these facts, what is the most promising, physically sound and fastest path to the stage goal? Rank 3–5 options, with an expected effect, a decisive cheap test for each, compute cost in workstation hours, and risks. Say which options need a new PREREG mechanism and which are numerics or completion of declared items. Give your own time estimate to reach the goal (or to a clear stop).
