---
id: T077
title: P2-PE v2 race, pressure-consistent energy-conserving surface closure; thin NEC vs nec_esc R100; pwall-relaxed Picard from T075 it10
owner: codex
status: running
started: 2026-12-09T22:21:31+08:00
depends: [astra review 1209-B]
priority: top (user target: results by 2026-12-11 08:00 UTC+8)
---

## Steps
1. **Now:** build `D:/sim_tools/pluto_lip/build_v1x7` from ws (74c3611f or later) with exactly the v1x6 flags. Run the C kernel tests and the full pytest.
2. **On `handoff/to_codex/T077-go.md`:** run `configs/batches/T077.yaml` (ONE member, pe2_thin_G0wr, 16 ranks) through the T075 per-iteration convergence driver (it11 鈫?it13; stop early on the T075 criterion: absorption < 5%, mass change < 10%, pwall_rel_l2 < 0.10).
   - **Check before MPI:** target_source.bin contains `mdot_pe` and `T_pe`; pluto.ini has NEC thin / trap as in the batch.
3. **After every iteration, frames first:**
   - v2 quick look (v2_rim, tables v1d_kz, or v1e_kz_R100 for the R100 member, +28 ns, 16 workers);
   - `plot_frames_t065.py --tag T077it<N>_<member> --members "T060鏃?..." "T075 it10=..." "<member>=..."`;
   - shock_track and scorecard_p1;
   - push, and hand off T077-it<N>.md at once. Also report E_gas_abs/E_inc, PE mass (target / admitted / suppressed), source_meta pe_blocked, Picard residuals.
4. **Cores:** the T075 it11/it12 tail and the diagnostics may finish on their own. When cores free up, Claude will assign the G0wrr member of the leading variant.


## Amendment 2026-12-10 04:40 UTC+8 (astra 1209-C)
- T077 is a thin-NEC single-member run: R100 is deferred (astra 1209-A NO-GO on T076 Stage 2). It is judged against T060 and T075 by the PREREG 'P2-PE v2' rule, not as a two-member race.
- Iterations go through the external per-iteration driver `D:\sim_tools\T075_ops\run_picard.py`, one iteration per slice. Archive each iteration's driver log and its convergence check (pwall_rel_l2, tau_rel_l2) under results/T077/it<N>/ so the scored iteration is reproducible.
