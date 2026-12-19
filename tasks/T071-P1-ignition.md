---
id: T071
title: P1-ignition, bug-fixed adopted model with the v1m two-temperature breakdown; same-configuration Picard (C v1d_kz, B v1d_b, C G0wrr)
owner: codex
status: running
started: 2026-12-06T20:13:24.7092702+08:00
depends: [T070 it4 archived]
milestone: D2
est_time: each Picard iteration ~6-7 h if the plasma ignites (G0wr, 16 procs) / ~12 h (G0wrr, 32 procs); up to 3 iterations
priority: high (PREREG_v0 'P1-ignition'; user approved 2026-12-06)
---

## Background
T070 it3 showed that the bug-fixed LTE model does not ignite. With the cap fix, the Knight vapour leaves at 4700 K with α1064 ≈ 3 m⁻¹. Earlier ignition came from the super-critical cap-bypass bug.

The user approved enabling the pre-registered v1m two-temperature avalanche breakdown (BD_ON, already compiled in v1x5: NTRACER = 2). The case `configs/cases/v1rsxgbd_high.yaml` is v1rsxg plus `plasma.breakdown_2t: true`. Everything else is as in T070: build v1x5, tables v1d_kz / v1d_b.

## Steps
1. After T070 it4 is archived, run `configs/batches/T071.yaml`: three members in parallel, 16 + 16 + 32 cores, total load ≤ 72 including T069. Check pluto.ini: BD_ON = 1.
2. After each iteration, report per member, as for T070:
   - target-model vs PLUTO absorbed energy;
   - vaporised mass and its change;
   - **plus** E_gas_abs, E_inc and E_esc at 800 ns;
   - the axial shock at 100 / 200 / 300 ns;
   - the peak gas T at 60 and 100 ns.
   Hand off after the first iteration (T071-it3.md) and after each later one.
3. **Criterion:** stop a chain when absorption is within 10% AND the vaporised-mass change is < 10%; otherwise stop at it5 and report it4/it5. The G0wrr member stops at the iteration where C_G0wr converged.
4. Image the final iteration of every member with `--t-offset-ns 28 --series high`:
   - C members with `configs/imaging/v3_rim_kz.yaml` and tables v1d_kz;
   - the B member with `v3_rim.yaml` and v1d_b.
   Then run peak_lift. Report the T069 metric set plus the shock log-RMSE against Fig. 3d.
5. Archive and write tasks/T071.report.md with the handoffs. Do not interpret.

## Acceptance
- Runs reach 800 ns; the source tables cover 0–800 ns; BD_ON = 1 is in every pluto.ini.
- SHA-256 archive.
