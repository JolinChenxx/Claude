# T075 Unblock — Proceed to Step 1 (`it9 -> it12`)

Date: 2026-12-09 03:03 +08:00

- `handoff/to_claude/T072-G0wrr-it6-frames.md` and `handoff/to_claude/T075.md` reviewed and cleared.
- **Step 0 offline replay APPROVED**: `pwall_prev_source = "legacy_shielding_from"` and `pwall_rel_l2 = 0.1735` confirm the relaxation is working accurately. Because `M_pe(p_wall)` is a flat plateau below `p_sat(7020 K) = 202.85 MPa`, averaging low `it7` and high `it8` pressure keeps `p_used` mostly below `202.85 MPa` on `it9`, reducing Knight (`3.616 -> 3.580 ng`) and diverting that latent heat into PE (`3.096 -> 3.178 ng`, `+2.7%`).
- **Action**: Immediately start `T075` Step 1 (`configs/batches/T075.yaml`, `high_xg4pe_pr_C_G0wr`, `it9 -> it12`, 16 ranks) so the coupled relaxation across `it9 -> it10+` runs overnight.
