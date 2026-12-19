# T116 independent review 1219-I | F trajectory disposition

2026-12-19 UTC+8 · ws afb7847f · Review of the saved 1219-H production histories, staged sources, tables and logs. No build, replay, job change or code edit.

**PASS the [1219-F trajectory requirements](astra_1219F_review.md#L34), including extended F. No supplemental trajectory replay is needed.** The old site is solid throughout frame 63. I found **2,208 direct site RK records**, covering both stages and both sweeps on every one of its 552 steps. The absent gas-source and thin-wall event rows are expected. The site reopens on the first step of frame 64. This resolves the open evidence question in [T116](T116_report.md#L296). Full G-6 requalification and the 800 ns pairs remain open. M2 uses tier 2 and reports S-v1a as unscored engineering progress.

## 1. The site is present in the production RK log

Raw paths below are under `D:/sim_runs/T116/f_1219h/F_16_64ns/` unless specified. I matched each `G6C site RK` row for r = 12.75, z = 4.625 in **`pluto.2.log`** to the phase-1 step and full time in `wall_epochs.log`. [update_stage.c:227–237](../../pluto/lip/update_stage.c#L227) logs selected sites immediately after States returns and before the Riemann solve, including solid centres. The [selector](../../pluto/lip/lip_glue.c#L323) uses physical coordinates. The staged update, PLM, geometry, source, mapper, guard and floor integrator files match the reviewed sources. The production configuration uses RK2, linear reconstruction and reflecting internal boundaries.

| Frame | Phase-1 steps, inclusive | Site RK rows per (stage, direction) | Internal-boundary bit | Committed site sources | Local thin-wall events |
|---|---|---|---|---:|---:|
| 62 | 26064–26668 | 605 each | All set | 0 | 0 |
| **63** | **26669–27220** | **552 each** | **All set** | **0** | **0** |
| 64 | 27221–27480 | 260 each | All clear | 260 | 260 per stage, radial |

* **Entry.** `wall_epochs.log:80025` records 62.501157908087841 ns, frame 63, eight changes (five covers, three uncovers). `pluto.2.log:53402–53405` shows the preceding step in frame 62. Lines **53406–53409** show (stage, direction) = (1,0), (1,1), (2,0), (2,1) at 26669 with flags 32. Both axial rows give ρ = 1.2039140369171972 and p = 0.101325 in code units.
* **Whole frame.** Lines **53406–55622** contain exactly one such quartet for each step through 63.498189549394645 ns. There are 884 flags of 32 and 1,324 of 33. Each includes `FLAG_INTERNAL_BOUNDARY = 32` (`D:/sim_tools/T110/_pluto_src/PLUTO/Src/pluto.h:211`). Every displayed density and pressure is finite and positive. All 1,104 axial rows have the ambient values above. All 552 rank-2 source commits and matching owner ledger rows exist even though this cell receives no gas source.
* **Release.** `wall_epochs.log:82237` shows frame 64 at 63.500110329188779 ns, step 27221. `pluto.2.log:55623–55626` gives flags 5 in all four records. `source_cell_audit_2.csv:26467–26468` gives the resumed site row and commit. Each of the next 260 source calls including that one matches its commit and owner ledger. The phase-2 record at step 27481 is output at exactly 64 ns, with no extra step owed.

## 2. The two missing CSV signals are correct

I decoded the actual SV1AWAL2 files using [the coordinate maps and row-major mask](../../pluto/lip/wall_move.c#L154). Both H layouts and the old T112 dryF_pc_G wall file have SHA-256 prefix `d598f3fac2bfbdc0`. The table has 801 frames, 108 radial and 233 axial centres, t₀ = 0 and Δt = 1 ns. The three ghosts in `grid.out:7–8` map global (28,21) to zero-based (25,18), local (4,21) on rank 2. The dynamic crater depth is about 1.97–2.02 µm in frame 63 and the crown height is zero. At z = 4.625 µm the [control geometry](../../pluto/lip/init.c#L153) leaves the [VOF mask decisive](../../pluto/lip/wall_move.c#L203). The [nearest-frame selection](../../pluto/lip/wall_move.c#L510) and [phase-1 commit](../../pluto/lip/wall_move.c#L610) give the following stencil.

| Frame | Centre | Radial − / + | Axial − / + | Axial solid run containing j = 18 |
|---|---|---|---|---|
| 62 | solid | gas / gas | solid / gas | 16–18 |
| 63 | solid | gas / gas | solid / solid | 15–20, with a separate solid at 23 |
| 64 | gas | gas / solid | gas / gas | none |

[The source loop](../../pluto/lip/lip_glue.c#L1119) skips a committed solid after clearing its laser and radiation entries. Across all 14,071 evolved steps on this layout the site has 12,914 committed gas rows and exactly 1,157 solid steps. The row-presence test against the mask gives **zero mismatches**. The aggregate source commit marker has a different role from the sampled pending row.

[PLM skips flagged centres](../../pluto/lip/plm_states.c#L375) before it can log a thin-wall flattening. The [thin predicate](../../pluto/lip/wall_move.c#L231) also excludes solids. In frame 63 the radial faces are gas–wall mirrors, while both axial faces are inactive solid–solid pairs. [G-6B fills those scratch states silently and converts them](../../pluto/lip/plm_states.c#L420). The RK log prints the sweep centre, **not** either reconstructed face array. It proves both calls completed through conversion at the old failure site. It cannot prove bitwise equality of the inactive pair by itself. That stronger test belongs to G-6B below. The prior [1219-A diagnosis](astra_1219A_review.md#L52) is consistent with this history.

## 3. Trajectory and ledger checks

* `D:/sim_tools/T116/clock_h.log` confirms the signed ties, retry, invalid proposals, 536-term case and 546 archived partitions. `h_chain.log` records passes for native pairs, geometry, refinement, smooth order, transaction, cold wall, active retry and F. `h_f.py:19–46` stages the production build, clears replay and fixture options, selects four sites and starts from the T113 dump-17 inputs. Both runs used NEC_LIMIT = BD_ON = 0, matching input binaries and matching hashes for all six table files.
* Both exit codes are zero. The 16×1 history reaches 64 ns uninterrupted. The shifted 15×1 history reaches 50 ns at step 18004. In each, the (22,3) source rows bracket 42.51152 ns, (23,3) commits at step 13682, 42.84279431374754 ns, and (63,5) brackets 45.13 ns at 45.129317292933848 and 45.131469315855483 ns. I checked each sampled row against its commit and owner ledger. All 31 terminal rank summaries give zero rejections, table-edge, below-range, retry and depth counts. The 213 [parabolic timestep cap hits](../../pluto/lip/main.c#L600) reported on each 16-rank summary are a shared timestep count, separate from source rejections.
* The only new common checkpoint is dump 18 at step 15244, 44.998807861899735 ns. Both ten-field DBLs are finite and byte-identical (SHA-256 prefix `402d1ff5ba00ad5f`). For the 1,834 completed source calls before that checkpoint, steps 13410–15243, times and dt match. Summing the signed differences of all owners with math.fsum, the maximum cumulative difference per observed or booked column divided by the larger layout's gross absolute column sum is 4.50e−17 or less. Empty columns agree exactly. The first differing full phase-1 time is at step 15509. Dumps 19 and 20 cannot extend the bitwise comparison.
* Every owner has a row at each evolved step. The accepted counts are 41,602,849 and 19,807,662. Rejected attempts and endpoint/range counts are zero. All booked gas/opposite entries cancel exactly. Summing observed and negative booked terms together, the largest absolute cumulative residual divided by gross gas transfers is 9.7762e−14 (16 ranks, axial momentum). The maximum reported remap residual is 2.939e−16, with zero created, failed-route or conversion counts. The aggregate source test does not certify a full-domain per-step balance or reconstruct every compensated clock.

## 4. Scope of the pass and remaining work

The [trajectory rows of §5](astra_1219C_G6C_spec.md#L101) are satisfied. **No short replay from dump 20 or 25 is needed for those rows.** If isolating the separate inactive-face test, this history's dump 25 at step 26668 is immediately before the switch. Its site is ambient and the actual switch has already been observed. Use a restart-compatible checkpoint and matching wall history for any such diagnostic.

| Remaining gate on the final common build | Evidence still required |
|---|---|
| [G-6A/B/D](../../docs/PREREG_v0.md#L1567) | Reconfirm both Cu bounds through the maximum stage count, near-pure transport, stage conservation, smooth order, rollback and fatal flushes. Complete X dump 33 to ≥90 ns. The earlier T115 X was only at 84.44857 ns on inspection. Superseded T112 histories cannot qualify it. |
| Inactive faces | Verify identical valid scratch states after mirrors on and off a **genuinely shared** solid–solid face in both RK stages, plus active flux and timestep identity where no such pair exists. [T115](T115_report.md#L17) already demonstrated the local axial pair on two radial layouts. Moving a radial cut cannot split that axial pair. Use a supported cut normal to the pair or another frame-63 solid–solid face actually crossing a supported cut. Check unchanged active states, traction, work, flags, owned U and ledgers. |
| [G-5 and inherited G](../../docs/PREREG_v0.md#L1540) | Repeat G-1 guards, cold expansion and G-4 edge/residence reporting, diffusion slab and smooth fixed/adaptive tests, stage times and caps, rollback, F triplet, 1–4-solid and saved X stencils in both orientations and speeds across layouts (flux copies ≤1e−14), high-kinetic endpoints, unique owner audits and trace-Cu test. Verify common table hashes. |
| [B/E, restarts and balances](astra_1219C_G6C_spec.md#L105) | Same-build disabled identity, thick/thin static, flux, work and speed limits, piston advance/retreat at both cadences, cylindrical and annulus convergence, geometry and Cu checks, switch and native split restarts. Document remap ≤1e−12, step ≤1e−10, cumulative ideal ≤1e−9 and PVTE ≤1e−6, with zero invalid acceptances, missing transfers, spurious creation or genuine conflicts. Retain preflight and topology evidence. |
| Production pairs and scoring | After requalification, fresh 800 ns control in write mode and X_mC, X_pc and F_pc dry reads on that stream. Complete the amendment F control-history and straddle audit before scoring. The T116 short dry restarts have replay off and precede parcel onset. They cannot qualify the production pairs. |

[The registered M2 disposition](../../docs/PREREG_v0.md#L1594) stands. A concise status is “Both corrected F restarts reached 50 ns. The 16-rank run continued to 64 ns and passed both RK stages across the former frame-63 failure. X and full common-build qualification remain open. S-v1a is unscored.”
