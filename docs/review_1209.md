# Review 1209: three-way blind review of the bug-fixed S4 model, and the work plan
**Inputs:**
- docs/factpack_1209.md (objective, commander-neutral);
- three independent answers: an independent Claude sub-session, astra (gpt-6.2-astra, high), carbon (gemini-4-carbon, high). Thread links are in docs/astra_reviews.md.
- T075 it10 frames arrived during the review: the near-converged PE model saturates at 150–200 ns; L log-RMSE 0.28 / 0.33.

## Agreement (all three)
1. **The gap to T060 is narrow and has one root.** Bug-fixed PE matches or beats T060 on late light (τ 195 vs 245 ns, exp 182; L730/L300 0.128 vs 0.168, exp 0.107). It trails on:
   - 80–160 ns over-brightness and saturation;
   - about 7 µm of mean σz.

   Cause: about 36% less coupled gas energy (E_gas/E_inc 0.28 vs 0.44). A smaller, cooler core passes through the LTE Cu I emission peak (10–14 kK) during 100–200 ns and dims by 300 ns, which inflates every frame before 300 ns under the 300 ns gain.
2. **Finish T075** (it11/it12), image the converged member, and apply the P2-PE rule strictly: E_gas/E_inc = 0.28 < 0.30 fails rule (a), and rule (b) sends the next mechanism to the user.
3. **Do not run T076 Stage 2 standalone.** Stage 1 already breaks its own Stage 2 saturation gate (n_sat 534 / 404 at 180 / 200 ns), and keeping energy in a compact core makes it worse. nec_esc is kept only as an ingredient of a coupled configuration.
4. **The bound-free parent-ion factor g₀/Q_z** (a correctness fix to Kramers–Unsöld) is worth a zero-hydro imaging probe:
   - expected −10 to −20% at 80 ns, < 10% at 150–250 ns;
   - in the hydro it cuts α1064 to 0.6–0.8×, i.e. less coupling, so it must not go into the hydro alone.
5. **The two-step comparison** (pre-gain L_rad(t) always reported) and the instrument limit (8-bit JPEG LUT, sharp focal-plane cut) stay as declared. **No point-spread-function or gain change to chase σz** (that would be tuning).

## Individual points
- **Claude sub-session:**
  - T_s sits at the cap for ~90 ns. Check that this is driven by real flux, not a cap artefact.
  - ρ_sat at 0.9 T_c is uncertain by ~1.5× (non-ideal gas).
  - The G0wrr convergence of the PE gate is unknown; a truncated G0wrr run to 120 ns would test it.
  - Stop if 80–250 ns parity is not reached in ~1.5 days.
- **astra:** audit the axial momentum at the ablation boundary. PE gives its ejecta a velocity and books the kinetic energy but no momentum (VMOM = 0). Diagnostic first.
- **carbon, rank 1 (new physics):**
  - When p_wall ≥ p_sat(0.9 T_c), P2-PE both clamps T_s and gates the ejecta. That deletes ~87% of the PE energy (2.8 ng, ~10–13 µJ), which is a conservation defect.
  - Thermodynamically, the surface should follow T_sat(p_wall), up to T_c, with Watson L_v → 0; supercritical outflow is possible above p_c.
  - Optionally, inject PE with momentum (directed inflow).
- **carbon, rank 2 (new physics):** post-pulse non-LTE recombination lag in the expanding core, tested offline on saved fields (zero hydro). The earlier v2n ionisation-lag bracket found tens of %, so the prior is moderate.

## Commander synthesis and decision
- **The common lever is energy coupling.** The one candidate that is both physical and parameter-free is to stop deleting the over-cap energy when the wall pressure suppresses boiling, i.e. energy conservation at the surface. This is P2-PE v2, a "pressure-consistent surface closure".
  - **Model:** the surface temperature limit becomes T_lim = max(0.9 T_c, T_sat(p_wall)), capped at T_c; Watson L_v(T_s); ejection at the sonic capacity of the saturated state at T_lim.
  - **Above p_c:** report it rather than extrapolate, i.e. book the energy and flag it.
  - **Governance:** it changes physics, so it needs a PREREG amendment, an astra review, and, under P2-PE rule (b), user approval.
- **Zero-hydro probes run first, in parallel:** g₀/Q_z imaging, offline target replay of v2, momentum audit, offline recombination-lag estimate. Each has a declared stop threshold.

## Plan and timeline (from 2026-12-09 22:15 UTC+8; 64 cores; weekend shutdown Friday night)

| phase | work | cores | done by (UTC+8) |
|---|---|---|---|
| A (0–4 h) | T075 it11/it12 continue. Species and height diagnostics of T075 it10 vs T060 (running). Probes: (a) g₀/Q_z imaging of T075 it10; (b) offline 1D target replay of the v2 closure against the T075 it10 p_wall (energy closure, admitted mass); (c) momentum and energy-flux audit at the boundary; (d) offline recombination-lag estimate. | 16 + 32 + 16 | 12-10 ~03:00 |
| B (4–6 h) | Choose the coupled configuration from the probes. PREREG amendment. astra review (code and physics). One 150 ns G0wr smoke test (E_gas/E_inc ≥ 0.35?). | 16 | 12-10 ~08:00 |
| C (6–30 h) | Racing: 2–3 relaxed Picard iterations of the chosen configuration, plus at most 2 variant members on the spare cores (e.g. ± nec_esc R100, ± g₀/Q_z). Frames first after every iteration. | 48–64 | interim 12-10 ~16:00; converged 12-11 ~08:00 |
| D (parallel to the last iteration) | G0wrr convergence member of the winner, v3 imaging, scorecard, astra review of the conclusion. | 32 | 12-11 ~20:00 |

- **Goal check:** from 80 ns on, at least T060 level: the 80–250 ns L/L300 log-RMSE ≤ T060's (~0.16), mean |Δσz| ≤ 37 µm, shock ≤ 0.10, late-light guards held.
- **Clear stop:** if the energy-conserving closure cannot raise E_gas/E_inc to ≥ 0.35 and clear the saturation at 150–250 ns with shock ≤ 0.10, report the late-light parity, document the early gap as unresolved within single-T LTE + 1D target physics, and stop.
- **ETA:** first decisive coupled result 12-10 ~16:00; goal reached or clear stop 12-11 ~08:00; final confirmation (G0wrr + astra) 12-11 ~20:00, before the Friday shutdown.
