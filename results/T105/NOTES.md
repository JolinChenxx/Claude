# T105: W2 interaction budget [SUPERSEDED in part by the amendment-1 section at the end] (PREREG_v0 "W2", registered 08:30 before code). First pass 2026-12-17 ~08:50

- **Script:** scripts/w2_budget.py. Per-run JSON in `X_mC/`, `X_Sv0/` and `F_Sv0/`.
- **Gas:** it15 (T100 snapshots, one-way). The liquid geometry is VOF at the nearest available snapshot (`vof_k` in the JSON). For T102 (S-v0) only 110/180/240/360/530/790 exist, so one VOF frame serves several gas times.
- **Dropped (invalid) area:** 0 in all runs.

## Energy-limited evaporated mass by exp 500 ns (solver 528), generous h_ev = L_v
| run | K_up | S_lo | S_up | bound before 108 ns (S_lo) | plume Cu inventory |
|---|---|---|---|---|---|
| X mode C | 0.09 ng | 0.50 ng | 1.6 ng | ≤ 0.37 ng | 0.3–0.7 ng |
| X S-v0 | 0.11 ng | 0.61 ng | 1.8 ng | ≤ 0.71 ng | |
| F S-v0 | 0.25 ng | 2.0 ng | 4.7 ng | ≤ 4.9 ng | |

M_above is about 10 ng, so S_lo evaporates about 5–20% of the spatter above the face.

## Leading liquid (z ≥ H_any − 10.72 µm) at exp 500 ns
| run | lead V/A | δ under S_lo | δ under S_up | E-kill |
|---|---|---|---|---|
| X mode C | 0.031 µm (sub-grid ring/drops) | 0.013 µm | 0.042 µm | possible only at S_up |
| X S-v0 | 0.058 µm | 0.017 µm | 0.046 µm | **rejected** |
| F S-v0 | 0.143 µm | 0.073 µm | 0.139 µm | **rejected** (marginal) |

## Decisions, as registered
1. **E-kill.** Plasma heating cannot remove the leading liquid by exp 500 ns under K or S_lo, in any run. Under the most generous S_up it can only remove the sub-grid leading fragments of X mode C. Plasma evaporation is **rejected as the plateau mechanism** (S-v0 X/F), or "possible only at the most generous bound" (X mode C). W8 is not triggered on this.
2. **Exchange omission: NOT omitted.** Under S_lo the evaporated Cu is 0.5–2 ng, about equal to or larger than the plume's own Cu. Even K_up gives 0.09–0.25 ng, far above the 1% threshold. The spatter → plume Cu source is a real coupling channel and must enter M2 (W7 parcel/source module, conservative exchange).
3. **Cu-branch.** Triggered for X (the leading set's S_lo mass is 0.13 ng in mode C and 0.52 ng in S-v0, both above 0.05). Not triggered for F: its leading liquid sits outside the hot core, at q of about 1e7 W/m². The Cu I imaging branch is therefore run for X in M2.

## Caveats (stated, not tuned)
- One-way: the gas state is sampled where it15 has no liquid.
- Energy-limited, with no conduction, radiation loss or condensation, and the liquid assumed already at T_b. This is an upper bound on the evaporated mass.
- The sheath and recombination terms assume a floating surface in quasi-neutral plasma at T_e = T_i.
- Before 108 ns only a crude bound is available (q at 108 ns × 108 ns).
- The gas times are coarse (11 snapshots).


## Amendment 1 (astra 1217-A, PREREG W2 amendment 1), 09:10. This section replaces the decisions above
The review independently reproduced all three JSONs. Two blockers were fixed: B1, the Cu-branch integral, and B2, the E-kill scope. F1–F5, N2 and N3 were applied. Values below are at solver 528 ns (exp 500), with generous h_ev.

**Cu inventory.** The contemporaneous full-grid plume Cu inventory (∫ρ·tr1 dV) is 1.53 ng at 528 ns. The earlier 0.3–0.7 ng was a source estimate.

| run | capacity K_up | capacity S_lo (S_lo_n) | capacity S_up (no rad) | leading-set mass S_lo | depth S_lo / S_up / S_up no-rad | leading V/A min / top |
|---|---|---|---|---|---|---|
| X mode C | 0.09 ng | 0.50 (0.49) ng | 1.6 (0.91) ng | 0.12 ng | 0.013 / 0.042 / 0.024 µm | 0.031 / 0.071 µm |
| X S-v0 | 0.11 ng | 0.61 (0.59) ng | 1.8 (1.1) ng | 0.44 ng | 0.017 / 0.046 / 0.031 µm | 0.058 / 0.263 µm |
| F S-v0 | 0.25 ng | 2.0 (1.9) ng | 4.7 (3.7) ng | 1.6 ng | 0.073 / 0.139 / 0.135 µm | 0.143 / 0.143 µm |

**Pre-108 ns constant-power extrapolation (not a bound), S_lo:** 0.37, 0.71 and 4.9 ng.

**Leading-set pressure impulse at 528 ns** (informational; mode C already applies it): 0.055, 0.099 and 0.42 Pa·s. As Δv on the top piece's V/A that is about 97, 47 and 364 m/s.

**Defensible wording (adopted for M1).**
- Over the sampled interval (solver 108–528 ns), the registered one-way energy-budget screening finds insufficient mean leading-liquid removal under K and S_lo in all three runs.
- Even S_up stays below the thickness proxy for both S-v0 runs, marginally for F.
- X mode C crosses the thinnest-fragment proxy only under S_up with blackbody irradiation. It does not cross with radiation removed, and never crosses against the highest piece's V/A.
- No categorical rejection of evaporation as the plateau mechanism is claimed. The pre-108 ns exposure is unresolved, and the test is an area mean, not per piece.
- The S_lo conditional evaporation capacity is about 0.5–2.0 ng: 33–132% of the contemporaneous plume Cu. Conservative spatter → plume exchange is retained for M2. W7 replaces the legacy DROP source.
- The Cu-branch is triggered formally for all three runs. For F the trigger comes almost entirely from the unresolved early interval (108–178 ns).
