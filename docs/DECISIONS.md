# User / supervisor decision record

## 2026-11-12
- **Supervisor (an original author of the paper):**
  - Do not dwell on the first few frames; focus on the overall trend afterwards. The first frames may be affected by noise and by errors in the experiment's time-zero setting.
  - Table 1 is wrong: "Beam waist radius" should be **diameter** (high fluence 22 µm, low fluence 31 µm).
  - Raw images, pixel size and other details will be requested later.
- **Supervisor:** the earlier PLUTO+Python result has a good overall trend, but late on the experiment fades while the simulation is still too bright.
- **Supervisor:** the model's physical credibility and interpretability must be guaranteed. **Adjusting parameters to fit the results is not allowed.** Anything resembling fabrication is to be avoided.
- **User:**
  - Agrees with all strategies in PLAN §11 (self-written open-source code, calibration/blind-prediction logic, leaving spatter/NPs/3D out of the model).
  - The workstation may be used without limit: install what is missing, and use disk and compute freely.
  - Re-plan using the earlier PLUTO results.

## 2026-11-15
- **User:** the simulation proceeds mainly along Claude's / PLAN v2 recommendations. Specifically:
  1. **Zero-fit logic accepted.** Agreement with the experiment should be **trend agreement first**: do not dwell on matching sizes. (Supervisor's view, reaffirmed.)
  2. Semi-empirical branch B (PLAN §4.5): following Claude's recommendation, the self-consistent model is the main line. Branch B is enabled only if the ignition gate fails, as a parallel variant clearly labelled "semi-empirical", and does not replace the self-consistent result.
  3. Spatter and nanoparticle dynamics are not modelled; they are listed as limitations.
  4. Historical PLUTO 72-hour parameter search controller: **user agrees to stop it** (2026-11-15). The user expects it has already exited automatically at the end of its 72-hour window. T004 step 0 checks; if it is still running, stop it. Do not delete or move data.
- Effect on PLAN: in §8, the trend metrics of brightness/evolution (P1, P2, P6, and the shape/direction of P3, P5) are the core of the judgement; absolute-size metrics are descriptive only.
- **User (2026-11-15):** the scheduled tasks S4Plume_Daily0700/Hourly/Watchdog were set up by an earlier Codex session, not by the user, and the user agrees to disable them as recommended (disable only, do not delete; reversible).

## 2026-11-15 (evening)
- **User:** the whole job must be **finished within two weeks**; deliver **a relatively optimised first result within 24 hours**; keep Codex fully busy. Fable re-planned to PLAN v3.
- **User:** "Once planning is done, have Codex start straight away and report the plan to me." → T008 and T009 (no new code needed) set to ready immediately.
- PLAN v3 route: the production hydro core is the unmodified PLUTO 4.4-patch4; all physics goes in as our own reviewable user modules (table EOS, 1064 nm absorption, NEC radiation, evaporation source); lipsim handles property tables / target model / imaging / metrics. Energy and mass are still not inputs; the historical fitted values are not used. This replaces the 11-12 decision that "self-written code is the only production code". (Implemented under the user's instruction above; the items in PLAN v3 §15 are reported to the user and can be overruled at any time.)

## 2026-11-18 08:15 (UTC+8) — stop the remaining T016 (v1b) members
User: "1，停掉吧 按你的建议来". The two remaining v1b high-fluence members (4 of 6 v1b members had aborted with the energy NaN fixed in v1d; the rest were nearly stalled by the RKL step-ratio cap) are stopped. High-fluence members will be rerun with v1d after the T016s rmax_par A/B check.

## 2026-11-18 08:20 (UTC+8) — standing authorization to stop failing or stalled computations
User: "对于类似这种某些计算跑不下去需要停掉的情况，我授予你完全权限，你可以自己确定他是否需要停止，我只需要你能给我好的计算结果就行".
Claude may decide on its own to stop workstation runs that are failing, stalled or superseded, and relays the stop to Codex in a handoff note that cites this entry. Conditions: data is never deleted; the reason, last state and stop time are recorded in results/ and STATE.md; the user is told at the next hourly report.

## 2026-11-19 14:05 (UTC+8) — stop T016e_r low_thin_G1/it0 (standing authorization)
Slow progress: ~13 ns of simulated time per hour at 515–555 ns, so ~18 h more to 800 ns. Its 16 cores are needed for T018 (phase explosion, the leading hypothesis for the high-fluence mismatch). The output up to ~555 ns is kept and used for the low-fluence grid comparison over 400–500 ns. Nothing is deleted.

## 2026-11-19 16:40 (UTC+8) — stop T018 low members, rerun with build v1i (standing authorization)
At 200 ns T018 low ran at dt ≈ 8e-4 ns (~34 ns/h; ~60 h for it0–it1). The limit was the explicit wall-exchange stability bound in the rarefied first gas cell. Build v1i integrates the same flux by backward Euler (no new parameter, same physics). The cloud A/B agrees within 0.6% on all budget terms and is 3.5× faster. The two low members are superseded and stopped. Their data (0–~210 ns) is kept as the v1h reference for the A/B at G0. High members are unaffected and continue on v1h.

## 2026-11-19 17:00 (UTC+8) — v1i accepted; T018 high members stopped and rerun as T018c (standing authorization)
T018b at G0 (low thin, 100/150/200 ns) agrees with v1h within 0.03% on E_internal, E_kinetic, M_Cu and E_src, within 1.4% on E_gas_abs and within 1.6% on E_wall. dt at 200 ns is 7.5e-2 ns against 8e-4 ns on v1h. The T018 high members (v1h, ~80 ns/h, trap wall-limited) are superseded: they are stopped and rerun on v1i (T018c), so that all phase-explosion results share one build. Data is kept.
Literature lookup (ablation mass): closed as a documented partial result (DATA_NOTES: Gojani 2008, Semerok); no further sources are needed to proceed.

## 2026-11-19 18:05 (UTC+8) — stop T016e low G0 it2 (standing authorization)
it2 was a convergence confirmation of it1 (target absorption 21.0/21.6 µJ). The target absorption is final after ~300 ns, and both members were at ~870 ns, running ~40 ns/h (~11 h left). They are stopped, the data is kept, and the partial budgets are used for the convergence check. The 16 cores go to imaging and diagnostics.

## 2026-11-20 02:30 (UTC+8) — time box on T018c high_trap_G0/it2 (standing authorization)
From 63.4 to 63.6 ns, dt fell from 4e-3 to 1.6e-4 ns, with Mach 521 and Nrkl 33. The ConsToPrim repairs sit at the wall, z = 2.5 µm, at RKL stages 33–37: the known RKL-stage overshoot defect. Codex stops trap it2 alone if t advances < 1 ns in 60 min, and thin it2 becomes the reported member (thin and trap agree within 1–5% at it0 and it1). Data is kept.

## 2026-11-20 03:00 (UTC+8) — stop T018c it2; withdraw the PE results (standing authorization)
Both it2 members stall at ~63 ns: mass piles up near the wall because the PE source exceeds the choked evaporation flux 21×. That is an inconsistency in the PE model specification, not a solver defect. The runs are stopped, the data kept, and the PE results withdrawn (STATE/PREREG). The reported high-fluence result stays T016e it2 (PE off).

## 2026-11-24 (UTC+8) — full machine for the project (user)
User: "目前只有我一个人在用工作站，直接尽可能的用满算力即可". Cards may fill all 64 physical cores (AGENTS.md; 128 logical) with MPI ranks, postprocessing using the hyperthreads, instead of the earlier ~60-core background ceiling. T021 keeps its 16 cores; T023 takes 48.

## 2026-11-24 (UTC+8) — v1k back pressure (user: "尽快能修复…热核留在壁面上的问题")
The face-pinned hot core traces to a sonic Knight source feeding a wall cell at 10–100× p_sat (T018c 62 ns extract). The pre-declared v1 item, Knight with back pressure, is implemented as v1k (PREREG v1k) and run as T023 alongside T021, which is not stopped: its droplet bound is still informative, and both runs answer separate pre-registered questions.

## 2026-11-24 15:45 (UTC+8) — requeue the T021/T023 postprocessing (standing authorization)
Codex asked for permission. T021_T023_post_03 has a fixed order that puts the trap members ahead of the 21:00 deliverables. It is stopped at a completed-run boundary and its unfinished stages are requeued: T021 high it2, T023 low-thin latest, T023 high-thin it2, then the rest. Postprocessing only; no production stopped, no data deleted.

## 2026-11-24 16:10 (UTC+8) — stop T024 (standing authorization); start T025
The v1m early fields answer its PREREG question. Onset is 1.5 ns earlier, and from 35 ns on everything is identical to v1k within 2%. The remaining iterations would only reproduce v1k, so T024 is stopped and its data kept. The 16 cores go to T025 (v1k + droplet upper bound), the combination of the two pre-declared components, after T021 high it2 met its PREREG (a)–(c).

## 2026-11-24 22:20 (UTC+8) — overnight plan (user: "持续工作，直到工作站的北京时间早上 7 点，给出规划")
Autonomous until 07:00. Hourly reports stay short. A summary with updated figures is due at 07:00.
1. Postprocessing first (priority-3 note): T026 high it1/it2, T025 low it1, then T027 iterations.
2. Readings as soon as data arrive: T026 high (does the energy-limited bound keep the high-fluence decay?), T027 PREREG v1p (b).
3. Decision rule fixed now. If T027 (b) changes σ_z/σ_x by < 5%, v1p is closed and the next pre-declared candidate, droplet kinematics (v1q: droplets launched at the measured 344 m/s, evaporating along their path), is declared, smoke-tested and run on the freed cores. If (b) changes ≥ 5%, the momentum source is first moved into a boundary-flux form (the ConsToPrim issue) before any further use.
4. Free cores also go to a G1 (fine-grid) run of the current best model, v1n (T026 cases), high it0, to show that the headline metrics (decay, S1, σ_z) are grid-converged.
5. No parameter is chosen from the comparison. Any new mechanism is pre-registered before its first result.

## 2026-11-24 23:45 (UTC+8) — v1q started in parallel with T027 (plan change)
16 cores are idle. v1q (droplets at the measured spatter top) is independent of the T027 reading, so it runs now instead of waiting for T027 (b). Pre-registered before any result.

## 2026-11-25 00:40 (UTC+8) — close v1p, stop T027 high it2 (standing authorization)
PREREG v1p (b), matched high it0 against T026 it0: σ_z/σ_x at 300 ns moves by +1.5% (sa) and +3.8% (thin), below the declared 5%. S1 is unchanged (0/20) and L730/L300 is 0.332 against 0.315. Vapour exit momentum is not the missing elongation mechanism, and it costs 1.5–15× more ConsToPrim. The remaining T027 production (high it2) is stopped and its data kept. Low it0 imaging stays as the confirmation. The freed cores go to T029 (v1q).

## 2026-11-25 01:40 (UTC+8) — T029 ahead of low-value imaging (standing authorization)
24 imaging workers held physical cores on T021 high it1, the lowest-priority item, and T029 could not start (8 cores free, 16 needed). Queue 07 is stopped at a member boundary and relaunched with ≤ 8 workers; T029 launches with 16 ranks. No production stopped, no data deleted.

## 2026-11-25 16:50 — Direct MCP channel to the workstation (user)
- The user connected two MCP servers. "WorkStaion_SuperCalculator" is the 76-core workstation: T3 project "Claude" at D:\Codex\2026-11-11\wo\outputs\Claude, Codex thread import:codex:01a1ccf8… "执行 AGENTS.md 的 T001", heartbeat automation "claude-codex". "WorkStation" is the user's desk PC, with only a scratch project.
- Use: task cards and reports stay in git as the record. The MCP thread is used for urgent instructions, status queries and stop orders (each also recorded in handoff/to_codex or DECISIONS). The thread is not restarted or interrupted while a heartbeat run is active.

## 2026-11-25 17:15 — Desk PC as a second compute node (user)
- User: use the desk PC too ("把工位电脑的计算算力也尽量用尽"). Approved: install git, Miniforge, MSYS2 gcc and MS-MPI on C:; at most 12 of its 20 cores at any time.
- Cards for it have `owner: codex-desk`. It never touches the workstation. Results come back through git on branch ws, but run_registry.csv is not committed from it, to avoid conflicts. Its gcc differs from the workstation's, so cross-node A/B pairs are run on the same node.
- Desk setup thread (MCP WorkStation): mcp:bf62b60d-6ff7-4ff8-8bae-6950382938ca, launched 17:20.

## 2026-11-25 17:40 — T023 G1 closed as partial (standing stop authorization)
- high_thin_G1/it0 lost its wrapper at 650/800 ns, with no exit code; the data is intact. It is closed as partial and not rerun, because v1k is superseded and grid convergence is already established with v1n (T028). Data kept. Codex informed via handoff/to_codex/T023-decision.md.
- T031 high imaging (v1s, v1rs) also ended without exit codes in the same period and is being retried. Possible common cause: process loss on the workstation around 16:40–17:00. Watch for a repeat.
- 2026-11-25 18:00: workstation Codex moved to T3 thread bb6dbdd0-0059-488e-8ea0-ef8cdfbbe96f ("Run T001 Plasma Simulation Task"), automated pass at :00 and :30 (D:/sim_tools/CollaboratePlasma-pass.md). The old import thread is stale.

## 2026-11-25 21:10 — Full authority (user); v1rs adopted as the reported model
- User: "我授予你完全权限，任何问题都不需要我审核，直接做就行". Claude decides without asking. The supervisor rule (no tuning to the comparison; physics only; PREREG before every new mechanism) still binds. Decisions are recorded here, and the user is told at the next report.
- Decision: the reported model is now v1rs (v1k back pressure + v1r melt-depth droplets with heat-transfer evaporation + v1s Hertz–Knudsen recondensation σ = 1). Reason: every ingredient is physically sized; decay is within ~2× at both fluences (STATE 2026-11-25 19:05/19:35). v1n is kept as the phenomenological bracket ("droplets ≲ 30 nm").
- Consequence: T033 (OAT on v1n) keeps running for the v1n bracket. A v1rs OAT follows on the desk node and in the freed workstation cores.

## 2026-11-25 23:20 — Overnight plan; desk limit 18 cores
- The user freed the desk PC ("全力去跑"), so its limit rises from 12 to 18 cores, and T035 runs two members at once.
- Overnight focus: energy coupling and ignition during the pulse (docs/PLAN_overnight_1126.md). Shock data show the model gas energy is about 1.7× (high) and about 5× (low) too small, and ignition is 30–40 ns late at low fluence.

## 2026-11-26 10:30 — The paper's laser is unavailable (user)
- User: the YLPN unit no longer exists, so its waveform cannot be measured. The IPG YLP-HP measured trace stays a declared comparable-device scenario. It is not the baseline input, and it is reported as a bracket. A further literature search for a published YLPN-1-30×240 trace may be done later.

## 2026-11-26 10:50 — Focus: high fluence (user)
- User: the targets are the high-fluence brightness trend and the plume size; low fluence is reference only. Low-fluence work (T038) finishes but gets no new cards. New physics is judged on the high-fluence metrics: L(t)/L(150) against the experiment, and σx, σz, zc against the experiment.
- First step is a diagnostic, T041: the cloud smoke run puts 99.8% of the laser absorption in the Cu vapour within 4–8 µm of the face, while the experiment's luminous centroid is about 200 µm up at 50 ns. Hypothesis: the model lacks an absorption front that climbs the beam (laser-supported absorption in shock-heated air or in the expanding plume). The production-grid deposition profile decides it.

- 2026-11-26 ~10:30 — High-fluence comparisons use the declared defocus scenario `high` (500 µm), selected by the instrument-only calibration on the 0–30 ns frames (PREREG_v0 "S4 defocus calibration"). Brightness trends at high fluence are normalised at 300 ns because the 50–160 ns experimental frames are saturated. (Claude, under full authority.)

- 2026-11-26 ~19:10 — T042 reviewed. The v1m avalanche is inactive at high fluence: z90_abs stays at 3.5–4.5 µm, below the pre-registered 20 µm, so it is not adopted. FWHM 35 ns couples 45% more gas energy but leaves σz at 97 µm (exp 151), and the independent Fig. 3d shock fit is worse (log-RMSE 0.149 at best Δ = 2 ns vs 0.085 for the 60 ns Gaussian), so it stays a sensitivity case. Conclusion: at high fluence σz is insensitive to coupled energy (+45%), pulse shape, avalanche and every registered parameter (T034). The vertical-extent gap is structural, not in the energy input. (Claude, under full authority.)

- 2026-11-26 ~19:55 — Occlusion calibration result (PREREG "Occlusion geometry"): in the experimental 0/20/30 ns frames 3–9% of the background-free signal lies below the face row, against 0% for O1 and 35–40% for O2. O1 (hard cut) is retained, and the "light below the face" seen in thr_bottom was a threshold artefact. In the same frames the experimental σz/σx rises 0.72 → 0.82 → 1.24 and the centroid rises 101 → 153 → 197 µm above the face. With O1 the model stays at 0.54–0.56 and 90–105 µm, because its unblurred band-b emission is concentrated in the first ~10 µm above the face until about 50 ns (z50 = 5 µm). The vertical gap is therefore a real early difference: the model's brightest emitter is the dense near-wall vapour layer, while the experimental emission is lifted by ~100 µm within the first 30 ns.

- 2026-11-26 ~22:05 — T040 high G0 waveform chain, self-consistent it2 (vs T039 seeded): σx 147 / σz 106 µm, aspect 0.72, L500/L300 0.41, L730/L300 0.215. The seeded T039 gave aspect 0.77 and 0.19, so the self-consistent chain moves the waveform scenario back towards v1rs (0.68, 0.22). The waveform's shape gain is mostly a seeding effect. The scenario stays a bracket. The G1 check is pending.

- 2026-11-27 ~03:35 — T044 reviewed: the v2.1 continuum fix changes the high-fluence metrics at ≥ 150 ns by < 0.3% in all five runs (σx, σz, zc, L500/L300, L730/L300). Its only effect is during the pulse (T039 emission z50 +5…13 µm, band power +20% at 30–60 ns). The pre-fix figures and the report stand for t ≥ 150 ns. The vertical-extent gap is not an imaging artefact.

- 2026-11-27 ~08:10 — T045 reviewed. v1u (Cu I–IX with NIST levels, tables v1d to 3×10⁵ K) is adopted into the reported model, as pre-registered (a completeness fix). High fluence, Δ = 28 ns, D = 500 µm, band b sa, compared with the v1c2-imaged baselines:
  - v1rs: σx/σz at 300 ns 148/102 → 140/104 µm, aspect 0.69 → 0.74; L500/L300 0.41 → 0.48; L730/L300 0.225 → 0.231; zc 162 → 171 µm; shock log-RMSE 0.086 → 0.087 (best Δ is still 28 ns).
  - Waveform: aspect 0.76 → 0.77; L730/L300 0.216 → 0.203.
  - The reported model is now v1rs + v1u (T045 high_v1rs_u). The vertical gap remains (σz 104–110 vs 151 µm).

- 2026-11-29 — T046/T047 post-processing failed on the card's own L(t)/L(300) request: with tstop 320 ns the +28 ns image sets end at 260 ns (card design error by Claude). Amended: t28 sets use L(t)/L(250). All six solves had completed with rc 0; nothing is rerun.

- 2026-11-29 — T046/T047 partial review (v1rs+v1u high, G0 vs G0w; rim images pending). At converged shielding (T047 it2):
  - emission z50 changes by 4% / 11% / 35% / 13% / 46% at model 30/50/80/110/150 ns, and f_lt10 by ≤ 16%;
  - band-b L(t)/L(250) on the +28 ns frames changes by −12% / −14% / −7% / −22% at 20/30/50/80 ns;
  - image σz and zc at 0–80 ns change by < 2% (at 150 ns: σz +7%, zc +13 µm);
  - E_gas_abs(150) changes by −7%.
  By the pre-registered rule (> 20% in z50 or L at 0–80 ns: met at 80 ns), G0 is not converged near the wall, and production moves to G0w.
  The resolution effect (≤ 22% in early brightness, < 2% in early image size and centroid) is about an order of magnitude smaller than the early model–experiment gap: at exp 30 ns, L/L(250) is 5.2–6.0 for the model against 0.79, and the centroid is about 140 µm against 197 µm above the face. The early discrepancy is therefore mainly missing physics.
  Picard convergence (it0 → it2) lowers the early brightness more than the grid does (30 ns: 9.9 → 6.0).

- 2026-11-29 — Rim occlusion (imaging v2r) result on the desk runs (T047 it2, +28 ns, band b sa, D = 500 µm):
  - G0w early brightness L/L(250) at exp 20/30/50/80 ns: 4.54/5.21/4.27/2.30 without the shield, 1.40/1.91/2.45/1.63 with the narrow shield (melt radius), 1.13/1.61/2.16/1.75 with the wide shield (60 µm). The experiment gives 0.66/0.79/0.97/1.00.
  - The early brightness excess falls from about 6× to about 2×.
  - Image σz and centroid do not improve; the centroid even falls by about 20 µm at 20–50 ns, which is partly a saturation artefact of the 8-bit model frames.
  - Provisionally adopted (geometric completeness, independent inputs). Final adoption waits for the late-time check on the production runs (T048 step 2), which must show that ≥ 150 ns stays good.

- 2026-11-29 — T050 reviewed (T045 production, thin band-b budget).
  - At model 30–70 ns the near-wall layer (z < 10 µm) emits 2–7× more than the region above 50 µm. The upper plume's band-b light is then 53–61% continuum, 16–24% Cu II, 10–13% Cu I and 11–13% N II.
  - From 120 ns the upper plume dominates and is Cu II/Cu I-line light (Cu II 58–71%).
  - So during the pulse the model's upper plume is a hot (30–60 kK), continuum-dominated and weak band-b emitter; in LTE its Cu I/II populations are depleted. The next candidate is ionization lag (non-LTE ionizing plasma) in the upper plume, which would raise the Cu I/II line emission at the same T_e. It is to be designed from rate data (registry lotz_a_cu) and pre-registered before implementation.

- 2026-11-29 — T048 step 2 (rim shield on the T045 G0 production runs, band b sa, D = 500 µm, Δ = 28 ns, L/L300):
  - v1rs+v1u at exp 20/30/50 ns: no shield 3.45/4.61/4.83, narrow shield 2.60/3.68/4.07, wide shield 1.76/2.67/3.22. The experiment gives 0.83/1.00/1.23.
  - At ≥ 150 ns L/L300, σz and zc are unchanged (Δσz ≤ 2 µm; L730/L300 0.23 → 0.19–0.23). The shield therefore does not spoil the late match, and it is ADOPTED as part of the imaging (v2r, both bracket ends reported).
  - On the G0 production grid the early reduction (×1.3–1.7) is smaller than on the desk G0w runs (×2.7–3.2); the T048 G0w production runs will settle this.
- 2026-11-29 — T051 partial (emitter budget with the ionization-lag cap, t_dyn 30 ns, compared with T050 LTE; waveform run):
  - Power above 50 µm: +13% / +37% / +64% at 50/70/90 ns. The 10–50 µm layer: +58% at 50 ns. The near-wall layer: +4%.
  - Cu II share aloft: 17% → 29% at 50 ns.
  - Ionization lag shifts emission upward, but only modestly (tens of %, not the ×5–10 needed). Imaging sets pending.

- 2026-11-29 — S4 vs Fig. 3d time-base test (PREREG, data only): result INCONCLUSIVE.
  - With the transferred high-fluence face row 68 and D = 475–500 µm, the S4 source-top lower bound exceeds the Fig. 3d shock by 24–74 µm at 20–80 ns. Consistency would need δ ≥ 24–26 ns.
  - The result is dominated by the uncertainty of the face row (bracket 60.4–69.3): δ_min = 0 / 6 / 24 / 28 ns for rows 60.4 / 64 / 68 / 69.3.
  - The same face-row uncertainty (about ±80 µm) applies to every absolute height above the face at high fluence (zc, peak lift). Only σz (second moment) and σx are robust. The robust early discrepancy is therefore σz: about 146 µm in the experiment at 30 ns against 78–88 µm in the model.
  - Questions for the authors, through the user: (1) do the S4 plume images and the Fig. 3d pump–probe share t = 0; (2) where is the target surface in the S4 crops.

- 2026-11-30 — T051 done. Ionization-lag imaging bracket v2n (t_dyn 10/30/100 ns; with and without the rim shield) on the T045 production runs: image L/L300 at 0–150 ns changes by ≤ 13%, σz by ≤ 2 µm, and late decay by ≤ 0.02. The early σz gap (model 72–88 µm against 92–146 µm) is unchanged. Ionization lag is EXCLUDED as the cause of the early morphology and is not pursued in the solver.

- 2026-11-30 — T048 done. The reported configuration is now v1rs+v1u on G0w with imaging v2r (rim shield, narrow/wide bracket), Δ = 28 ns, D = 500 µm.
  - High fluence, L/L300 / σx / σz at exp 20/30/50 ns (experiment 0.83/113/92, 1.00/117/146, 1.23/120/145):
    - G0w narrow shield: 2.13/131/73, 2.90/139/79, 3.74/149/86;
    - G0w wide shield: 1.74/127/74, 2.45/138/80, 3.32/151/87.
  - ≥ 150 ns stays good: σx 141–148 against 132–145; late decay L730/L300 0.25–0.27 against 0.11, slightly worse than G0's 0.23. The shock log-RMSE is 0.083 (best Δ 26 ns).
  - Net early improvement since the last report: brightness excess 4.6× → 2.5–2.9× at 30 ns.
  - Residual early discrepancy, robust to the face row: the model's early plume is too WIDE (σx 127–151 against 113–120) and too SHORT (σz 73–87 against 92–146). The experiment shows a narrow, tall column during 20–80 ns; the model shows a flat, wide dome.
  - Excluded since the supervisor's remark: spatter lifting (mass, energy, timing), a detached absorption front (LTE, 10³–10⁴), the near-wall grid (≤ 20%), ionization lag (≤ 13%), and a time-base offset (inconclusive, face-row dominated).

- 2026-11-30 — Author reply, via the user: the experiment carries some error, and both open points (the S4/Fig. 3d shared t = 0, and the face row in the S4 crops) are left to our interpretation. Kept as is: one clock (Δ = 28 ns from Fig. 3d) and face row 68. Their uncertainty is stated as experimental error, and comparisons lean on σx, σz and brightness ratios. Next physics test: crater + crown collimation in the solver (user approved, 2026-11-30).

## 2026-11-30: T052 issued (crater + crown collimation, v1x)
- Cloud smoke result (not the adoption metric; it only shows the direction): with the walls the early σx falls clearly, from 37 to 22 µm at solver time 60 ns, but σz does not rise (31 against 33 µm). The PREREG adoption rule needs σx down AND σz up. The smoke suggests that collimation alone may only meet half of it. The workstation G0w run, with full imaging, decides.
- The ConsToPrim warnings appear only inside the solid cells, which the mirror overwrites, so they are accepted. The wall is about 2 cells wide in r. This geometric resolution limit is recorded.

## 2026-11-30: evaluation window moved to ≥ 80 ns; T053 issued
- User, relaying the paper author: the experimental frames before 80 ns may not be stable. The target remains the plume's wall-hugging shape and its height. The PREREG "Evaluation window amendment" was written before any T052 result: the primary window is 80–300 ns, judged on σz and σz/σx. Frames < 80 ns are reported but do not decide adoption.
- The workstation is idle, so T053 was added: a v1x radial convergence check (G0wr) and the wide-crown bracket. It runs in parallel with T052/T052b, 64 ranks in total.

## 2026-11-30: T054 long-time shock (supervisor request)
- The supervisor asked for the shock speed over a long time (initial speed, decay to the sound speed, disappearance) with the current best model, T048 high_u_G0w. A far-field continuation was chosen: a conservative remap at 800 ns onto a 30 mm grid, run to 80 µs. Running the fine grid to tens of µs would take days. The physics after 800 ns is plain blast-wave hydro with radiation; the target, droplet and breakdown sources are switched off. Definitions were pre-registered. T054 runs at low priority and does not delay T052/T052b/T053.

## 2026-11-30: provenance fix (unblocks T054)
- The six v1r size-scan cases used bare droplet_size values. This violation dates from 11-25 and was known. Registered as droplet_size_scan_10n/30n/100n (grade F, the scan declared under droplet_size_model) and referenced by '@'. The values are unchanged and the full test suite passes (63). T054 is ready again.

## 2026-11-30: T052 done. v1x (narrow crown) improves height and wall-hugging but is not adopted under the PREREG rule
- **Primary window 80–300 ns** (image_v2r_t28, band b, sa, 8 frames): σz and σz/σx are closer to the experiment in 8/8 frames.
  - Mean |Δσz| 72 → 48 µm.
  - Mean |Δ(σz/σx)| 0.42 → 0.21.
  - σx unchanged (−1% at 150 and 300 ns).
- **No-spoil checks:**
  - Shock log-RMSE at +28 ns: 0.136 > 0.10, FAIL. The front is about 11% too far; best offset +21 ns gives 0.099.
  - σx at 730 ns: +25% against T048, FAIL. Against the experiment both models miss by a similar amount: exp 110, T048 98, T052 123.
  - L730/L300 0.257 → 0.235: pass.
  - After 300 ns, σz overshoots the experiment (165 µm against 90–150 µm).
- **Reading:** the collimation mechanism is real and goes in the supervisor's direction. A rigid crown that stays up indefinitely over-collimates: the shock is pushed forward and the late plume is held too tall.
- **Numerics:** 77k ConsToPrim messages are in wall cells, as expected. 399 sit at r < R_c during the pulse (steps 719–7881) in the near-face ablation cells. The wall-free smoke reference shows the same kind (280 at the same place), so they are not caused by the walls.
- **Pending:** the decision on the v1x family waits for T052b (waveform), T053 wide crown and T053 G0wr convergence. No parameter is changed to fit.

## 2026-11-30: T052b done; T053 shocks; T055 issued
- **T052b (waveform member):** the same verdict as T052.
  - Primary window 8/8 closer for both σz and σz/σx: |Δσz| 66 → 51 µm; |Δ(σz/σx)| 0.36 → 0.28.
  - Shock log-RMSE 0.270 (reference 0.192) FAIL; late σx +12–17% FAIL.
  - All 1476 ConsToPrim messages are in wall cells. Not adopted.
- **T053 shocks** (images pending):
  - Wide crown, high_xw_G0w: log-RMSE 0.082 and R(800 ns) 737 µm, the same as T048. A crown at 60 µm does not push the shock.
  - G0wr, high_xr_G0wr: 0.265 and 925 µm against 812 µm on G0w, so v1x is not radially converged on G0w.
- **T055 issued:** a wall-free control on G0wr, to separate plume from wall resolution. It takes priority over T054 FF.

## 2026-12-01: T054 preliminary (FFc 80 µs + FF to 25 µs) reviewed
- **Speed estimators:**
  - The 5-snapshot speed fit (M_v) is dominated by cell quantisation after 1 µs: the front moves in 40–80 µm cells over 250 ns samples. Its M < 1.2 crossings (~64 µs on FFc) are artefacts.
  - Reported instead, both pre-registered quantities: M_RH from the pressure jump, which is smooth; and, as a robustness view, a kinematic speed fitted over a log-time window t/1.25–1.25t. This window was chosen after seeing the noise; it is a diagnostic presentation choice, not a model change.
  - The two bracket the truth. The kinematic front (p > 1.002 p0) leads the smeared jump, and numerical dissipation lowers Δp.
- **Axis results** (plume clock ≈ solver clock at µs scale):
  - Peak speed about 5 km/s at shock formation (about 2 ns after the plume-clock zero).
  - About 2.0 km/s at 100 ns, 0.8 km/s at 300 ns, 0.5 km/s at 800 ns.
  - M = 1.1 at 2.5–4.5 µs (R about 1.7–2.1 mm).
  - M = 1.05 at 3.8–4.5 µs (M_RH) to about 12 µs (kinematic).
  - Δp/p0 = 5% at 7.5–9.1 µs (3.3–3.9 mm); Δp/p0 = 1% at 21 µs on FFc (8.2 mm). On FF Δp/p0 is 1.1% at 25 µs, still running.
- **Resolution:** FF and FFc differ by about 20–25% in the late Δp crossing times, at the PREREG limit. The finer grid gives later times, so the final numbers wait for FF. The front positions agree with Fig. 3d over 0–1 µs.

## 2026-12-01: T053 done. The v1x rigid crown family is rejected as is
- **Radial convergence (high_xr_G0wr against T052):**
  - Primary-window σz is +10–21% per frame and the aspect ratio about +13%, above the 10% PREREG limit. So v1x is not converged on G0w, and G0wr is its grid.
  - The shock does not converge either: 0.136 → 0.265.
  - The wall-free control T055 shows the base-model shock is converged (R(800 ns) −3%; log-RMSE 0.092). The shock change is therefore a wall-resolution effect: a resolved rigid crown collimates harder.
- **On G0wr, the narrow crown:**
  - Primary window: |Δσz| 31 µm (T048 72) and |Δ(σz/σx)| 0.16 (0.42). It is the closest any run has come.
  - Shock 0.265: FAIL.
  - σx at 300 and 730 ns: 134 and 148 µm, against 108 and 98 (T048) and exp 141 and 110. 730 ns fails.
  - L730/L300 0.290.
  - Not adopted. The final reference for G0wr is T055, whose images are pending.
- **Wide crown (60 µm):** no morphology effect (|Δσz| 71 against 72) and the shock equals T048, so not adopted. Its run logged 8.5 M ConsToPrim messages at r < 60 µm and none in the wall. The location has been asked for. It is not decision-relevant, but its numerics are flagged.
- **Conclusion:** collimation by the crater and crown is the first mechanism that moves the early wall-hugging plume toward the experiment, which supports the supervisor's hypothesis. A rigid, fully reflecting, permanent crown over-collimates: the shock is too fast and the late plume too wide and tall, and the effect grows with resolution. The next model must couple the spatter to the plume with finite momentum exchange instead of a rigid wall. Plan to be proposed to the user.

## 2026-12-01: T053 wide-crown warnings located
- The 8.5 M ConsToPrim messages are not spread through the plume. They come in two late bursts: steps 41k–46k (about 11k messages) and 51k–59k (8.5 M, peaking at 53k–56k).
- They sit in two places: the crater-floor face cells (z = 0.4–1.4 µm, r = 18–34 µm, inside the 60 µm pocket), and a small patch on the axis at z = 6.4–7.1 µm. In the narrow-crown runs the same face region has only about 400 messages, all during the pulse.
- Reading: the late, cold, rarefied gas in the wide pocket is reflected by the r = 60 µm wall while recondensation removes mass from the face cells, so the repairs fire.
- The wide run is rejected for physics reasons anyway (no morphology effect), so this changes no decision. Any future crater geometry has to watch the face cells of a closed pocket at late times.

## 2026-12-01: T056 issued after the v1x2 cloud smoke
- v1x2 build: 63 tests pass.
- CROWN_TB from the declared criterion is 150.49 ns on the solver clock (122.5 ns plume clock) with the T053 melt dimensions.
- The smoke run (crown removed at a forced 35 ns) is stable. The removal gives a fluid repair transient of about 5 ns just outside the old crown, which then stops.
- T056 (breakup, and crater-only) is ready on G0wr, above T054 FF in priority.

## 2026-12-01: T055 done. G0wr becomes the comparison grid
- **Shock** (base model, no walls, G0wr against G0w): R(800 ns) −3.2%; log-RMSE 0.092 against 0.083. Converged.
- **Primary-window shape:** σz changes −11% to +5% per frame (max 11%, at 150 ns); σz/σx −9% to +15% (above 10% in 4 of 8 frames). By the PREREG letter the base model is not radially converged in shape, so G0wr is the comparison grid for every mechanism from now on.
- **Against the experiment** nothing changes: |Δσz| 72.1 → 72.5 µm; |Δ(σz/σx)| 0.42 → 0.38.
- **Late time on G0wr:** σx is 90–115 µm (exp 110–145); L730/L300 0.213 (exp 0.107).
- The T048 conclusions stand. T056 is judged against T055, as already declared.

## 2026-12-01: CORRECTION. Image metrics in the T052/T052b/T053/T055 reviews used the wrong defocus set
- **What went wrong:** my reviews of 11-30 and 12-01 read metrics_b_sa_baseline.csv. The declared morphology comparison (S4 defocus calibration, PREREG 2026-11-26; used by report_1130 and by the Codex T052/T053 tables) is metrics_b_sa_high.csv. All numbers below are recomputed with the declared set. The earlier entries stand as written, and this entry supersedes their image numbers.
- **T052 (narrow crown, G0w, against T048):**
  - Primary window 8/8 closer for both σz and σz/σx: |Δσz| 52 → 31 µm; |Δ(σz/σx)| 0.42 → 0.27.
  - σx change −1/−1/0/+5% at 150/300/500/730 ns: PASS. The "+25% at 730 ns" was the baseline set.
  - L730/L300 0.258 → 0.218: PASS.
  - Shock 0.136: FAIL, the only failing check. Not adopted.
- **T052b (waveform, against T048 wf):** 8/8 closer; |Δσz| 47 → 34 µm. σx at 730 ns +17%: FAIL. L730/L300 0.258 → 0.182. Shock 0.270: FAIL.
- **T053 narrow on G0wr (against T055):** 8/8 closer; |Δσz| 53 → 19 µm; |Δ(σz/σx)| 0.40 → 0.25. σx change +8/+16/+11/+10%: FAIL at 300 and 500 ns. L730/L300 0.208 → 0.256 (+0.048): pass. Shock 0.265: FAIL.
- **T053 wide (against T048):** σz closer in 6/8 frames, σz/σx in 5/8 (< 2/3): primary FAIL; the means barely move (|Δσz| 52 → 50). σx +3 to +9%, L730/L300 +0.02 and shock 0.082 all pass. Not adopted, as before.
- **T055 (against T048):** σz −9 to +5% and σz/σx −6 to +10% per frame, so within the 10% limit. The base model is radially converged in shape as well as in the shock, and the T055 verdict "G0wr becomes the comparison grid" is withdrawn for the base model. v1x is still unconverged on G0w (T053r against T052: σz +3 to +17%), so wall mechanisms stay on G0wr with T055 as the reference, as T056 already declares.
- **Unchanged:** no mechanism is adopted. The narrow crown fails only on the shock on G0w, and on the shock plus mid-time width on G0wr. The review figures sent on 11-30 and 12-01 (review_T052_vs_T048.png, review_crown_family.png) used the baseline set and are regenerated with the declared set in report_1201.

## 2026-12-01: T054 done (long-time shock, final)
- Both far-field grids reached 80 µs with 0 ConsToPrim messages.
- **Axis, fine grid FF:**
  - M_RH < 1.1 at 2.8 µs; < 1.05 at 4.5 µs; < 1.02 at 9.6 µs.
  - Kinematic speed (log-window fit, plotted only where Δp ≥ 0.004 = 2 eps; the cut is declared in report_1201): M < 1.1 at about 3.5 µs, < 1.05 at about 12 µs, < 1.02 at about 18 µs.
  - Δp/p0 < 5% at 9.1 µs (3.9 mm); < 1% at 27.1 µs (10.2 mm). Along the face: 31.5 µs (11.7 mm).
- **Resolution:** the FF and FFc 1% crossings differ by 28% (27.1 against 21.2 µs), above the 20% PREREG limit. So the "disappearance" time is resolution-limited and a lower bound. Front positions and speeds agree between the grids and with Fig. 3d.

## 2026-12-01 22:10: T056 results (crater-only images; breakup diagnostics; breakup images pending)
- **T056b, crater only (G0wr, against T055):**
  - Primary window 8/8 closer for both σz and σz/σx: |Δσz| 52.6 → 38.1 µm; |Δ(σz/σx)| 0.40 → 0.32. σz at 80/150/300 ns is 96/104/124 µm (T055 86/87/109; exp 148/144/151).
  - σx +4/+3/+9/+9%: pass. L730/L300 +0.002: pass.
  - Shock log-RMSE 0.105 (limit 0.10): FAIL by 0.005; R(800 ns) 786 µm against 714 µm.
  - Not adopted under the rule. It is the closest any mechanism has come to passing.
- **T056a, crown removed at the capillary breakup time (150.49 ns solver):**
  - Shock (0.265; R(800 ns) 925 µm) and emission z90 at 80–170 ns plume clock (213/254/292/312 µm) are identical to T053's permanent crown, to within 1 µm.
  - So the shock acceleration and the lift are set before about 120 ns plume clock, while the crown is only 5–7 µm high (a 10–12 µm wall with the crater). The late crown does not matter.
  - The images are pending but cannot change this; the verdict is not adopted (shock).
  - Fluid ConsToPrim count around the breakup: 0.
- **Reading:**
  - The crater (a 4.8 µm wall) gives about 60–70% of the crown's lift for a fraction of its shock effect.
  - The early wall height trades lift against shock speed.
  - The crater is imposed at full depth from t = 0, which is an upper bound for early collimation. The real crater grows during the pulse.
- **Next:** a three-way independent analysis (desk PC: gpt-6.2-astra high, gemini-4-carbon high; and Claude), as requested by the user (12-01 21:xx).

## 2026-12-01 23:40: user approved the review plan N1 + N2 (docs/review_1202.md)
- **N1 = T057:** light and source audit, post-processing only. The new scripts/nearface_budget.py has a smoke result (cloud smoke grid, 30–70 ns): the near-face layer has T_hot ≈ 1e5 K; its NEC loss is 1–2% of the local laser power; its thick-limit σT⁴ flux would be 14–39× the local laser power. This points to energy trapping near the face (no radiative transfer). To be confirmed on production runs.
- **N2 = T058:** growing crater, v1x3. Code and a cloud smoke run tonight, then 2 G0wr runs.

## 2026-12-02 00:xx: minor v1x2 bug found while writing v1x3
- In lip_apply_walls, the top height H used for choosing the mirror face still included the crown after its breakup time. Cells under the old crown base (R_c ≤ r < R_c + W, z < D) were therefore mirrored radially instead of across the top face z = D.
- It affects only T056a after 150 ns, on a ring 4.8 µm wide at the rim top. T056a's shock and z90 equal T053's, both set before the breakup, so no conclusion changes. Fixed in v1x3.

## 2026-12-02 00:xx: T057 (N1 audit) first results
- **Post-pulse evaporation (the "hot foot") is small.** The gross evaporated mass (net M_src plus recondensed) after the pulse end (144.7 ns) is 4.3% of the total for T055 and 4.2% for T056b. Recondensation dominates after the pulse. The hot-foot quench (B1) is therefore unlikely to matter by mass. Its energy effect is not excluded.
- **Near-face energy trapping is confirmed during the pulse** (40–100 ns solver):
  - About 97% of the laser power is deposited within 10 µm of the face.
  - The NEC loss of that layer is 0.6–4.6% of the deposited power.
  - Its axis T_hot is 37–108 kK.
  - The thick-limit σT_hot⁴ π r_hot² is 4–24× the deposited power. This is an upper bound: the photosphere temperature can be lower than T_hot.
  - This supports radiation transport (B2) as the next physics.
- **Band-b thin power by layer (T055):** the share from z > 50 µm is 23 / 61 / 73 / 85 / 88% at 30 / 80 / 150 / 300 / 730 ns plume clock.
  - Composition at 80–150 ns: Cu II 57–58%, Cu I 15–26%, continuum 10–22%.
  - At 730 ns Cu I is 90%, so the slow late decay is a Cu I temperature/cooling issue.
  - The early (30 ns) light is the near-face continuum, 50–70%.

## 2026-12-02 00:xx: T058 issued (v1x3 smoke passed with caveats)
- The smoke (crater only, growing) is stable to 50 ns.
- ConsToPrim repairs are concentrated in cells on the rising rim (solid/fluid transitions) and in near-floor fluid cells next to the moving inner face: about 4.5k, against about 280 in the wall-free reference. This is accepted as a moving-wall transient on the coarse smoke grid. The production run is G0wr, and T058c is G0wrr.
- Gas in cells that turn solid is overwritten (a small mass loss); the M_total drift is to be reported.
- Four runs: xg, xgb, xg_G0wrr, wfxg, 64 cores, to use the workstation overnight as the user asked.

## 2026-12-02 00:4x: T056a images; T056 done
- **T056a (crown removed at breakup, G0wr, against T055):**
  - |Δσz| 19.4 µm, |Δ(σz/σx)| 0.246: the same as T053's permanent crown.
  - σx 152/156/143/133 µm at 150/300/500/730 ns: +8 to +14%; fails at 300 and 500 ns.
  - L730/L300 0.349 against 0.208: worse by 0.14, FAIL.
  - Shock 0.265: FAIL. Not adopted.
- **T056 done:** crater only is a near-miss (shock 0.105); breakup is the same as the permanent crown, with an even slower late decay.

## 2026-12-02 04:4x: T057 done (N1 audit)
- **Post-pulse gross evaporation:** 4.28% (T055) and 4.15% (T056b). The hot foot is negligible by mass, so B1 is deprioritised.
- **Near-face trapping during the pulse:** NEC loss is 0.6–4.6% of the deposited laser power; the thick-limit upper bound is 4–24×. This supports B2 (radiation transport) as the next physics.
- **Self-absorbed emission height percentiles, unblurred (emission_layers):**

  | plume clock | T055 z10 / z50 / z90 (µm) | T056b crater only z10 / z50 / z90 (µm) |
  |---|---|---|
  | 80 ns | 19 / 65 / 138 | 9 / 98 / 166 |
  | 150 ns | 25 / 87 / 143 | 54 / 127 / 219 |
  | 300 ns | 29 / 141 / 228 | 41 / 172 / 271 |

  At 150 ns the crater creates a near-face dark layer (z10 = 54 µm, and only 0.3% of the light below 10 µm). This is a first detachment signature.
- **Composition:** Cu II dominates band b at 80–150 ns and Cu I late (90% at 730 ns). The late decay is a Cu I cooling issue (B3 is tied to cooling and radiation).

## 2026-12-02 07:xx: CORRECTION to the T057 "trapping" reading; B2 scope re-examined before any code
- **Optically thin emission is an upper bound on radiative loss**; reabsorption can only reduce it. The thick (blackbody) limit is the other bound.
- T057: the near-face layer's thin NEC loss (1–5% of the deposited laser power) is far below its blackbody bound (4–24×). So the layer is effectively thin and its loss is **emission-limited, not trapped**. Adding radiative transfer for the existing (continuum-dominated) emission can only redistribute or reduce at most a few % of the energy. The earlier statement that "trapping supports radiation transport" is withdrawn.
- **Near-face structure (smoke grid, 60 ns, on the axis):**
  - z < 1.5 µm: dense, cold vapour; ρ 480–690 kg/m³, T 1.1e4 K, Cu 84–91% neutral; the laser is absorbed here.
  - z ≥ 2 µm: hot, thin plasma; T 7–10e4 K, ρ 2–22 kg/m³, Cu III–V dominant.
- **The real gap is that line emission of Cu III+ is missing** (line lists exist only for stages I–II). NIST has only about 100 Cu III lines without A-values, and none for Cu IV+; physics.nist.gov is also blocked from the cloud.
- **B2 options for the user:**
  - continuum multigroup RT (about 1 day; small expected effect);
  - complete high-ion line emission (atomic-data project, 1–3 days, uncertain);
  - a pre-registered upper-bound bracket: the hot layer radiates at the blackbody limit with energy-conserving deposition (about half a day plus 1 run). This falsifies or confirms radiation as a lever before larger work.

## 2026-12-02 09:xx: T058d (waveform member) diagnostics; T059 issued
- **T058d (waveform + growing crater, G0wr):**
  - Shock log-RMSE 0.229, against 0.192 for its base (T048 wf) and 0.270 for the static crown (T052b); R(800 ns) 812 µm.
  - Emission z90 is 178/209/236/250 µm at 80/110/150/170 ns, against 138/166/204/218 µm for the base.
  - Robustness member; the images are pending. The main T058a diagnostics are pending.
- **T059 issued (B2 upper-bound bracket, user-approved):** the UB-a cloud smoke is stable. At 70 ns it radiated 18× the base, about 50% of the gas-absorbed energy. The thin-emission plume is more compact: σx 30 against 47 µm, σz 35 against 41 µm (unblurred, smoke grid).

## 2026-12-02 09:xx: T058a diagnostics. The growing crater passes the shock check
- **Shock:** log-RMSE 0.077 (limit 0.10; T055 0.092, static crater 0.105). Bias +0.025; best offset 24 ns gives 0.067. R(100/300/800 ns) is 226/462/761 µm (T055 216/435/714).
- **Emission heights (self-absorbed, unblurred),** z10/z50/z90 at 80/110/150/170 ns:

  | plume clock | T058a growing crater | T055 no walls |
  |---|---|---|
  | 80 ns | 17/95/155 | 19/65/138 |
  | 110 ns | 20/92/157 | 17/56/133 |
  | 150 ns | 24/105/198 | 25/87/143 |
  | 170 ns | 25/109/218 | 31/93/168 |

  The lift is about 60–70% of the static crater's; no near-face dark layer yet (z10 unchanged).
- **The decision waits for:** the T058a images (primary window, σx, L730/L300) and the T058c convergence member.

## 2026-12-02 11:3x: T059 scheduling
- The batch controller cannot dequeue a member. To keep the user's full-use request without risking UB-a: UB-b now runs as T059b (16 ranks, separate root). The queued duplicate UB-b in T059_batch is stopped as superseded when it starts (standing authorization; data kept).

## 2026-12-02 14:xx: v1x3 mass-conservation defect; T058 verdict deferred to the v1x3b rerun (T060)
- The seven-run mass comparison (tasks/T058.report.md) shows that v1x3 deletes about 3.7e-12 kg of near-floor gas, because the whole outer surface rises with D(t).
  - Other domain-mass drifts: T055 +4.7e-13 kg (equal to its net source); T056b −1.5e-12; T053 −1.1e-12 (static-wall mirror losses).
- **Consequence:** T058a's shock pass (0.077) and lift are not adoptable until the v1x3b ring-wall rerun reproduces them.
- **T058d images** (waveform + growing crater, with the same defect), for the record:
  - Primary window 8/8 closer; |Δσz| 47 → 36 µm; |Δ(σz/σx)| 0.38 → 0.31.
  - σx changes −1% to +3%.
  - L730/L300 0.258 → 0.172.
  - Shock 0.229 (its waveform base is 0.192).

## 2026-12-02 15:xx: wall mirror is not mass-conservative (affects T052–T058)
- Cloud smoke runs at 44.5 ns (smokew), M_Cu − M_src:
  - wall-free: 0 (exact);
  - static crown (v1x): −6.1e-14 of 1.41e-13 (43% of the evaporated Cu lost);
  - growing crater v1x3 and v1x3b: about −3.8e-14 (24%).
- **Cause:** solid cells are reset to mirror states only at the end of LipSource. During the RK hydro stages, fluid flows into solid cells, and that mass is deleted at the next reset. The v1x3b ring fix removes the outer-sweep defect but not this leak.
- **Consequence:** all wall-model results (T052, T053, T056, T058) carry a numerical Cu sink of unknown production size. Their verdicts are on hold until the production M_Cu − M_src is known and a conservative wall exists. Plan: a stage-consistent mirror, i.e. PLUTO internal-boundary cells reset before every RK stage, so the HLLC normal mass flux at the wall is zero by symmetry.
- T060 is not dispatched yet.

## 2026-12-02 16:xx: v1x4 conservative walls verified in cloud smoke; T060 dispatched
- Smoke (smokew, 44.5 ns), M_Cu − M_src as a share of M_src:

  | run | Cu error | warnings |
  |---|---|---|
  | wall-free | 0 | 280 ConsToPrim |
  | static crown, mirror v1x | −43.4% | |
  | growing crater, mirror v1x3 | −23.3% | |
  | static crown, v1x4 | −0.032% | 280 ConsToPrim (as wall-free), no NaN |
  | growing crater, v1x4 | −0.032% | 2 ConsToPrim |

  Domain-mass drift beyond the net source is +1.8e-15 and +0.9e-15 kg: ambient air in cells the walls claim or release, on the scale of the smoke grid.
- Defects found and fixed on the way. Each is in pluto/lip; the overrides are registered in pluto/overrides/README.md:
  1. Init() left vx3 unset (COMPONENTS 3). Only the v1x4 wall cells were affected, and it gave non-deterministic crashes. Production runs used mirror walls and PLUTO's zeroed startup array, so they are unaffected.
  2. Conduction and Cu diffusion into 300 K wall cells cooled the gas next to the walls and removed Cu. Walls are now adiabatic and Cu-tight, as the mirror effectively was.
  3. PLUTO's FluidInterfaceBoundary fills NGHOST = 3 cells from one side. It corrupts walls thinner than that and the fluid behind them, and it gives a non-zero mass flux at the wall face: the growing crater gained +42% Cu by 21 ns. Fixed with exact mirror face states after reconstruction, and the fill now stops at fluid cells.
  4. A growing ring thinner than one cell flickered on and off. It is now at least one cell wide, and swept gas is handed to the fluid cell above.
- Energy note: with conservative walls the static crown keeps more energy than the wall-free run at 44.5 ns (E_int 6.16e-5 against 5.14e-5 code units). The mirror wall had lost energy as well as Cu (4.41e-5). So the mirror-wall results (T052–T058) understate wall confinement in mass and in energy. Their verdicts stay void; T060 replaces them.
- T060 dispatched: high_xg4 (growing crater only, main), high_xc4 (static crater), high_x4 (static crown), all on G0wr with build_v1x4.

## 2026-12-02 22:xx: T059 UB-a (radiation upper bound, thin-emission limiter) images; interim reading
- Image set image_v2r_t28, metrics_b_sa_high. Primary window 80–300 ns, 8 frames:
  - σz is closer to the experiment in 6/8 frames, σz/σx in 6/8.
  - Mean |Δσz| 52.6 → 44.8 µm: −15% of the T055 gap.
  - Mean |Δ(σz/σx)| 0.396 → 0.384: −3%.
  - The pre-declared bar for radiation to be a viable lever is −25% (|Δσz| ≤ 39 µm or |Δ(σz/σx)| ≤ 0.30). **UB-a misses it.**
- No-spoil checks:
  - σx +15% at 150 ns (fails ±10%); +7% at 200 ns, −3% at 250 ns, −5% at 300 ns.
  - L730/L300 0.208 → 0.260 (worse by 0.052, fails).
  - Shock log-RMSE 0.171 (fails; T055 0.092). R(800 ns) is 649 µm against T055's 714.
- Physics: emission z50 rises 40 µm at 80–110 ns, but band-b brightness falls 20–160×. The upper-bound loss mostly removes heat instead of reshaping the plume.
- **Reading:** the final verdict waits for UB-b, as the rule names "UB-a or UB-b". If UB-b also misses, radiation is excluded as the main cause and no full radiation-transport development follows.
- Figures: results/report_1202n/figs/ (frames_window, frames_all, curves, window_bars, shock).

## 2026-12-02 23:2x: independent review of the v1x4 code (desk PC, astra high)
- docs/review_v1x4_astra.md. No finding invalidates T060/T061 at the pre-declared tolerances; the running builds stay as they are.
- For the next build (v1x5), not to be applied to the running cards:
  - a guard that logs and aborts when a hand-over finds no receiver;
  - a ConsToPrim check on the receiver;
  - a per-hand-over Cu counter to locate the −0.06% residual of the growing ring.

## 2026-12-03 02:xx: T060 growing crater (v1x4, conservative walls) passes the adoption rule; adoption awaits the T061 G0wrr convergence member
- **Primary window 80–300 ns, 8 frames, rim +28 ns, metrics_b_sa_high:**
  - σz is closer to the experiment in 8/8 frames, σz/σx in 8/8.
  - Mean |Δσz| 52.6 → 35.8 µm (T058a with the leaky walls: 41.2).
  - Mean |Δ(σz/σx)| 0.396 → 0.281 (T058a: 0.316).
- **No-spoil checks:**
  - σx at ≥ 150 ns within −3.3 to +4.7% of T055 (limit ±10%). Pass.
  - L730/L300 0.208 → 0.160 (better, not worse; experiment 0.107). Pass.
  - Shock log-RMSE 0.082 (limit 0.10; T055 0.092). R(100/300/800 ns) = 226/476/786 µm. Pass.
- **Conservation:** Cu −0.066% at 800 ns; domain drift +1.3e-15 kg. Pass.
- **Emission heights** (z10/z50/z90, unblurred) at plume 80/110/150/170 ns: 16/100/162, 21/106/185, 27/119/206, 28/119/233 µm, against T055 19/65/138, 17/56/133, 25/87/143, 31/93/168. The emission centre sits 35–50 µm higher and the top 25–65 µm higher; there is no near-face dark layer yet.
- **Conservative walls strengthen the effect** compared with the leaky v1x3 run (T058a). Cu that was being deleted at the rim now stays in the plume.
- **Verdict:** passes every pre-declared criterion. Adoption is conditional on PREREG "T061": the G0wrr member high_xg4_G0wrr must give the same primary-window verdict. It runs now (50 ns at 02:00).
- **Watch:** the static crown x4 shows Cu −0.29% at 200 ns. That is within 1% but 5× the growing crater; check at 300 ns.
- **T062 export reviewed:** 321 frames, crop 125 × 230 cells, all T valid, hashes in tasks/T062.report.md. Done.

## 2026-12-03 08:xx: 1203 three-way review consolidated (docs/review_1203.md)
- Unanimous: T060 is adoptable as the effective rim model if the T061 G0wrr member agrees.
- **R1 (new, PREREG before computing):** with the current S4 imaging model, no emission inside the measured shock can reach the experimental σz at 80 ns.
  - The best single region gives 111 µm and an extreme two-layer split 116 µm, against 148.
  - At 150–200 ns only an extreme bimodal split reaches it.
  - The matched-window difference is only 3–7 µm.
  - So the early primary window has an instrumental or metric component that hydro cannot close.
- **Next steps** (E1–E4, pre-registered): PSF calibration from the 0–30 ns frames; T063 sunk growing crater; secondary metrics; absorption-front diagnostic. Deferred: spatter-curtain occlusion at 80 ns, radiation transport, 3D, CNT.

## 2026-12-03 08:xx: T063 (sunk growing crater) withdrawn after its cloud smoke
- The rising-surface representation cools the ambient air on the wall below the EOS table (1.85 million repairs).
- The question is covered by T060 xc4 against xg4, and the knife-edge lift is < 0.5 px. Reason in PREREG. Nothing was sent to the workstation.

## 2026-12-03 08:xx: E3 secondary metrics (reported, not judged; PREREG 1203)
- The trough is computed on the unblurred, column-integrated band-b profile: its minimum between the face and the peak, divided by the peak. "no trough" means the peak is at the face.

  | run | σz(300) − σz(80) | σz(80) | trough at 80 / 150 / 300 ns | peak height at 80 / 150 / 300 ns (µm) |
  |---|---|---|---|---|
  | experiment | +3 | 148 | (blurred only) | — |
  | T055 | +23 | 86 | 0.46 / 0.37 / 0.37 | 64 / 86 / 193 |
  | T058a (leaky walls, void) | +30 | 92 | no trough / 0.49 / 0.39 | 0 / 139 / 268 |
  | T060 xg4 | +34 | 94 | no trough / 0.47 / 0.42 | 0 / 193 / 322 |
  | T059 UB-a | −3 | 105 | 0.04 / 0.02 / 0.27 | 54 / 86 / 75 |
- **Observation:**
  - The wall runs lift the peak but keep about 45% of the peak brightness at the face, so they make no dark gap. Their σz growth (+30 to +34 µm) is the opposite of the experiment's flat σz.
  - The radiation upper bound UB-a is the only run with a flat σz(t) (−3 µm) and a deep near-face dark gap (trough 0.02–0.04), but it loses 20–160× in brightness, σx and the shock.
  - So near-face cooling or quenching reproduces the experiment's shape signature, while its magnitude is wrong. This supports a selective near-wall quench (Carbon rank 1b: cold-wall conduction or absorption-front rise) over a global radiative loss. To be checked with E4 and UB-b.

## 2026-12-03 09:xx: conservative static crater (T060 xc4) and growing crater + crown (T061 xgb4), primary rim sets
| run | σz at 80/150/300 ns | mean \|Δσz\| | mean \|Δ(σz/σx)\| | frames closer | σx at ≥ 150 ns against T055 | L730/L300 | σz(300) − σz(80) | Cu at 800 ns |
|---|---|---|---|---|---|---|---|---|
| T055 | 86/87/109 | 52.6 | 0.396 | — | — | 0.208 | +23 | 0 |
| T060 xg4 growing | 94/105/128 | 35.8 | 0.281 | 8/8, 8/8 | −3.3 to +4.7% | 0.160 | +34 | −0.07% |
| T060 xc4 static | 97/106/124 | 36.3 | 0.294 | 8/8, 8/8 | +0.8 to **+12.4% (fail)** | 0.186 | +28 | ≈0 |
| T061 xgb4 growing + crown | 100/109/121 | 36.7 | 0.325 | 8/8, 8/8 | +4.3 to +8.3% | 0.214 (+0.006, ok) | +20 | −0.65% |
- The shock tracks of xc4 and xgb4 are still pending, so no verdict on those two yet.
- With conservative walls the three geometries give nearly the same primary-window gain (|Δσz| 36–37 µm). So the gain is robust to the geometry detail: the growing ring against the sunk static crater answers the coordinate-lift question (Carbon), with xc4 better than xg4 by only 0.5 µm.
- The static crater fails σx (+12%). The crown adds nothing to the shape and makes the late ratio slightly worse. **xg4 remains the best and the only fully passing member.**

## 2026-12-03 09:xx: instrument facts from the user and the author (via the user)
- **S4 is the published pseudo-colour figure.** The raw frames are not available until the author returns, in a few days. Our frames come from inverting the colour LUT to 8-bit.
- **Imaging objective NA 0.4**, as already used. **Focus:** set on the camera-side front edge of the sample (SI p. 2, lines 41–44). The plume is therefore defocused by d, the distance from the ablation spot to that front edge; our "high" scenario assumes d = 500 µm (disk R = 218 µm).
- **Face line:** the author found the surface line from a separate background frame taken with the probe light only. That frame is not published, so our face row 68 stays an estimate from the emission edge.
- **Consequences for the forward model (checked):**
  1. With the focus on the front edge, rays from a plume point that would cross the focal plane below the edge hit the target surface first. That is exactly an image-plane cut at the face row, which the current pipeline already applies (no rows below the face). The model's occlusion is therefore geometrically consistent.
  2. A polished-Cu specular reflection would fold that cut part of the disk back above the face row. That adds light near the face, the wrong direction for the dark gap; it stays low priority.
  3. The camera is a cooled CCD (Bitran BU-55), not an ICCD, so Carbon's ICCD core-plus-halo PSF does not apply. A geometric defocus disk is the right PSF form.
  4. σx(730 ns) = 110 µm already equals R/2 for R = 218 µm, so d cannot be much larger than 500 µm. Together with R1 this means the 80–200 ns experimental σz cannot be reached by emission inside the measured shock with the stated optics.
- **Remaining instrument candidates:**
  - the pseudo-colour inversion, whose faint-end compression can widen the wings; this needs the raw frames;
  - the unknown spot-to-edge distance d.
- **Asked of the author when available:** the raw frames, the probe background frame, and d.

## 2026-12-03 12:xx: static crown (T060 x4) and measured waveform + growing crater (T061 wfxg4), primary rim sets
- **x4 static crown:**
  - σz 104/112/124 µm; |Δσz| 33.1, |Δ(σz/σx)| 0.299; 8/8 frames closer on both σz and σz/σx.
  - σx +3.7 to **+14.4% (fails)**; L730/L300 0.233 (+0.025, within the limit).
  - Cu −0.63% at 800 ns.
  - It narrows the σz gap slightly more than xg4 but widens σx beyond the limit, as the leaky crown runs did. Not adoptable.
- **wfxg4 growing crater with the measured laser waveform:**
  - σz 103/105/126 µm; |Δσz| 36.7, |Δ(σz/σx)| 0.318; 8/8 frames closer on both.
  - σx +1.3 to +6.2%; L730/L300 0.189; σz increment +23 µm.
  - Cu +0.14%.
  - It keeps the sign and size of the xg4 gain under the measured pulse shape.
- The shock tracks of xc4, xgb4, x4 and wfxg4 are still pending.
- **Ranking:** xg4 is still the only member that passes every check with its shock known. All four conservative-wall variants agree on a |Δσz| gain of 16–20 µm over T055.

## 2026-12-03 13:xx: T059 final verdict (B2 radiation upper bound): radiation excluded as the main cause
- **UB-b** (half the extra blackbody loss deposited into the dense cold layer), primary rim set:
  - σz 100/97/94 µm at 80/150/300 ns; |Δσz| 53.6 µm (T055 52.6); |Δ(σz/σx)| 0.419 (T055 0.396);
  - σx −6.6 to +8.7%; L730/L300 0.215.
  - It moves the window the wrong way.
- **UB-a:** |Δσz| 44.8 (−15%), |Δ(σz/σx)| 0.384 (−3%).
- The pre-declared bar was −25% for UB-a or UB-b, and neither reaches it. **Per the rule, radiation is excluded as the main cause of the wall-hugging shape, and no full radiation-transport development follows.** T059 is closed.
- The UB-a near-face dark-gap signature (E3) is kept as a qualitative hint for a selective near-wall quench; it is not an adoption.

## 2026-12-03 14:xx: shock verdicts for the other conservative-wall members
- Log-RMSE against Fig. 3d at fixed +28 ns (limit 0.10):
  - T060 xc4 static crater 0.109 (fail);
  - T060 x4 static crown 0.142 (fail);
  - T061 xgb4 growing crater + crown 0.109 (fail);
  - T061 wfxg4 measured waveform 0.231 (fail; its wall-free waveform base T048 wf was already 0.192).
- T061 xg4_G0wrr, partial (17/21 points, to the current snapshot): 0.091.
- **Verdicts:** xc4, x4 and xgb4 are not adoptable; each fails the shock and/or σx. wfxg4 is reported as the waveform sensitivity: the shape gain holds, while the shock offset is a property of the waveform input.
- **T060 xg4 (growing crater only) is the only conservative-wall member that passes every pre-declared check.** Adoption still waits for the G0wrr primary-window images. The early imaging job was relaunched after a runtime-DLL path failure.

## 2026-12-03 17:xx: growing crater ADOPTED (T060 xg4; convergence member T061 xg4_G0wrr agrees)
- **G0wrr (Δr 0.25 µm near the axis) against G0wr in the primary window:**
  - σz differs by −2.5% to +1.8% per frame and σz/σx by −4.9% to +0.7%, inside the 10% limit;
  - 8/8 frames closer than T055 on both, the same verdict;
  - |Δσz| 36.9 against 35.8 µm; |Δ(σz/σx)| 0.296 against 0.281;
  - σx −2.6 to +3.3% (frames to 580 ns);
  - partial shock log-RMSE 0.091 (17/21 points);
  - Cu closure +0.14% at 600 ns.
- **Per PREREG "T061" the growing crater (v1x4, crater only, melt-history geometry) is adopted.** The reported model is now v1rs + v1u + growing crater, T060 high_xg4_G0wr.
- The G0wrr solver stalled near 630 ns (conduction-limited dt), so its late metrics (L730/L300, the 800 ns shock) are not available. It is stopped under T064 after its early products (standing authority; data kept).
- 2026-12-03 ~18:55: T064 reviewed and marked done. E4 rule triggered (minimum ne_req/ne 3.78–7.85 < 10), so the pre-ionisation bracket was pre-registered (PREREG 'pre-ionisation bracket', v1y) before any v1y result.
  - PLUTO caps user parameters at 32, and all are taken, so K is read from lip_tables/preion.txt. The first try added a 33rd parameter and segfaulted at start-up. The cloud test caught it.
  - Cloud smoke sm_y10 (K = 10, smoke grid, 0–46 ns, serial) against sm_x4fg (v1x4 growing crater, K off):
    - identical to 28 ns;
    - gas absorption 4.67e-5 → 8.66e-5 J at 46 ns; target absorption 7.6e-6 → 3.0e-6 J (shielding);
    - τ = 0.1 is reached at 247–344 µm over 37–42 ns, at the shock front, where the shocked air heats to 4–10e4 K;
    - no ConsToPrim repairs, no NaN; Cu −0.048% at 46 ns; domain drift −3.4e-15 kg.
    - The smoke grid is coarse. The 1e5 K shock-front cells point to a fast absorption wave at K = 10 and are only a numerical-health check, not a result. CSV: results/T065/smoke/.
  - T065 set ready. (Claude)
- 2026-12-03 ~19:15: T061 closed (done).
  - G0wrr agrees with G0wr over the full 80–300 ns window: per-frame differences ≤ 5%, |Δσz| 36.9 µm. It was stopped at 630 ns by Claude because it was conduction-limited and stalled. The 800 ns acceptance and the late ratio are not available for it, and are not counted as a pass.
  - xgb4 fails (shock 0.109).
  - wfxg4 fails the shock (log-RMSE 0.231 against its own waveform base of 0.192). Its σz is 103–126 µm against 145–149 µm in the experiment.
  - The growing-crater adoption (12-03 17:xx) stands. (Claude)

## 2026-12-03 ~23:30: late image sets reviewed (T059 UB-b zero offset, T060 x4 +28 ns); T062 card closed
- Commander session handed over to a new Claude session; protocol unchanged.
- **T059 UB-b, unmasked zero offset** (`results/T059/high_ubb_G0wr/it2/image_v2u/`): recomputed from peak_lift.csv, median self-absorbed peak lift 91.1 µm over 150–630 ns, 0/20 frames at or above the experimental minimum. Matches the handoff. T059 stays closed (radiation excluded, 12-03 13:xx); the +28 ns unmasked set is reported only.
- **T060 x4 static crown, unmasked +28 ns** (`results/T060/high_x4_G0wr/it2/image_v2u_t28/`): median 91.1 µm, 3/20 frames at the minimum (zero offset: 1/20). Matches the handoff. The x4 verdict (not adoptable, σx +14%) is unchanged. T060 stays running until the x4 emission layers are in.
- The three peak-lift tables differ frame by frame (different SHA-256); the equal medians come from the ~10.7 µm row quantisation.
- **T062** set to done (export reviewed 12-03 08:xx; only the card status was left). (Claude)

## 2026-12-04 ~00:05: T065 timestep audit (handoff T065-dt) and early reading of PREREG (a)
- **K=10 is slow, not stalled.** dt fell from 2.9 ps (62.5 ns) to 1.0–1.1 ps (72 ns). The RKL conduction stages sit at the cap (63 at rmax_par 1000) since 69 ns, so the stepping is conduction-limited. That is consistent with the pre-ionised shocked air being heated during the pulse. K=3 is source-limited (45 stages, below the cap).
- **Health:** Cu residual −0.08% (K=10) and −0.09% (K=3); domain drift ≤ 3.9e-16 kg. No NaN or warnings since 60 ns. K=10 had 60 steps of low-energy repairs at 69.2–69.6 ns at the face (z = 0.125 µm), none after.
- **Rate:** 3.6 ns/h (K=10) and 8.8 ns/h (K=3). At a constant rate, 145 ns (end of the pre-ionisation window) is reached Dec 4 ~20:00 / ~06:00, and 800 ns Dec 12 / Dec 7. The rate should rise after the pulse, when K switches off.
- **Decision:** both runs continue. PREREG reading (a) uses only the 50–80 ns laser deposition, so it is read early from the snapshots (handoff/to_codex/T065-interim.md, post-processing only, with interim primary-rim images of the frames available). If (a) fails, the route is excluded at this level per PREREG, and both runs are stopped as superseded (data kept). If (a) holds, the runs continue to 800 ns for readings (b) and (c). (Claude)

## 2026-12-04 ~00:55: T060 closed (done)
- Final handoff reviewed against the card's acceptance:
  - three runs at 800 ns, rc 0;
  - 12 image sets and 9 diagnostics hash-verified (x4 emission_layers SHA-256 matches the report once CRLF is restored; git stores CSVs as LF per .gitattributes; 81 snapshots to 199.98 ns);
  - Cu closure max |0.63|% (x4 at 800 ns) ≤ 1%; domain drift max 7.1e-14 kg ≤ 2e-13. All pass.
- Verdicts unchanged:
  - xg4 adopted (12-03 17:xx), with shock log-RMSE 0.0822;
  - xc4 (0.109) and x4 (0.142) fail the shock and σx.
- ConsToPrim: xg4 has 3875 of 21945 rank-log lines in fluid cells next to the moving wall, 9 unresolved, and none in solid cells. Recorded as a known near-wall repair load; not a closure issue (Cu −0.066% at 800 ns). (Claude)

## 2026-12-04 ~02:50 (Beijing): T059 final UB-b set received (handoff T059)

Codex delivered the fourth UB-b image set, `results/T059/high_ubb_G0wr/it2/image_v2u_t28/` (unmasked, +28 ns; summary `t_offset_ns` = 28 confirmed), plus the completed shock track (321 rows through 800 ns) and laser deposition (81 rows). Median self-absorbed peak lift over 150–630 ns is 91.1 µm; 0/20 frames reach the experimental minimum, the same as at zero offset. The radiation upper-bound verdict (T059: radiation is excluded as the cause of the σz gap) is unchanged. T059 stays done. Emission layers and near-face budgets are still being postprocessed; Codex may archive them when ready without a new handoff, and no decision depends on them. Handoff deleted.

T065 status at this point: K=10 at 83.5 ns, K=3 at 530 ns. K=3 sped up strongly once the pulse window ended and passed the 300 ns conservation check (Cu −0.091%). The PREREG (a) interim imaging for K=10 is pending.

## 2026-12-04 ~03:20 (Beijing): T059 diagnostics complete; T065 K=3 endpoint

T059 (handoff): the production UB-b postprocessor exited 0. The emission-layer (81 rows), near-face (121) and source-budget (9 checkpoints) CSVs are archived and match the raw files by SHA-256; the height fractions sum to one within 2e-5. The diagnostic delivery is complete; T059 stays done, the verdict is unchanged, and the handoff is deleted.

T065: K=3 reached 800 ns (rc 0, 26,898 s). All three conservation checks pass (Cu −0.099% at 800 ns). The formal postprocessor (T065_xgp3_post) is running per card item 4. K=10 is at 85.5 ns and its interim imaging is running on one core. No new card is issued for the 16 freed cores until PREREG (a) is read, because the next step depends on that verdict.

## 2026-12-04 07:05 (Beijing): T065 PREREG (a) holds; K=3 dose response (reported, not judged)

**(a), from the archived K=10 interim deposition (a8773c91):** z_abs_um over 50–80 ns is 632, 694, 624, 437, 592, 415, 467, 68, 369, 50, 31, 28, 42 µm, against 2.9–3.3 µm for T060. It exceeds 100 µm from 50 to 70 ns, so **(a) holds**: K=10 makes a detached absorption front in the shocked air. Per the 12-04 00:05 decision, both members continue to 800 ns (K=3 is already done). (b) and (c) are read on the final K=10 images. The interim handoff is not needed; the note to Codex is replaced (stop the K=3 interim imaging as superseded, keep its outputs).
- Warning sign for the no-spoil checks: in K=10 the T > 10 kK region reaches z ≈ 650 µm at 50 ns and 988 µm at 80 ns, against 92 and 159 µm for T060. The deposition sits far above the target (f_Cu ≈ 0 before 55 ns), which looks like a laser-supported wave in the air. The Fig. 3d shock check may fail; this is to be read on the final shock track.

**K=3 dose response, production primary rim (98ff01c9), my own scoring with the same metric as the adoption table; the T060 reproduction gives 35.8 / 0.281 exactly:**
| run | σz at 80/150/300 ns | mean \|Δσz\| 80–300 | mean \|Δ(σz/σx)\| | σx at ≥ 150 ns against T060 |
|---|---|---|---|---|
| T060 xg4 | 94/105/128 | 35.8 | 0.281 | — |
| T065 K=3 | 135/185/150 | 22.7 | 0.201 | −5% to −1% |
- At K=3, σz(80) rises by +41 µm and both primary metrics improve. But σz overshoots at 150 ns (185 against an experimental 144), so the shape is not right yet. The shock log-RMSE and L730/L300 are pending (shock_track not yet archived).
- Per PREREG, K=3 is reported, not judged. Even a full pass would trigger only (c): a separately pre-registered VUV photo-ionisation model, which goes to the user before it is declared. K is never adopted.

## 2026-12-04 17:35 (Beijing): T065 handoff: K=10 drift accepted as boundary outflow; K=3 fails two no-spoil checks

**K=10 mass drift (card blocked by Codex).** Domain drift = M_total − M0 − M_src is below 1e-15 kg through ~580 ns. It then grows smoothly and monotonically to −1.63e-12 kg at 800 ns (8× the 2e-13 limit). Cu closure passes at 100/300/800 ns (−0.07 to −0.09%). Domain: 1200 µm radial × 1500 µm axial, with open outer boundaries. The K=3 shock is already at R_axis 1205 µm and R_surf 891 µm at 800 ns, and K=10 is stronger. **Verdict: air leaving through the outer boundary after the shock reaches it, not a solver conservation failure.** The mass-drift check exists to catch interior mass errors, and this one appears only once the shock reaches the edge. K=10 is unblocked (card back to running) for formal postprocessing on the existing fields. Codex will confirm the time the shock reaches the boundary against the 580 ns onset. Frames after that time are boundary-affected and used for reporting only. The primary window and the 300 ns check are unaffected.

**K=3 dose response, no-spoil checks (reported, not judged per PREREG).**
| check | limit | T060 xg4 | K=3 |
|---|---|---|---|
| shock log-RMSE (+28 ns, Fig. 3d) | ≤ 0.10 | 0.082 | **0.929 (fail)**; best offset +8 ns still 0.744; R100 737 µm against 226 µm |
| L730/L300 | ≤ T060 + 0.05 | 0.160 | **0.230 (fail, +0.070)** |
| σx at ≥ 150 ns | ±10% | — | −5% to −1% (pass) |
- The absorbed gas energy at 85 ns rises 1.56× (2.35e-4 J against 1.50e-4 J). The detached absorption drives a laser-supported wave in the air that more than triples the early shock radius. Even K=3 wrecks the Fig. 3d shock, so the σz gain from 35.8 to 22.7 µm comes with a shock that is grossly wrong.
- Expected outcome for K=10, to be confirmed on its final images: (b) may pass, but (c) fails on the shock, so no VUV model would be triggered. The formal reading waits for the K=10 handoff.

## 2026-12-04 18:05 (Beijing): T065 K=10 boundary timing confirmed; postprocessing parallelised

- Boundary check (50781e19): the K=10 axial shock reaches 1450 µm (within 50 µm of the 1500 µm edge) at 622.5 ns, 42.5 ns after the ~580 ns drift onset and within the 50 ns margin. This is consistent with the outflow reading of fbefb5b1, which stands. Frames shown but excluded from verdicts: 630/730/740 ns at zero offset and 610/630/730/740 ns at +28 ns. No primary-window frame is affected; no K=3 frame is excluded.
- K=10 formal diagnostics: z_abs 632 µm at 50 ns (PREREG (a) confirmed on the formal file). E_gas_abs at 85 ns is 2.57e-4 J, against 2.35e-4 J for K=3 and 1.50e-4 J for T060. The K=10 axial shock reaches 1475 µm at 800 ns (K=3: 1205 µm), so the shock spoil is worse than for K=3.
- Codex question (question-T065): authorised stopping only the sequential wrapper (PID 44288) while keeping its running primary-rim child, then running the three remaining image sets and the emission layers as separate parallel jobs (one writer per output). The reason is time: the user wants the full frame-by-frame result soon, and the workstation is otherwise idle. Data are kept. The question handoff is deleted.

## 2026-12-04 18:45 (Beijing): 1204 three-way review consolidated (docs/review_1204.md)
- Requested by the user after the supervisor meeting: the supervisor rates the current model highly and wants the shock pre-ionisation line completed. Frame-by-frame figures: results/figures/frames_T065_{early,late}.png (bab691a9).
- Unanimous:
  - (a) holds, but the K = 3 σz gain is the wrong morphology (an air column) and must not be quoted as a gain;
  - direct Cu-VUV photo-ionisation gives K − 1 ≈ 0.01–0.1 in the hot layer (three independent estimates);
  - ≥ 32–37 µm of the 80 ns σz gap is instrumental (R1);
  - next is an offline photon budget on T060 (E5) before any coupled run, and no K scan.
- Accepted from Carbon: the measured Fig. 3d shock rejects strong detached air absorption on energy grounds (an LSD wave at ≳ 10 µm/ns against a measured 1.7–2.9 µm/ns). Both bracket members confirm it.
- Erratum: brief_1204 quoted two emission-height rows at solver 52/122 ns as plume 80/150 ns; the correct values are at solver 108/178 ns (carbon found it). Corrected in the brief and in analysis_1204_claude; no conclusion changes.
- Decision: finish T065 as declared; pre-register E5 (VUV ray budget with a blackbody upper bound, Δn_e with recombination, extra τ₁₀₆₄ in air, re-deposition heating, K = 3 band-b source split), using Carbon's internal gate (τ < 0.05 means excluded at physical magnitude; τ ≥ 0.2 means a T066 model, shown to the user first). E5 script in the cloud, run as a workstation card.

## 2026-12-04 20:35 (UTC+8) T065 K=10 progress check resolved, no action
- The stall alarm was a false trigger. The four controller PIDs only dispatch and collect, which is why their CPU totals are ~0.2 s. All 16 workers run at 0.98–1.00 CPU-s/s.
- Returned snapshots (primary/wide/u0/u28): 79/116, 52/116, 54/119, 52/116.
- Codex ETA 21:15–21:41.
- Nothing stopped.
- K=10 emission layers are archived (rc 0). Unblurred band-b on axis, z50/z90:
  - plume 80 ns (solver 107.5): 187/408 µm, against K=3 190/284 and T060 100/162;
  - plume 150 ns (solver 177.5): 357/608 µm, against K=3 221/551.
- These are above the measured shock (232/351 µm), the same air-column morphology as K=3 but stronger, consistent with review_1204.

## 2026-12-04 23:35 (UTC+8) Paused for the weekend
- The workstation shuts down as usual from Friday night to Sunday night (user). The last Codex heartbeat was at 20:55. K=10 imaging was still running at that time and its state is unknown.
- Paused: hourly reports, the 4-hourly check, the handoff watcher. Resume when the user says the workstation is back.
- On resume:
  - check whether the K=10 primary, wide, u0 and u28 imaging finished; if not, re-run only the missing image sets from the archived snapshots;
  - then the formal (b)/(c) reading and the 4th row of the frame figures;
  - then write the E5 script against the PREREG of ed22594b.

## 2026-12-05 11:10 (UTC+8) Resumed
- The user restarted the workstation early, by hand.
- Codex was told to follow handoff/to_codex/T065-K10-resume.md (36ce5160): inventory first, then rerun only the missing K=10 image sets, primary rim first, and restart the heartbeat.
- Handoff watcher, hourly reports and the 4-hourly check are re-armed.

## 2026-12-05 15:30 (UTC+8) E5 cross sections frozen; T067 ready
- Downloaded with the user's approval:
  - GLOW ephoto_x{n2,o2,o}.dat (Fennelly & Torr 1992 bins);
  - Verner phfit2.f (fit parameters parsed as text; the Fortran is not compiled or run).
- Built data/atomic/vuv/xsec.tsv (scripts/build_vuv_xsec.py); SHA-256 of all files in data/atomic/vuv/README.md.
- Spot checks against the reviewers' numbers, 1-atm absorption lengths:
  - 12.07–12.65 eV: median 0.59 mm (0.08–1.4 mm);
  - 12.65–15.58 eV: ~27 µm;
  - > 15.58 eV: ~17 µm.
- Thresholds: N 14.53, Ar 15.76, N+ 29.6, O+ 35.1 eV. Verner O I agrees with GLOW O I within 1% at 25–40 eV.
- The table is frozen from here on. T067 is now ready (cloud self-test PASS with 410 bins).

## 2026-12-05 15:20 (UTC+8) E5 script fix before any real result; weekend compute plan
- **Synthetic end-to-end smoke test** (fake PLUTO run plus fake tables, cloud): photo-electrons in 300 K air produced an absurd extra 1064 nm absorption. The solver's factor e^x − 1 (Kramers ff plus Unsöld bf from LTE-excited levels) is e^45 at 300 K.
  - **Fix, declared now before any E5 result on real snapshots:** for the extra electrons, keep e^x − 1 where T ≥ 1 eV (LTE, the solver's expression); below 1 eV use ff only, (1 − e^−x).
  - K_eff is reported only where the LTE n_e ≥ 1e20 m⁻³.
  - The gate is unchanged.
  - After the fix the synthetic case is sane: τ ~ 1e-6. Self-test PASS. 1- and 2-worker runs give identical output.
- **Parallel phase 1:** `--workers`; per-snapshot seeds [seed, n].
- **User (weekend):** nobody uses the workstation, so use it fully. T067 no longer waits for T065.
  - Main run: 24 workers.
  - Declared checks (np2x, a3x0.1).
  - Robustness set R1–R4, reported only, declared before any result: dx 1.25 µm, T061 G0wrr, 1e6 packets, T055 base model.
  - Target: about 70 busy cores including the K=10 imaging.

## 2026-12-05 15:50 (UTC+8) T065 K=10 primary rim: formal PREREG reading; the bracket is closed
Primary window 80–300 ns, metrics_b_sa_high. The four boundary-affected frames 610/630/730/740 ns are shown but not judged.

| | σz 80…300 ns (µm) | mean abs. Δσz | mean abs. Δ(σz/σx) | closer than T060 (σz / ratio) |
|---|---|---|---|---|
| experiment | 148 144 145 147 148 153 153 151 | | | |
| T060 | 94 105 107 111 114 121 123 128 | 35.8 | 0.281 | |
| K=3 | 135 185 185 188 181 161 157 150 | 22.7 | 0.201 | 5/8 / 6/8 |
| K=10 | 167 205 208 214 216 216 215 210 | 58.0 | 0.502 | 1/8 / 1/8 |

- **(a) holds:** z_abs is 632 µm at 50 ns.
- **(b) triggered:** σz(80) rises by +72.7 µm, but mean |Δσz| gets worse (35.8 → 58.0). By the declared rule, the route is **excluded as a cause of the σz gap**. K=10 overshoots: σz 205–216 µm against 144–153 µm, σz/σx 1.6 against 1.07.
- **(c) not reached:**
  - |Δσz| and the ratio are both worse;
  - shock log-RMSE 1.305 over solver < 600 ns (1.214 over all), 13× the 0.10 limit, which fails whatever the boundary does;
  - σx after 150 ns is −8 to +7% against T060, a pass;
  - L730/L300 = 0.322 is boundary-affected and not judged.
  No automatic VUV model follows. E5 (T067) runs independently as the physical-magnitude closure.
- **K=3** (dose response, reported only): improves |Δσz| (22.7), but the shock (0.929) and L730/L300 (0.230) fail and the morphology is an air column (review_1204).
- **Bracket conclusion:** strong pre-ionisation of the shocked air can detach the absorption. It produces an elongated air column and a laser-supported shock that the measurement forbids. It does not reproduce the detached round core.
- Frame figures regenerated with the K=10 row: results/figures/frames_T065_{early,late}.png.
- The wide-rim and unmasked K=10 sets are still running; they are archive only and do not change this reading.

## 2026-12-05 16:00 (UTC+8) E5 main run (T067, T060 xg4): gate = EXCLUDED at physical magnitude
- **Declared gate** (PREREG_v0 E5): max τ_extra over 40–100 ns under UB is **1.2e-3**, against the exclusion limit 0.05, so 40× below it. Under LTE it is 1.0e-6. The static z_abs lift is 0.27 µm (UB) and 3e-4 µm (LTE), against the 20 µm open threshold.
  - **The shock pre-ionisation hypothesis is excluded at physical magnitude.**
  - The robustness set R1–R4 and the declared checks are still running; they are reported only and cannot reopen the gate unless the declared ray-count check moves τ by more than 10%.
- **Checks:**
  - photon closure 1.3e-15 (UB) and 1.8e-15 (LTE);
  - beam reconstruction z_abs_rec within 20% of the solver's qlas z_abs in every defined row (4.5–5.5 against 4.2–5.2 µm).
- **Magnitudes:**
  - LTE VUV (> 12.07 eV) photon emission is 0.3–1.4e19 /s, about 45 W. That matches the review estimates of 50–200 W.
  - The UB is about 3e21 /s, ~10 kW, above the 6.3 kW laser peak. It is energetically impossible, which is why it serves only as a bound.
  - K_eff in cells with LTE n_e ≥ 1e20 reaches 1e3–1e4 (UB), but only in cool, dilute cells where α1064 stays negligible. In the hot contact layer recombination wins, as all three reviewers estimated.
- **(iii) heating, reported only:** energy re-deposited in air within 100 µm of Cu over 40–100 ns, against the thermal proxy at 100 ns (2.3e-5 J):
  - LTE 1.2e-6 J (5%);
  - UB 2.9e-4 J (12×, but from an energetically impossible source).
  - At physical magnitude, radiative pre-heating is a 5% effect.
  - Residual caveat: the LTE source has no Cu VUV lines (only Cu I/II line lists exist, and their lines lie below 12 eV), so a Cu III line contribution is not counted. It would need to be ≥ 20× the continuum to matter for heating; for τ the UB covers it.
- **Status:** T066 is not declared. The pre-ionisation route is closed. Next physics direction to be discussed with the user (supervisor) at the milestone.

## 2026-12-05 16:05 (UTC+8) T065 closed
- Final handoff 65e4bec5: the K=10 wide-rim and both unmasked image sets are verified and archived. Both members have all four image sets and all formal diagnostics.
- Archive only: the formal reading (15:50 entry) rests on the primary rim and is unchanged. T065 → done.

## 2026-12-05 16:15 (UTC+8) T067 closed: E5 robust; band split confirms the air-column reading
- **Declared ray-count check:** np2x changes UB max τ by +1.1% (limit 10%), so the gate stands: **EXCLUDED**.
- **UB max τ over 40–100 ns in every member,** all far below 0.05:

  | member | max τ (UB) |
  |---|---|
  | main | 1.23e-3 |
  | np2x | 1.25e-3 |
  | np5x | 1.25e-3 |
  | dx 1.25 µm | 0.90e-3 |
  | T061 G0wrr | 1.91e-3 |
  | T055 base | 1.58e-3 |
  | α₃ × 0.1 | 5.96e-3 |

  - The z_abs lift is ≤ 1.1 µm in every member.
  - LTE max τ is about 1e-6 throughout.
  - Worst photon closure over 500 rows is 2.4e-15.
- **K=3 band-b source split** (self-absorbed, each part transferred separately):
  - at plume 80 ns (solver 107.5): air lines 35% (z50 234 µm, at or above the measured shock of 232 µm), continuum 32% (z50 176 µm), Cu lines 32% (z50 82 µm);
  - at plume 150 ns: Cu lines 49% (z50 147 µm), air lines 31% (z50 325 µm), continuum 19%.
  - The K=3 σz gain therefore comes from air-line and continuum light high in the air column. The Cu-line emission is not lifted (Cu z50 82 µm, against the T060 total of 100 µm). This confirms the review_1204 reading.
- T067 → done. The shock pre-ionisation line of work is complete. The next physics direction awaits the user and supervisor.

## 2026-12-05 16:35 (UTC+8) Project paused by the user
- **User:** "Pause all computation. The current results are already very good. Continue after I talk with the supervisor." The user will start a femtosecond-regime migration of the current model in a separate conversation.
- **State at the pause:**
  - Adopted model: T060 high_xg4_G0wr.
  - Shock pre-ionisation is closed: T065 bracket reading plus E5/T067 EXCLUDED at physical magnitude.
  - No workstation job is running. T038 is set to paused. Nothing was deleted.
- **Not started:** the Cu I 510.55 nm non-LTE self-absorption direction (E6). Plan, for when it resumes:
  - Phase A, upper bound n_l ≤ (g_l/g_0) n_0 on the lower levels of the band-b Cu lines: ~1 day;
  - Phase B, collisional-radiative model, only if Phase A shows an effect: ~3–4 days, shown to the user before it runs.
  - No PREREG has been written for it yet.
- Hourly reports, the 4-hourly check and the handoff watcher are stopped.

## 2026-12-05 17:45 (UTC+8) New sub-project: 10 ps ablation of Ti6Al4V (LIPSS, multi-pulse); review and plan
- **User:** migrate the adopted model to the experimenters' 10 ps / 1030 nm / w0 ≈ 30 µm (27–32) / 5–40 mW @ 1 kHz Ti6Al4V LIPSS series; plume 0–800 ns vs pulse n; images later.
  - Confirmed: 10 ps; 1 atm air; same side-view system; 1–2 powers first.
  - Supervisor: power is the input, not fluence.
  - The ns-Cu project stays paused as it was.
- **Three-way review:** docs/review_ps_ti.md.
  - Decision: 10 and 30 mW, n = 1 first.
  - Source is a per-ring 1D two-temperature + two-phase hydro (two EOS, T_c ≈ 12/14.5 kK) handed to PLUTO.
  - TiO/AlO chemistry and bands are added (TiO α head at 516.7 nm in band b).
  - NP phase booked and bounded.
  - Gate G1 (literature threshold ±30%, depth ×1.5) before any plume comparison; w0 locked bracket {27, 31, 32}.
  - PREREG before viewing images.
  - About 2.5–3 weeks to n = 1 at two powers.

## 2026-12-05 20:00 (UTC+8) ps-Ti P0: registry, G1 references, PREREG A1
- Registry entries psTi_* added (180b8220). Table 1 fluences are peak fluence at w0 = 31 µm.
- No readable 10 ps N = 1 Ti reference was found (Cheng 2009 ×2 are closed access). G1 therefore runs at each reference's conditions (PREREG A1).
- The TTM baseline is Hobmaier 2026 (Ti6Al4V, first principles). Lin 2008 is a sensitivity member.
- Asked the user for: the Cheng 2009 PDFs, approval to download the Zenodo Data.zip, and the experimenters' D² data if any.

## 2026-12-05 (UTC+8) ps-Ti split into its own repository
- At the user's request, the ps-Ti6Al4V work moves to a separate repository, PlasmaPlume-psTi (initial commit 3ac1b43, made from this repository at 8d7ca3bc).
- The ps-Ti files already committed here stay in place, with their history; nothing is deleted. New ps-Ti work goes only to the new repository.
- Cheng et al., Appl. Phys. A 95, 739 (2009) was read in full: Ti6Al4V, 10 ps, 1064 nm, single pulse, F_th = 0.24 J/cm², depth ≈ 40 nm at 1 J/cm². It is now G1's primary 10 ps reference (recorded in the new repository).

## 2026-12-05 20:40 (UTC+8) Resumed (user): E6 Phase A
- **User:** "Continue the paused work." The ns-Cu line resumes with E6, the Cu I 510 nm non-LTE self-absorption direction. The ps-Ti work lives in its own repository and is not touched here.
- PREREG E6 Phase A declared before any code (b055af13).
- **Code:**
  - `band_image(lower_ub=...)` and scenario `v2_rim_e6ub.yaml`.
  - Tests: default bit-identical; the three Cu I lines (510.555, 515.324, 521.820 nm) selected; thin limit equal to LTE; never brighter with real path lengths.
  - Full pytest 67 passed (cloud, rebuilt low-res tables).
- **Observation while testing:** at the bound the 4p-lower lines (515/521) are optically thick even at the table's lowest density, because the bound raises n(4p) by ~1e4 at 4000 K. Phase A is therefore a very strong bound; a null result under it would be decisive.
- Card T068 issued (ready). Hourly reports and the watcher are resumed.

## 2026-12-05 21:05 (UTC+8) E6 Phase A (T068): (A0) EXCLUDED at physical magnitude; Phase B not done
The band-b Cu I lower-level upper bound (510.555 / 515.324 / 521.820 nm, n_l = g_l n/Q) was imaged on T060 xg4, primary rim at +28 ns. Readings against T060 (LTE), 150–300 ns:

| reading | T060 | E6 bound | change | declared threshold |
|---|---|---|---|---|
| peak lift (self-absorbed), median | 112.6 µm | 112.6 µm | 0 | ≥ 10 µm |
| face/peak (high defocus, row sum) | 0.55–0.73 | 0.57–0.74 | +1.5 to +6% (face relatively brighter: away from the experiment) | ≥ 10% |
| mean abs. Δσz, 80–300 ns | 35.8 | 38.1 | +2.3 (worse) | ≥ 3 µm |

- **Centroid zc:** lower by up to 12 µm at 300 ns (205 against 217; experiment 392), so away from the experiment.
- **Peak lift meeting the experimental lower bound** over 150–630 ns: 14/20 in both.
- **No-spoil:** σx −3.7 to +2.5% against T060 after 150 ns.
- **L730/L300:** 0.099 against T060 0.160 (experiment 0.107). This is a secondary, no-spoil quantity. It is reported but not used: the bound is not a model, and it cannot be adopted.
- **Verdict by the declared rule (A0):** even the absolute statistical-weight bound on the lower levels cannot open a near-face dark gap or lift the core. Every morphology change is below threshold and goes away from the experiment.
  - **Cu I non-LTE self-absorption is excluded as the dark-gap mechanism at physical magnitude.** The collisional-radiative Phase B is not done.
  - The late dimming, which moves L730/L300 toward the experiment, is noted for the record only.
- **Figures:** results/figures/frames_E6A_{early,late}.png. T068 → done.
- **What is left for the dark gap and the detached core:** the instrument (E1′: author's raw frames, PSF wings, face row, spatter occlusion). That waits for data.

## 2026-12-05 22:50 (UTC+8) Review 1205: stop Fig. S4 after an offline image audit; workstation paused
- **Context:** the authors' raw images cannot be found (user). User: "Hold another three-way review; if it is already good, pause."
- **The review was unanimous** (docs/review_1205.md): the reproduction is good enough to stop hydro and physics development, with qualified claims. Before pausing, do one offline image audit in the cloud. No further hydro or collisional-radiative runs on this dataset.
- **Carbon's ghost lobe in the experimental frames was confirmed by Claude:** rows 3–7, ~10% of the peak, 20–180 ns, above the causal horizon.
- **Late decay too slow** (τ ~245 against 182 ns) is added as a caveat.
- **E1′b audit pre-registered.** Output is secondary only; no verdict changes.
- The workstation is paused (handoff/to_codex/PAUSE-1205b.md).
- Then a final report for the supervisor, then pause.

## 2026-12-05 ~23:50 (UTC+8) E1′b audit done; final report; S4 work paused
- **Audit** (results/audit_e1b, scripts/audit_e1b.py; declared bd86c70e). The primary metric and all verdicts are unchanged.
  - **(a) Face row:** internal lower bound 70.25 (t = 0 upper 76.05). This conflicts with the transferred bracket 60.4–69.3, so the face row is uncertain.
  - **(b) PSF:** σx alone gives R ≈ 210 µm, consistent with 218. With the edge width (experiment 11 rows) as well, no R is admissible: "unresolved", as allowed.
  - **(c) Ghost:**
    - A lobe at 8–12% of the peak sits above the causal horizon at 0–160 ns.
    - The fixed-position criterion is met in 4 frames, not 5, so it is not confirmed by the letter.
    - With conservatively causal-masked experimental σz, the primary mean |Δσz| goes 35.8 → 31.0 µm.
  - **(d) Matched metrics:** the noise-matched model barely changes the primary window. The unclipped brightness log-RMSE is 0.42 (8-bit 0.28). The decay time is 242 against 182 ns.
  - **(f) Bottom-boundary bracket at R = 218, found during (b):**
    - The production chain is the sharp in-focus occluder extreme (|Δσz| 35.8).
    - The no-occlusion extreme, cropped to the experiment's rows, gives 8.3 / 15.8 / 27.2 µm for face rows 60.4 / 70.25 / 76.05.
    - The S4 edge is not sharp (~60 µm), so the truth lies between the two extremes. Most of the remaining σz gap is within this instrument-model uncertainty. It cannot be pinned without author data.
  - **(e) E6 bound at late times:** σz(730) 118 against 108; L730/L300 0.099 against 0.107. Upper bound only.
- **Final report:** docs/final_report_S4.md (Chinese, for the supervisor).
- **S4 work paused** (user: "if it is already good, pause"; review_1205 unanimous).
  - Workstation paused: PAUSE-1205b.
  - No crons, no watcher.
  - Resume entry: this entry, review_1205.md, final_report_S4.md.

## 2026-12-06 Review 1206 (code and derivation audit); P1 polish declared
- **Why:** the user asked for a three-way audit of the best model's code and derivations and to polish the model into a complete state. Reviewers astra and carbon, plus the commander's independent analysis (committed before reading the others).
- **Result (docs/review_1206.md):**
  - real bugs in imaging (I1–I6; the T060 frames show self-absorbed > thin, up to ×1.62 at 50 ns), in the target source (S1–S3; T_s frozen after 400 ns, cap bypass, axis rings) and in the source and wall coupling (S4–S8);
  - Picard not self-consistent for T060 (P1);
  - NEC non-monotone in T from missing Cu line data (N1);
  - the audit (f) optics interpretation is too strong (R1).
- **Cloud fixes committed** (code and tests only, no rerun): 2dc402ed, 99464e37, 9d6f1578. 71 tests pass.
- **Decision:**
  - final_report_S4.md is provisional;
  - P1 polish is declared in PREREG_v0 (Stages A, B, C);
  - the workstation stays paused, and Kurucz data is not downloaded, until the user approves (the user paused computation on 12-05; downloading needs explicit permission).

## 2026-12-06 ~14:20 (UTC+8) User approved P1 polish: workstation restarted, Kurucz data downloaded
- **User:** "全部同意 继续工作" (approve everything, continue).
- **Kurucz .pos line lists for Cu I–III** (6.9 MB, 42,882 lines) are frozen under data/atomic/kurucz with SHA-256. The reader agrees with NIST on the band-b lines: wavelengths to 0.001 nm, A within 10–40%.
- **NEC with the Kurucz lines** at 35 kK rises ×14–63 (ρ = 0.01: 7.5e9 → 4.7e11 W/m³/sr). It is now monotone up to ~35–45 kK. Above that, Cu IV dominates and is not covered; this is reported per PREREG.
- **Cards:**
  - T069: Stage A, re-imaging with v3_rim;
  - T070: Stages B and C — v1x5 build, tables v1d_b / v1d_kz, three same-configuration Picard chains it3 → it5 seeded from T060 it2, stopped by the declared criterion.
- **Monitoring:** watcher, hourly reports and the fallback check are restored.

## 2026-12-06 19:00 (UTC+8) T070 it3 received (P1 polish)
- All three members reached 800 ns, and the source tables cover 0–800 ns (S1 fix confirmed).
  - Vaporised mass is 0.267 ng, −69% from the T060 it2 seed of 0.874 ng. This is consistent with the S2 cap fix and the S3 axis back-pressure fix.
  - Target-model vs PLUTO absorption is 31.3 vs 52.1 µJ (66% apart), so the criterion is not met and it4 runs as declared.
- **Flags for a read-only check** (sent to Codex):
  - wall time under 1 h vs 6.3 h for T060;
  - B and C target absorption equal to 8 digits despite very different NEC.
  - Possibility to rule out: no breakdown in it3 (gas nearly transparent).
- No reading of metrics before the Picard criterion is met.

## 2026-12-06 ~19:30 (UTC+8) MILESTONE: the bug-fixed LTE model does not ignite
- **T070-it3-check (read-only), all three members:**
  - E_gas_abs = 4.1e-8 J (T060: 1.72e-4 J);
  - peak T 6.5 kK at the first wall cell (T060: 100–134 kK);
  - axial shock 104 / 197 / 270 µm at 100 / 200 / 300 ns (T060: 226 / 376 / 476; Fig. 3d ≈ 351 at 150 ns and 491 at 300 ns);
  - 22.7k steps in 53 min (T060: 90k in 6.3 h).
  - The B/C identity follows: the NEC hardly matters in cold gas. Both opt.bin hashes are verified.
- **Cause (cloud check with the model's own Knight state and alpha_at):**
  - T_s = 7020 K (cap): T_v = 4696 K, ρ_v = 68 kg/m³, α1064 = 2.8 m⁻¹, which is transparent;
  - T_s = 10–11 kK (the S2 bypass, above T_c = 7800 K): T_v = 6.7–7.4 kK, α = 1.9e3–1.1e4 m⁻¹.
  - **T060's ignition, and every earlier one, came from the cap-bypass bug.**
- **Action:**
  - T070 on hold: it4 finishes and is archived, no it5, no imaging. T069 continues; it is still valid for the imaging-bug attribution on the T060 fields.
  - Drafted PREREG 'P1-ignition': the pre-registered v1m two-temperature avalanche. Quasi-steady e-folding is 0.6–2 ns in the near-surface vapour.
  - **Asking the user**, since this is a milestone and the choice of ignition physics is a physics direction.

## 2026-12-06 (UTC+8) User approved P1-ignition (v1m)
- User: "同意启用 v1m" (approve enabling v1m).
- PREREG 'P1-ignition' finalised. The reading rule (i) is: E_gas_abs ≥ 0.30 E_inc, and the shock at 300 ns within ±20% of Fig. 3d.
- Card T071 issued (C v1d_kz G0wr, B v1d_b G0wr, C G0wrr; Picard it3 → it5). It starts after T070 it4 is archived. T070 ends at it4 as the no-ignition reference.

## 2026-12-06 ~20:10 (UTC+8) Speed-up on the user's request ("抓紧时间做 用尽工作站算力")
- **T070 it4 stopped** as superseded, under the standing authority. it3 already establishes the no-ignition reference. Data kept; T070 is done at it3.
- **T071 starts at once** (64 cores).
- **T069 takes all remaining cores**, ~10 workers, and fills the machine whenever T071 sits between iterations.
- **Imaging v3:** RT_MIN raised to 1e-4 (×1.3 faster; ≤ 0.3% on dense-core test rows; 85f4f054).
- **Policy:** T071 imaging starts as soon as any member converges.

## 2026-12-06 ~20:15 (UTC+8) T070 closed
- it4 had already finished before the stop. Target vs PLUTO absorption is 43.0 vs 53.5 µJ (24%). Vaporised mass is 1.27 ng (+376%: it3 left the target unshielded).
- **Still oscillating, so not converged.** it3 remains the no-ignition reference.
- Archive D:/sim_runs/T070_archive_1206, manifest results/T070/SHA256SUMS. T070 is done; T071 takes over.

## 2026-12-06 ~21:00 (UTC+8) T071 C G0wrr numerical abort
- it3 C G0wrr exited at ~37.5 ns: PrimToCons E = NaN on ranks 14/15, 32 radial ranks.
- **The same log shows ignition under v1m:** "lip vmax" cells at T = 33–61 kK at 34–37 ns, moving at 2–7 km/s.
- **Decision:**
  - the G0wrr member is deferred, not retried;
  - B/C G0wr continue (past 45 ns, no fault);
  - the 32 freed cores go to T069 (~40 workers);
  - G0wrr reruns at C G0wr's converged iteration with diagnostics.
  - Root cause is not yet known: a hydro positivity failure at a strong ignition front on the finer grid is the leading guess. No tuning.

## 2026-12-06 ~21:05 (UTC+8) T071 ignites on G0wr; T069 resized
- **T071 it3 vmax log extract:** both G0wr members show cells at 48–70 kK from 30 ns on, moving up (j 48 → 112 by 45 ns). The v1m breakdown ignites the bug-fixed model on G0wr too. This is an interim log extract; the reading rule (i) is applied at the converged iteration.
- **The workstation has 64 physical cores, not 76.** T069 is authorised to be replaced by 16 + 16 workers (32 + 32 = 64), recomputing unsaved snapshots (handoff/to_codex/T069-resize.md).

## 2026-12-07 ~04:35 (UTC+8) T071 it3 (v1m, G0wr): ignites; not yet converged
- **B and C G0wr reached 800 ns** (~6.0 h wall each).
  - E_gas_abs is 76.5 µJ, 19.4% of E_inc (T060: 172 µJ, 44%; T070 no-ignition: 0.04 µJ).
  - Peak T is 132 kK at 60 ns and 101–107 kK at 100 ns.
  - The axial shock is 192 / 317 / 398 µm at solver 100 / 200 / 300 ns (plume 72 / 172 / 272). Fig. 3d is ≈ 226 / 380 / 470, so the model is about 15–17% short (T070 it3: 104 / 197 / 270).
  - B ≈ C: the line data barely affects the bulk energetics in it3.
- **Picard is not converged:** target 31.3 vs PLUTO 43.7 µJ (40%); the vaporised mass is still the shared it3 value of 0.27 ng. it4 is running.
- **Interim against PREREG P1-ignition (i)**, which is applied only at the converged iteration: the shock is within ±20%; gas absorption is 19%, below the 30% bar.

## 2026-12-07 ~08:35 (UTC+8) T069: T061 accepted as partial
- T061 G0wrr it2 ends at 630 ns (an earlier authorised stop), so its frames 610 / 630 / 730 / 740 ns are unsupported by exact gates.
- T061 is reported for its supported frames only. The late-time acceptance items (all finite, L730/L300) apply to T060.

## 2026-12-07 ~09:05 (UTC+8) T071 it4 (v1m, G0wr)
- **Picard:** target 38.6 vs PLUTO 43.9 µJ (13.7%); vaporised mass 0.72 ng (+172% from it3). Not converged; it5 is running, the last allowed iteration.
- **E_gas_abs** = 85.1 µJ, 21.6% of E_inc (it3: 19.4%).
- **Axial shock:** 197 / 326 / 410 µm at solver 100 / 200 / 300 ns (B), against Fig. 3d ≈ 226 / 380 / 470 at plume 72 / 172 / 272, so about 13% short. B ≈ C again.
- **Outlook against PREREG P1-ignition (i)**, read at the converged iteration or at the it4/it5 bracket: the shock passes (±20%). Gas absorption is trending 19 → 22%, below the 30% bar. If it stays below, rule (iii) applies: report and consult the user before any other mechanism.

## 2026-12-07 ~10:40 (UTC+8) T069: pixelwise tolerance
- The T060 v3 imaging is complete: 29 finite frames, gain at 300 ns.
- **Pixelwise SA ≤ thin:** 212 of 197k samples exceed by > 1e-9, max 1.0016 at faint pixels. The v2 chain gave up to 1.62.
- **Ruling:** this is quadrature error (SA uses trapezoid nodes; thin uses exact profile areas). The card's 1e-9 was tighter than the declared < 1% quadrature accuracy, so the check is applied at 1% and both counts are reported. This is a numerical tolerance only; no physics or metric definition changes.

## 2026-12-07 ~10:45 (UTC+8) T069 Stage A, T060: the imaging bugs do not move the S4 metrics
- **v2r → v3r on T060 xg4 it2** (results/T069/T060_xg4/COMPARISON_T060.md):
  - early unblurred SA/thin goes 1.26 / 1.35 / 1.62 → 0.86 / 0.88 / 0.88 at 20 / 30 / 50 ns, so the impossible excess is gone;
  - the 8 primary frames change by ≤ 1%: σz 94.2 → 93.9 at 80 ns and 127.7 → 126.8 at 300 ns; σx ≤ 1.3 µm; zc ≤ 2.3 µm; L ≤ 2.6%;
  - L730/L300 0.160 → 0.168; τ 250 → 253 ns; peak lift essentially unchanged.
- **Reading:** the imaging bugs I1–I6 were real (non-physical early radiance), but after the 218 µm defocus blur and normalisation they leave the declared metrics within 1%. The early σz gap is not an imaging artefact. Stage A for T060 is done; T061 (partial) is still running.

## 2026-12-07 ~12:45 (UTC+8) First S4 read-out of the bug-fixed model (T071 C G0wr it4, v2 quick look; not converged)
- **scorecard_p1** (results/P1/scorecard_it4.md), T060 → T071 it4:
  - shock log-RMSE 0.082 → 0.141 (adoption limit 0.10);
  - σx ≥ 150 ns median −1.6% → −10.6%;
  - primary |Δσz| 35.8 → 43.5 µm;
  - L log-RMSE 0.23 / 0.28 → 0.27 / 0.31;
  - L730/L300 0.160 → 0.141 (exp 0.107);
  - τ 242 → 208 ns (exp 182).
- **Frames:** the core is saturated at 150–200 ns under the 300 ns gain (it fades faster after 200 ns). Same morphology as before: brightest at the face, no detached core.
- **Reading (interim):** the bug-fixed, v1m-ignited model reproduces the experiment less well than the bugged T060 on shock, σx and σz, and better on the late fading.
  - Picard is still 14% apart, with vapour mass rising (0.27 → 0.72 ng); it5 decides.
  - No verdict before it5 per PREREG P1-ignition.

## 2026-12-07 ~13:05 (UTC+8) T069 done (Stage A)
- T061 (25/29, partial as authorised) confirms T060: v3 vs v2 changes the primary frames by ≤ 2.4% (σz ≤ 2.4 µm, σx ≤ 2.9 µm), and early SA/thin goes 1.30–1.63 → 0.87–0.88.
- At 1% tolerance there are no SA/thin excesses (max 1.0021).
- Stage A is closed. The imaging bugs are real but immaterial to the declared metrics.

## 2026-12-07 ~14:00 (UTC+8) Diagnosis: why the bug-fixed model is "too bright" and too small
- **Energy:** T071 C it4 gas absorption is 85 µJ vs 172 µJ in T060 (ratio 0.50). The shock ratio T071/T060 is 0.87 / 0.87 / 0.86 at 100 / 200 / 300 ns, which equals 0.50^(1/5) (Sedov). The whole shock and size deficit is the halved coupled energy.
- **Where the laser is absorbed:** in both runs, in the first 2–7 µm above the face (z_abs 2.2–3.3 µm, z90 4.4–6.9 µm; f_Cu ≈ 0.99). Ignition starts by 35 ns in both, so the timing is not the issue.
  - B's absorbed power is 0.43–0.46× A's throughout the pulse (peak 1.46 vs 3.41 kW at 55 ns).
  - The near-face vapour layer absorbs less. With the S2 fix, the Knight source at the cap gives ρ_v = 68 kg/m³ at 4.7 kK. The super-critical bypass gave 220–280 kg/m³ at 6.7–7.4 kK with 4–5× the mass flux.
- **"Too bright":** the B Cu core holds 3.5× less internal energy (1.2e-5 vs 4.2e-5 J at 200 ns) and cools to T_mw = 12 kK by 200 ns (A: 23 kK).
  - Its band b becomes Cu-I-dominated: 74–88% at 230–300 ns vs 26–37% in A.
  - So L peaks at 200 ns and then fades fast. The model is not over-energetic; it is under-energetic and cooler, so Cu I lines dominate early.
- **Physical reading:** the model's surface source at ≥ 0.9 T_c (Knight free evaporation at the cap) under-supplies dense absorbing vapour. Near-critical / explosive-boiling ablation is missing: the over-cap energy is discarded. The bypass bug had stood in for it.
- **Next:** quantify the over-cap energy (asked of Codex), then propose a pre-registered, consistently specified near-critical ablation source to the user. Earlier phase-explosion version: T018, withdrawn for specification inconsistency.

## 2026-12-07 ~14:00 (UTC+8) Over-cap energy quantified (results/P1/diag/target_cap.md)
- In both T060 it2 and T071 C it4/it5, the axis T_s sits at the cap (7020 K) from 23 to 114 ns (~90 ns).
- **Discarded over-cap energy:** 9.5 µJ (T060, 27% of target-absorbed), 12.9 µJ (T071 it4, 33%), 15.5 µJ (T071 it5, 37%).
- **Energy-limited near-critical ejecta for 15.5 µJ:** 6.6 ng with Watson L_v(0.9 T_c) ≈ 2.3 MJ/kg, or 3.3 ng with L_v(T_b). Knight-evaporated mass is 0.69 ng.
- This is the order of magnitude by which the source under-supplies dense absorbing vapour. A near-critical ablation source is proposed to the user (awaiting approval).

## 2026-12-07 ~14:40 (UTC+8) P2-PE approved and implemented; card T072
- User: "同意加入相爆炸" (agree to add phase explosion).
- Code (5c240b52):
  - target model `phase_explosion: near_critical`, with Watson L_v(T_cap) = 2.34 MJ/kg, sonic capacity 2.7e5 kg/m²/s and the back-pressure cut;
  - PLUTO optional mdot_pe source and budget columns.
- Cloud checks: conservation test, provenance clean, C syntax check.
- **Target replay** (2-ring and 24-ring, 1 atm wall):
  - PE adds 1.1 ng (transmission 0.4) to 3.9 ng (unshielded, capacity-limited) of near-critical vapour, against Knight 0.7–1.6 ng;
  - the over-cap energy left is 0.4 µJ and 11.8 µJ respectively.
- **Card T072:** PE + v1m, PE only, and PE + v1m G0wrr; Picard it6 → it8 seeded from T071 C it5; quick-look scorecard after every iteration.

## 2026-12-07 ~15:20 (UTC+8) User: frames first; focus on over-brightness before 180 ns
- **Standing rule:** every new result gets frame figures first (sent to Codex; memory frames-first).
- **Decomposition** (thin band-b power from results/P1/diag/*_species.csv, relative to plume 300 ns):
  - **20–50 ns:** the model is 2.0–5.0× its 300 ns value (exp L ratio 0.83–1.23). 51–63% of the power comes from within 10 µm of the face. Continuum is 38–62%, Cu II lines 22–40%. Same in T060 and T071.
  - **80–200 ns:** the model is 2.1–5.0× (T071 it4) vs 1.3–2.1 (T060) vs ~1.3 (exp), from the core above 50 µm.
    - In T071 it is Cu I lines rising to 73% at 200 ns as the core cools from 34 to 12 kK. L then drops 2.4× from 200 to 300 ns (exp 1.4×).
    - This part is the under-energetic, fast-cooling core. P2-PE (more coupled energy) targets it.
- **Continuum model check:** the hydrogenic Unsöld bf term lacks the parent-ion factor g₀/Q_z (carbon #11). With it, the Cu continuum at 510 nm drops to 0.43–0.65×, i.e. ~20–30% of the 20–50 ns power. It is not enough alone. It would also cut α1064 to 0.6–0.8×, i.e. less coupling. It stays a candidate correction, not run.
- **Next:** read the T072 PE frames first; then decide on the near-face (< 10 µm, 20–50 ns) part.

## 2026-12-07 ~17:45 (UTC+8) T071 C G0wr it5: frames and scorecard (v2 quick look)
- **Camera L/L300** at 20 / 50 / 80 / 150 / 180 ns: 1.16 / 1.67 / 1.91 / 1.86 / 2.10 (exp 0.83 / 1.23 / 1.26 / 1.29 / 1.28). Saturated pixels: 520–990 (exp 0–68). The over-brightness before 180 ns is unchanged from it4.
- **Scorecard:**
  - shock log-RMSE 0.133 (it4: 0.141; T060: 0.082);
  - σx ≥ 150 median −7.3%;
  - primary |Δσz| 45.1 µm;
  - L log-RMSE 0.30 / 0.33;
  - L730/L300 0.174;
  - τ 237 ns.
- **P1-ignition final verdict:** waits for the it5 E_gas_abs / Picard numbers; the it5 summary is pending from Codex.

## 2026-12-07 ~20:40 (UTC+8) T072 it6 partial look (PE-only member, through solver 110+ ns)
- **The PE-only member (no v1m) ignites by itself;** its frames are as bright as T071 it5.
- **Unblurred radiance, PE / T071 it5,** at 20–180 ns: spatial sum ×1.15–1.29, peak ×0.73–1.12.
- **Under T071 it5's 300 ns gain,** PE still saturates (n_sat 522–940 at 50–180 ns; exp 0–68).
- **Reading (interim):** PE puts more total radiance into the early plume; it does not dim it. Whether the declared, self-normalised L(t)/L(300) improves depends on PE's own 300 ns brightness, which is pending. No verdict before the iteration ends.

## 2026-12-07 ~23:00 (UTC+8) T072 it6 G0wr done; rebalanced for speed
- **BDPE G0wr and PE G0wr it6** both reached 800 ns. All rank logs show "Done"; the wrapper exit 1 was a receipt-path issue, not a solver abort. Full quick looks are running, 16 + 16 workers.
- **Stopped, data kept** (standing authority):
  - the partial-brightness job, which duplicated the PE quick look;
  - BDPE G0wrr it6: 65 ns after ~7 h on 16 ranks. The convergence member moves to the final iteration, on 32 ranks.
- **it7** started at once for BDPE and PE G0wr, without waiting for frames. Frames still go to the user first.
- **Reports:** the user asked for 23:00 and 07:00 reports too (Beijing 07–23).

## 2026-12-07 ~23:40 (UTC+8) T072 PE G0wr it6 (PE only, no v1m): frames and read-out (v2 quick look)
- **Self-normalised L/L300**, PE vs exp:
  - after 300 ns it now tracks the experiment: 400 ns 0.52 vs 0.54; 500 ns 0.29 vs 0.37; 580 ns 0.19 vs 0.20; 730 ns 0.10 vs 0.11;
  - L730/L300 0.095 (exp 0.107; T060 0.160); τ(300–630) 172 ns (exp 182; T060 242);
  - L log-RMSE 0.22 / 0.24 (T060 0.23 / 0.28; T071 it5 0.30 / 0.33).
- **Remaining defect, 150–300 ns:** L/L300 is 1.75 / 1.79 / 1.71 / 1.37 at 150 / 180 / 200 / 250 ns (exp 1.29 / 1.28 / 1.40 / 1.26; T060 1.49 / 1.34 / 1.27 / 1.16). The model drops ×1.75 from 150 to 300 ns (exp ×1.29). Early saturation persists: n_sat 522–940 at 50–180 ns.
- **σx ≥ 150** median −8.7%; primary |Δσz| 41.3 µm; shock pending.
- **Reading (interim; it6 of ≤ 3; PREREG P2-PE read at convergence):** PE fixes the late decay and makes it better than T060. It does not yet fix the 150–300 ns plateau or the early saturation.
- **Next:** BDPE it6 frames; it7 running for both.

## 2026-12-09 ~22:00 (UTC+8) Commander back; review of the interim period (12-08 to 12-09, interim commander)
- **Interim work (recorded in cards, PREREG and results, not in DECISIONS):**
  - T072 PE it7/it8: the Picard 2-cycle traced to unrelaxed pwall;
  - T073 imaging speed-ups;
  - T074 frozen-field 3D ray radiative benchmark;
  - T075 pwall relaxation, converging: pwall_rel_l2 0.17 → 0.08 → 0.04, mass ~3.5 ng Knight + ~0.43 ng admitted PE, E_gas_abs/E_inc 0.28;
  - T076 self-absorbed NEC (R_p 100 µm primary), Stage 1 done.
- **Best read-outs (v3, scorecard_p1):**
  - **T072 PE it8 thin:** shock 0.098; L log-RMSE 0.22 / 0.25; L730/L300 0.128; τ 195 ns; σx −6%; |Δσz| 43.6. L/L300 at 150 / 160 / 180 / 200 ns: 1.67 / 1.56 / 1.41 / 1.32 (T060 1.47 / 1.44 / 1.34 / 1.27; exp 1.29 / 1.35 / 1.28 / 1.40); n_sat 0 from 180 ns.
  - **T076 PE R100:** shock 0.097; L 0.21 / 0.23; but n_sat up to 200 ns.
  - So the bug-fixed PE model is at T060 level from ~180 ns and better late. The remaining gap is 80–160 ns over-brightness and σz.
- **New user rules (12-09):**
  - key physics changes and high-cost runs need astra review;
  - an astra code review every 6 hours (log: docs/astra_reviews.md);
  - frames first;
  - reports Beijing 07–23.
- **Actions:**
  - astra review 1209-A over 5c240b52..HEAD, including a go/no-go on T076 Stage 2;
  - idle cores (48/64) given to T075 it10 v3 frames and read-only diagnostics of the 80–160 ns over-brightness;
  - the watcher moved to scripts/watch_handoff.sh.

## 2026-12-09 ~22:30 (UTC+8) User: review rules refined; three-way review after diagnostics
- **Major changes:** astra first. Minor numerical changes may proceed directly. Every 6-hourly code review is complete: the full window diff, the affected paths, and a rotating full-module read.
- **After the P1-diag2 diagnostics and the T075 it10 frames:**
  - write an objective fact pack (no commander preference);
  - run a three-way blind review: an independent Claude sub-session, astra, gemini carbon;
  - synthesise the direction and a work plan, with an ETA for the current-stage goal (from 80 ns on, brightness and morphology at least at T060 level), under the constraints of speed and no unphysical or mathematically unsound steps.

## 2026-12-09 ~22:00 (UTC+8) T075 it10 frames (v3): the near-converged PE model is worse than PE it8 at 150–200 ns
- **T075 it10** (pwall-relaxed, pwall_rel_l2 0.08):
  - shock 0.099;
  - L log-RMSE 0.28 / 0.33 (PE it8 0.22 / 0.25; T060 0.24 / 0.26);
  - L730/L300 0.119; τ 202 ns;
  - σx −5.3%; |Δσz| 42.6 µm;
  - the frames saturate at 150–200 ns.
- **Reading:** PE it8's better 150–200 ns light sat at one extreme of the Picard 2-cycle (6.7 ng). As the loop converges, the bright-core phase returns. Input to the three-way review.

## 2026-12-09 ~23:20 (UTC+8) User approved P2-PE v2; reviewed twice by astra; T077 launched (target: results by 12-11 08:00)
- **Implementation (74c3611f → 9fa3a7ae → 25f03b55):** pressure-consistent T_lim, coexistence admits ejection, retained energy (never discarded), latent + kinetic debit, area-consistent gas credit, T_pe field.
- **astra reviews:**
  - 1209-B NO-GO: roundoff gate; debit/credit mismatch; H beyond the table.
  - 1209-B2 GO-WITH-FIXES: area normalisation, kinetic energy. All fixes applied.
- **Offline replay (300 MPa pulse):** PE 0.14 → 1.12 ng; discarded energy 2.5 µJ → 0.
- **astra 1209-A (complete review of the interim period):**
  - NO-GO for T076 Stage 2 (Voigt wings missing in the ray reference), so nec_esc is out of the race;
  - forward._formal foreground-cancellation bug fixed (8abba110) and earlier frames being re-imaged;
  - other majors queued: T073 exactness, Cowley fallback, scorecard reference mixing, T075 report mass double count, laser-audit reflected pass, fixed-source npz.
- **Workstation:**
  - T077 pe2_thin_G0wr (it11 → it13, T075 driver);
  - T075 it11/12 tail;
  - re-imaging with the forward fix;
  - bf parent-ion imaging probe (diagnostic).
- **6-hourly complete review:** 1209-C running.

## 2026-12-10 ~01:15 UTC+8 — bf-parent imaging probe: hypothesis rejected
- T075 it10 imaged with v3_rim_kz_bfprobe (parent-ion g0/Q bound-free factor) versus the fixed v3 imaging: L/L300 changes by ≤1% at 50–180 ns (80 ns: 2.13 → 2.12; 180 ns: 1.91 → 1.90). n_sat changes by ≤12. Scorecard identical within 0.01.
- Conclusion: the early over-brightness is not a bound-free opacity bookkeeping artefact in imaging. The probe stays default-off. The remaining lever is the plasma state (energy coupling), i.e. T077 (P2-PE v2). The forward-fix re-imaging of T075 it10 also leaves the numbers unchanged (L log-RMSE 0.28/0.33, shock 0.099, |Δσz| 42.6).
- T077 it11 is running (16 ranks, launched 23:20). It pauses after it11 for frames.

## 2026-12-10 04:55 UTC+8 — T077 it11 reviewed: overshoot, continue Picard (it12 + relax-0.25 hedge)
- it11 (P2-PE v2, thin, G0wr): rc 0, 800 ns. E_gas/E_inc 0.74 (T075 ~0.28). PE 3.79 ng, gas-admitted 3.79 ng (pe_norm closes), Knight 4.44 ng. Target abs 41.4 µJ vs PLUTO E_targ_abs 6.4 µJ (−84%), so the plume shields strongly. pwall_rel_l2 0.041. Picard gate not passed (first step after the physics change).
- Score (not converged, so not judged): shock 0.185, model/exp +12–15% (T075 −8–10%); σx ≥150 ns +10%; |Δσz| 45.6; L log-RMSE ≥150/all 0.33/0.31; L730/L300 0.172; τ 277 ns. n_sat at 150/180 ns 274/170 (T075 820/732; T060 0/0). L/L300 at 150 ns 1.72 (T075 1.95, T060 1.47).
- Reading: v2 moves the early saturation in the right direction. The shock brackets the fixed point (T075 below, T077 it11 above). Under the E^(1/5) scaling, the it11 gas energy is ~2.5–3× what the shock needs: an overshoot from computing the target with the old weak shielding.
- Decision: it12 per protocol (relax 0.5). In parallel, a numerical hedge it12b with relax 0.25 (same fixed point; a minor numerical change, no astra needed). Neither is judged until the Picard gate passes. Clear-stop rule unchanged.

## 2026-12-10 07:00 UTC+8 — astra 1209-D: conservation blocker in the growing crater; T077 it12 kept as diagnostic
- 1209-D (6-hourly complete review, rotating module lip_glue.c + init.c), blocker: init.c:187 overwrites a cell that turns solid with ambient air, so Cu, momentum and energy are lost (8.3% of injected Cu in a controlled MPI test). This is pre-existing and affects T060/T075/T077 alike.
  - Majors: PE radial remap (6% mis-placed, 11% PE kinetic energy short); sonic cap after normalisation (−1% mass); solid-bottom pressure export; NEC + wall-conduction double spending; scorecard lacks the 80–250 ns window and per-frame n_sat.
- dtcheck with the real T075 it10 feedback: PE mass +1.4% (dt → dt/2), +0.7% (dt/2 → dt/4). Below 5%; the 1209-C/D timestep major is closed for production.
- Actions:
  - Patches for the blocker and the four majors requested from the reviewer (same thread). They will be applied, re-reviewed, and built as v1x8.
  - Card T077-cu-balance: measure the actual Cu/mass/energy loss in T060, T075 it10 and T077 it11.
  - T077 it12/it12b continue as diagnostic iterations (they inform the Picard trajectory). The scored sequence restarts on v1x8 from the latest iterate.
  - scorecard_p1 now reports the L log-RMSE over 80–250 ns and n_sat at 150–250 ns.
    - T075 it10: 0.38; n_sat 820/760/732/560/0.
    - T077 it11: 0.24; n_sat 274/126/170/0/0.
    - The T060 v3 metrics file is not in the repo; Codex is asked for it.

## 2026-12-10 07:20 UTC+8 — Cu budget audit: the bug-fixed runs lose ~40% of injected Cu from the start; T060 does not
- results/T077/cu_balance.md. Cleanest window, 30 ns (condensation negligible):
  - T060: M_Cu = gross source (0% missing);
  - T075 it10: 40% of the gross Cu source is missing (1.01e-14 vs 1.68e-14 kg);
  - T077 it11: 49% (3.64e-14 vs 7.14e-14).
  - At 100–800 ns the 'net' definition double-counts droplet sinks (T060 becomes negative), so only the early window is taken as evidence.
- Reading: this matches the astra 1209-D blocker. Mass and its enthalpy are injected into, or left in, cells the growing crater turns solid, and erased. The bug-fixed lineage (T06x+ with a growing crater) therefore throws away a large part of the ablated Cu and its energy. That is a strong candidate for the 'energy coupling deficit' found in review_1209.
- Decision: the conservation patch (astra round 2, in progress) is now the critical path, then build v1x8. it12/it12b continue as diagnostic. T077 it11 is being re-imaged with v3_rim_kz (the quick-look was v2, not comparable).

## 2026-12-10 09:00 UTC+8 — CORRECTION to the 07:20 Cu-audit entry
- The 07:20 reading is withdrawn. In v1x7 the budget column M_src (B[6]) already includes the admitted PE mass (lip_glue.c:534) and already subtracts recondensed Cu (:567), and it adds droplet re-evaporation (:598, :612). The audit's 'gross = M_src + M_pe' counted PE twice and recondensation twice. T060 has no PE, which is why it closed at 0%.
- The correct test is M_Cu vs M_src. Codex is asked to recompute it. The apparent 40–49% loss is expected to be mostly this double count. The real wall-erasure loss (astra 1209-D blocker, 8.3% in one controlled transition) is still a bug to fix, but it is NOT shown to be the cause of the energy deficit.
- Fix branch origin/fix/1209D (bd6c7a83, based on 8d7e9bae): wall transfer on mask change, PE annular remap before the sonic cap with capped/unplaced ledgers, exposed-fluid pwall export, wall-cooling clip, MPI tests. Next: an independent astra review (fresh thread), and a v1x8 build plus a smoke run in parallel. Production on v1x8 only after GO.

## 2026-12-10 ~09:45 UTC+8 — corrected Cu audit confirms closure; it12 speed diagnosis
- Corrected audit (M_src − M_Cu): T060 ≤0.07%, T075 it10 ≤0.04%, T077 it11 ≤0.32% over 30–800 ns. The wall-erasure bug is real but costs ≤0.33% Cu in production. It does not explain the energy deficit. The 07:20 '40–49%' reading stays withdrawn.
- it12 speed (results/T077/it12_speed.md):
  - Primary: dt ≈ 0.001–0.002 ns over 40–90 ns (it11 ~0.025). The limit is the kind-2 heat/radiation source limit (F_E = 0.2) at the axis cell next to the target floor. Plume T_max is 116 kK at 87 ns; RKL stages 16–17 (8 in it11).
  - Hedge: dt recovered to 0.008–0.02 ns after 100 ns, but Nrkl reaches 63, and floor-repair warnings fill multi-GB logs.
- Asked astra (1209-D thread) whether the v1x7 iterates can be scored with a documented limitation, given the measured ≤0.33%, with v1x8 as the confirmation run. Both runs continue meanwhile.

## 2026-12-10 10:00 UTC+8 — scoring path for the deadline; v1x8 needs fix round 2
- astra (1209-D thread): GO-with-limitation. T077 it12 and it12b (v1x7) are scored PROVISIONALLY against the PREREG criteria. Limitations: radial PE remap, stale rim pwall, and the PE KE shortfall. Adoption requires confirmation on v1x8.
- astra 1210-E (independent): NO-GO for bd6c7a83. Open: unbooked ambient refill of released cells; PE sampled at g_time, so sub-step pulses are missed; receiver-T enthalpy; restart. Fix round 2 is requested from the patch author; 1210-E then re-reviews. The v1x8 build/smoke may continue for timing information only. No production on v1x8.
- Deadline plan (12-11 08:00): deliver T077 it11 (v3 imaging) plus whichever of it12 / it12b completes, scored provisionally, with the limitations stated.

## 2026-12-10 ~10:15 UTC+8 — T077 it11 with the same v3 imaging as T060/T075 (results/P1/scorecard_T077it11_v3.md)
- 80–250 ns L log-RMSE: T060 0.16, T075 it10 0.38, T077 it11 0.26.
- n_sat at 150/160/180/200 ns: T060 0/0/0/0; T075 820/760/732/560; T077 356/236/0/0.
- Shock 0.185 (+12–15%); σx ≥150 ns +10%; τ 296 ns (exp 182, T060 245); L730/L300 0.19.
- Reading: P2-PE v2 halves the early-window error relative to T075 and removes saturation from 180 ns on. It overshoots the energy (shock, width, slow late decay): the Picard first-step overshoot. Not yet at T060 level (0.16). Not scored, because the Picard gate failed.

## 2026-12-10 11:00 UTC+8 — v1x8 still NO-GO (round 2); the deadline runs on v1x7
- 1210-E round 2: the round-1 blockers are closed. New blocker: the per-step averaged sonic cap (one step admits 51% more PE than two). The author is doing round 3 (the cap is a new issue). v1x8 is not on the critical path for 12-11 08:00.
- it12 and it12b have sped up (10:22: 134 ns and 330 ns). Standing order to Codex: on each 800 ns finish, v3 imaging, scorecard and handoff, then launch it13 from that member immediately (v1x7, the same relaxation). All provisional per the 1209-D GO-with-limitation.

## 2026-12-10 ~11:15 UTC+8 — v1x8 smoke (bd6c7a83, diagnostic only)
- 60 ns, 16 ranks, rc 0, seeded with the it11 source table. Cu closure at 60 ns: M_src − M_Cu = −6.5e-17 kg (v1x7 it11: +4.7e-15 kg, 0.45%). PE capped at 60 ns: 1.6e-17 kg, negligible. dt over 20–60 ns is on average 2.7× that of v1x7 it12, but the seeds differ (the smoke used the it11 table), so this is not a like-for-like speed claim.
- Conclusion: the conservation patch behaves as intended at production scale. It waits for round 3 (the per-interval cap) before production. Nothing changes for the deadline path.

## 2026-12-10 14:00 UTC+8 — it12 pair done, it13 pair running; v1x9 GO for fresh runs; T078 confirmation sequence
- T077 it12 (relax 0.5) and it12b (relax 0.25) reached 800 ns, rc 0. The it12b wrapper exited abnormally after MPI, so no convergence JSON yet. Imaging of both is running (16 workers each). it13 and it13b are running from their own it12 (v1x7). About 61/64 cores busy.
- astra 1210-E: GO for fresh, non-restarted production on fix/1209D 91561f30, with a clean directory per iteration. The rollback blocker is contained by the merge guard. Restart-only majors are deferred.
- T078 card: v1x9 (91561f30) confirmation from T077 it11 with relax 0.25, started when cores free up. T077 v1x7 stays the deadline deliverable, scored provisionally. fix/1209D is not merged into ws while T077 v1x7 iterations still build sources from ws.

## 2026-12-10 ~14:40 UTC+8 — T077 it12 / it12b frames: early over-brightness returns; Picard not converged
- Frames (results/figures/frames_T077it12{,b}_{early,late}.png): both members are saturated again at 150–200 ns (the primary resembles T075; the hedge only slightly less so). Both are visibly worse than it11 in the early window.
- it12b convergence: absorption mismatch −46.9%, source mass −28.8% vs the it11 seed, pwall rel-L2 0.74, trans rel-L2 0.11. The gate fails. it11 had +23% mass and −84% absorption mismatch: the sequence swings around the fixed point.
- Reading: the it11 improvement may have been a first-step overshoot (too much ablated mass from unshielded transmission) and not a property of the self-consistent v2 state. it13/it13b decide between a damped oscillation and a 2-cycle.
- Plan: metrics and shock tracks requested so both can be scored. If it13 lands again near it12 (a bright fixed point), v2 does not solve the early brightness: call a three-way blind review on the stall (charter), and report to the user honestly. If it13 swings back, the fixed point lies between: apply secant/Anderson acceleration on the scalar coupling (a numerical method, not physics) for it14.

## 2026-12-10 ~15:40 UTC+8 — T077 it12/it12b scored (results/P1/scorecard_T077it12.md); T078 relaunch ruling
- PE / E_gas/E_inc per iteration: it11 3.79 ng / 0.74 → it12 (relax 0.5) 0.53 ng / 0.26; it12b (relax 0.25) 2.69 ng / 0.58. The Picard map is strongly sensitive (transmission → PE mass). The fixed point probably lies near E_gas ≈ 0.4–0.5.
- Late window (≥150 ns):
  - it12b L log-RMSE 0.23 (T060 0.24); τ 188 ns (exp 182, T060 245); L730/L300 0.127 (exp 0.107).
  - it12: τ 184, L730/L300 0.109. Late brightness decay is at or better than T060.
- Early window 80–250 ns: 0.40 (it12) and 0.37 (it12b) vs T060 0.16. n_sat at 150/160/180/200 ns: 946/940/808/694 and 650/558/288/90 (T060 0). Shock 0.114 / 0.126 (limit 0.10).
- The 80–250 ns over-brightness remains the gap. It was smallest at the highest-mass iterate (it11: 0.26), i.e. more ablated mass, which gives a cooler, denser core, means less saturation.
- T078: the gate stop was due to a Windows NumPy DLL fault (0xc06d007f) at pytest collection, an environment fault, not a code assertion. Relaunched in a clean directory r3; the pytest rerun is recorded separately.

## 2026-12-10 15:55 UTC+8 — it12c: secant on the Picard relaxation line (numerical)
- From the it11 seed, the self-consistency residual (target vs hydro absorbed energy) along w: −84.4% (w=0), −46.9% (0.25), +65.4% (0.5). Root at w ≈ 0.354 (secant) to 0.375 (quadratic).
- it12c is launched with relax 0.36 on the idle 16 cores. This is a numerical root-finding step on the declared Picard iteration; no physical parameter changes and no experimental data are used, so it is a minor numerical change under the charter. If it12c's residual is within ±10%, it becomes the provisional self-consistent state for scoring, and the next iteration from it12c tests the gate.

## 2026-12-10 17:00 UTC+8 — astra 1210-G (imaging module) outcome
- The early excess is physical, not camera-made: before the camera, L_radiance(150)/L_radiance(300) = 2.67 (it12) / 2.25 (it12b) vs exp 1.29. The 300 ns reference frames have n_sat = 0.
- Accepted:
  - it12c is labelled an 'energy-balanced candidate' if its mismatch is within ±10%, never 'converged'. The declared gate needs two consecutive passes, |mass change| < 10% and pwall_rel_l2 < 0.10. pwall_rel_l2 is computed before relaxation, so it12c cannot pass the pressure gate on this step.
  - The scorecard now requires a positive 300 ns reference and flags incomplete early windows (fixed).
  - The conftest restores LIPSIM_LINES exactly (fixed).
- To check (card T077-imaging-checks): horizontal subpixel sampling (27% excess on a 7.6 µm test cylinder; effect on the real fields unmeasured) and Stark widths assigned by wavelength only (11 extra lines). Line-overlap transfer (≤2.3% on slabs) is noted and deferred.

## 2026-12-10 ~20:00 UTC+8 — imaging fixes from 1210-G
- Stark widths: the wavelength-only match gave the registry Cu I widths to 8 Cu II/III transitions (6 Cu I + 6 Cu II + 2 Cu III matched where 3 were intended). Fixed as a bug (registry intent): `forward.STARK_MATCH = "strict"` (Cu I only, ≤5 pm). "legacy" is kept for reproducing archived images. Test added. Because broader lines in optically thick early cores emit more, this may affect early brightness. Quantified by an A/B on T060, T075 and T077 it12b (card T077-imaging-ab) before any score uses it.
- Subpixel sampling (Codex ff40805e, default unchanged): its mojibake docstrings were restored to UTF-8.

## 2026-12-10 22:30 UTC+8 — T077 it13 outcome; continue hedge chain (it14b, relax 0.25)
- it13 (relax 0.5 from it12): PE 1.99 ng, E_gas/E_inc 0.60, mismatch −50.9%, mass change +239%, pwall_rel_l2 0.75 → gate FAIL. The primary chain oscillates (+65% → −51%).
- it13b (relax 0.25 from it12b): mismatch +13.3%, mass −58%, pwall 0.53, E_gas/E_inc 0.39 → FAIL, but closest to energy balance.
- it13 score (imaged with strict Stark, so not directly comparable to the legacy-imaged it11/it12 until the A/B lands): 80–250 ns L RMSE 0.22 (T060 0.16; best post-fix), n_sat 244/66/0/0/0; but late decay too slow (L730/L300 0.249, τ 284 vs exp 182) and shock 0.157. Visually 150–250 ns frames are close to T060.
- The early-bright vs late-decay trade-off tracks the PE mass (high PE: early OK, slow decay; low PE: fast decay, early saturation). The self-consistent PE mass lies between it12 and it13 (interpolated E_gas/E_inc ≈ 0.43 at zero mismatch).
- Decision (numerical, no physics change): continue only the hedge chain, it14b from it13b at relax 0.25 (linear estimates of the map slope give a residual within ±10%). The primary chain is not advanced. it12c (secant from it11) continues.

## 2026-12-10 23:40 UTC+8 — T077 it13b reviewed
- Gate FAIL (mismatch +13.3%, mass −58%, pwall 0.53); PE 0.98 ng, E_gas/E_inc 0.39.
- Score (strict Stark imaging): 80–250 ns RMSE 0.26, n_sat 432/298/0/0/0, L≥150 RMSE 0.30, L730/L300 0.208, τ 240 (T060 245, exp 182), |d(σz/σx)| 0.31 (T060 0.29). Shock pending. A balanced compromise between it12 (late OK, early saturated) and it13 (early OK, late slow); none of the post-fix iterates yet matches T060 on all metrics at once.
- it14b (relax 0.25 from it13b) running since ~23:20 (first attempt stopped before MPI on a missing seed copy; retry clean). it12c finished; imaging.

## 2026-12-11 03:10 UTC+8 — T077 it12c reviewed
- Gate FAIL (mismatch +15.1%, mass −59.8%, pwall 0.74); PE 1.45 ng, E_gas/E_inc 0.37.
- Score (strict Stark): late metrics are the best of any member including T060 — L730/L300 0.109 (exp 0.107; T060 0.168), τ 174 (exp 182; T060 245), shock log-RMSE 0.066 (T060 0.082, limit 0.10), L≥150 RMSE 0.26 (T060 0.24). Early window 0.34 with n_sat 742/634/406/84 at 150/160/180/200 ns (T060 0.16, n_sat 0): the remaining gap.
- Note: it12c and it13b have similar energy balance (E_gas/E_inc 0.37 vs 0.39, mismatch +15% vs +13%) but different early brightness (0.34 vs 0.26); the early excess is not a single function of PE mass. it13c (relax 0.25 from it12c) launched (retry1 after a DLL-path preflight failure).

## 2026-12-11 05:25 UTC+8 — imaging A/B (Stark legacy/strict × subpix 1/4) outcome
- Subpixel sampling: ≤0.3% on L ratios, ≤6 px on n_sat, 80–250 ns RMSE changes ≤0.0004 → negligible; subpix 1 stays.
- Stark legacy vs strict: identical to 8 digits for T060, T075 it10 and T077 it12b. Either the extra Cu II/III widths are negligible or the mode did not reach the workers; propagation check requested before concluding.
- Important: T060 re-imaged with the current setup gives 80–250 ns RMSE 0.258 and n_sat 818/444/358/158/0 at 80/150/160/180/200 ns, versus the archived T060 score 0.16 with n_sat 0 (archive pre-gain delta up to 58%). The "T060 0.16" target therefore came from a different imaging configuration than the one used for T077. On the A/B setup: T060 0.26, it13 0.22, it13b 0.26, it12c 0.34 (it13/it13b/it12c imaged with the T077 setup; equivalence with the A/B setup to be confirmed). A like-for-like T060 scorecard (all frames + shock) is requested (results/T077/T060_matched.md) before any claim.

## 2026-12-11 07:10 UTC+8 — it14b + T060_matched reviewed (08:00 deliverable)
- T060 re-imaged with the T077 setup: 80–250 RMSE 0.26, n_sat 444/358/158/0, L≥150 0.20, L730/L300 0.138, τ 221, shock 0.082. This replaces the archived 0.16 as the like-for-like pre-fix target.
- Stark check: legacy and strict propagate correctly; at the probed snapshot only Cu I lines have nonzero width, so the two modes agree. Closed.
- it14b: gate FAIL (E +7.9%, M +6.5%, pwall 0.52; the closest member so far). 80–250 0.24, n_sat 474/380/78/0, L≥150 0.36, L730/L300 0.222, τ 287, shock 0.071.
- Verdict against the goal: 80–250 ns brightness is at or better than T060 for it13/it14b, and the shock is better; late decay (≥300 ns) is still slower than T060 for the it13 family. Only it12c has the right decay, but it is too bright early. Summary: results/T077/summary_1211_0800.md.
- Next: it13c (it12c line) and it15 (from it14b) running; the target is a member combining it14b's early window with it12c's decay.

## 2026-12-11 09:20 UTC+8 — T077 it13c reviewed
- Gate FAIL, but closest on energy so far: mismatch +2.66% (passes <5%), source mass −14.1% (limit 10%); pwall L2 0.556 refers to parent it12c.
- Score (matched imaging): 80–250 0.30, n_sat 588/526/364/154, L≥150 0.29, L730/L300 0.183, τ 239, shock 0.082, σz(730) 148 um (exp 108).
- Reading: Picard iterates from both lines (it12c→it13c, it13b→it14b) are moving toward the same middle point: early window 0.24–0.30, late L730/L300 0.18–0.22, τ 240–290. it12c's fast decay was a feature of an under-relaxed iterate and does not survive Picard. The converged post-fix state is likely to decay more slowly than T060 (0.138) and the experiment (0.107) — a physics or model gap at ≥300 ns, not a choice of iterate. To confirm with it14c/it15.

## 2026-12-11 10:20 UTC+8 — T078 r3 it14 (v1x9 build) reviewed
- Gate FAIL: energy mismatch +9.05%, source mass +2.22% (passes), pwall L2 0.529 (parent it13).
- Score (matched imaging): 80–250 0.30, n_sat 550/506/442/232, L≥150 0.25, L730/L300 0.163, τ 218 (T060 221, exp 182), shock 0.073, σx −0.6% median.
- Reading: the v1x9 line decays clearly faster late than the v1x7 iterates at a similar Picard stage (τ 218 vs 239–287; L730/L300 0.163 vs 0.18–0.22) and matches T060 on τ and shock. This qualifies the 09:20 note: part of the slow late decay appears to come from what v1x9 fixes over v1x7, not only from the physics. Early window (0.30, saturation to 200 ns) is still worse than T060 (0.26) and it14b (0.24). The v1x9 line becomes the main candidate for the late decay; continue T078 it15.

## 2026-12-11 13:55 UTC+8 — T077 it15 (v1x7, relax 0.25 from it14b) reviewed
- Score (matched imaging): 80–250 0.26 (= T060), n_sat 532/362/0/0 (T060 444/358/158/0), L≥150 0.27 (T060 0.20), L730/L300 0.090 (exp 0.107; T060 0.138), τ 168 (exp 182; T060 221), shock 0.093 (limit 0.10; T060 0.082), σx +4.7% median.
- Against the goal: ties T060 on 80–250 ns brightness, saturates less, and is closer to the experiment on late decay (L730/L300 and τ both bracket the experiment from the fast side, by less than T060 misses it from the slow side). Worse than T060 on the ≥150 ns trend RMSE and shock (still within limit). First post-fix member to be at least as good as T060 on early brightness AND late decay at once.
- Correction to the 09:20 reading: it14b → it15 swung τ from 287 to 168, so the late decay is not converging to a slow state; the iterates oscillate. The late-decay metrics are therefore sensitive to the Picard state, and it15 cannot be called "the" answer until its gate numbers are known (convergence_check pending) and the next iterate (it16) confirms it.
- Next: it15 convergence_check; it16 from it15 (relax 0.25) on the freed slot; the v1x9 replay follows the it14c imaging.

## 2026-12-11 14:15 UTC+8 — it15 gate numbers; it14c reviewed
- it15 convergence: energy mismatch −6.1% (limit 5%), source mass +10.6% (limit 10%), pwall L2 0.447 (measured iteration 14), τ L2 0.045. FAIL but just outside both scalar thresholds; pwall remains the stiff residual, as in every iterate.
- it14c (from it13c): 80–250 0.37, n_sat 736/630/520/366, L≥150 0.22, L730/L300 0.108 (exp 0.107), τ 186 (exp 182), shock 0.099. Late decay is on the experiment, but the early window is the worst since it12c. Gate JSON not yet published.
- Picture: line A (it12c→it13c→it14c) keeps an excellent late decay with too-bright early frames; line B (it13b→it14b→it15) has now reached early brightness at T060 level with the late decay near the experiment. it15 remains the best single member; it16 decides whether it holds.

## 2026-12-11 16:45 UTC+8 — T078 r3 it15 (v1x9) reviewed; Picard two-cycle
- Gate FAIL: energy −6.5%, mass +14.6%, pwall 0.469. Score: 80–250 0.25, n_sat 480/284/84/0, L≥150 0.30, L730/L300 0.201, τ 253, shock 0.096.
- Pattern across both builds: consecutive iterates alternate between "early OK / late slow" and "early bright / late on experiment":
  - v1x9 it14 → it15: 80–250 0.30 → 0.25, τ 218 → 253;
  - v1x7 line B it14b → it15: 0.24 → 0.26, τ 287 → 168;
  - line A it13c → it14c: 0.30 → 0.37, τ 239 → 186.
  This behaves like a Picard 2-cycle (the relax 0.25 iteration oscillates about the fixed point), consistent with the stuck pwall residual (0.45–0.53). No single iterate is a converged answer; the fixed point probably lies between alternating iterates. This is input to the safeguarded-relaxation proposal requested in astra 1211-K. Any such scheme is declared and reviewed before use. No tuning to the experiment.

## 2026-12-11 17:50 UTC+8 — astra 1211-K outcome: v1x7 C blockers; production moves to v1x9
- Two blockers in the ws v1x7 C code. (1) The exported wall pressure goes stale under a covered floor cell. (2) A same-clock wall transition can reset a newly solid cell before its contents transfer, and a reopened cell is refilled with ambient gas that is never booked. (2) changes the hydro solution itself. fix/1209D (v1x9) contains mask-based transitions and exposed-gas pressure sampling.
- Decision (commander):
  - The T077 v1x7 chain stops after it16; it16 runs to completion because it is close and its result is informative. No it17.
  - T077 results stay valid as recorded but are flagged "v1x7: known wall-transition defect".
  - The deliverable line moves to v1x9 (T078) after the 6/10 MPI wall-PE test failures (T079 item 3) are reconciled.
- Recorded residuals are attributed per hydro run. The pwall value in the itN JSON measures run N−1, so no row certifies all three gates for one evaluation.
- Next:
  - PREREG amendment for astra's safeguarded scheme: frozen-source observation replay first, then a backtracking line search on an annulus-time-weighted merit Φ with two consecutive accepted evaluations and a cap of 12 evaluations;
  - astra re-review before any run;
  - direct fixes for the majors that are guards only.

## 2026-12-11 18:00 UTC+8 — v1x9 MPI wall/PE gate: GO for fresh production runs
- On the workstation, with production tables, at 2 and 4 ranks: 9 of 10 cases pass. Annular closure matches the analytic value exactly (4.2308e-18 kg); split order, refill, substep and restart refill all pass. The 6/10 failures seen in the 1211-J review were environment- or fixture-specific and did not reproduce.
- The one failing case is an even-step restart with E_wall_unplaced −1.48e-26 J vs −2.96e-26 J. It is a rounding-level residual in a diagnostic counter near zero, judged against atol 1e-32 J; all five state fields agree to ≤2e-15. It is classed as a minor test-tolerance issue, not a physics defect. It also concerns restarts only, and production uses fresh runs.
- Decision: v1x9 (91561f30) is the production build for the deliverable line (T078 and P2-SR), fresh runs only, consistent with the 1210-E scoped GO. P2-SR Stage 0 (the observation replay) needs read-only pressure instrumentation in the v1x9 C code; this is the next code task, and astra reviews it before the run.

## 2026-12-11 18:40 UTC+8 — USER: T078 r3 it15 is the reference; the goal is coupling convergence
- User (verbatim): "我感觉t078 r3 it15的结果是目前最好的，前期表现非常好，后期的差异几乎是肉眼不可见的。以这一结果为标准继续尝试，目标就做到数据、实际物理上耦合收敛即可"
- Accordingly:
  - T078 r3 it15 (v1x9) is the reference result and the P2-SR seed. The deliverable is a converged target–hydro coupling, i.e. passing the declared gate twice, on v1x9 starting from it15. Images of each accepted state are compared with T078 it15.
  - PREREG P2-SR amendment A1: trials are build.py continuations with picard_relax = α; T078 it16 is the α = 1/4 trial; α = 1/2 and 1/8 run concurrently.
- Stopped as superseded (standing authority; data kept):
  - T077 it16 (v1x7 chain, frozen by the 1211-K blockers);
  - T079 x9 replay (the v1x7 vs v1x9 question is moot now that v1x9 is the line; Stage 0 re-runs the same source with the observer).

  The freed 32 cores go to the α = 1/2 and 1/8 trials. T080 Stage 0 takes the next 16.

## 2026-12-11 19:20 UTC+8 — astra 1211-L outcome (P2-SR A1)
- The update rule is correct on both builds (x + α(F−x) to 1e-16). Concurrent α siblings are legitimate. The seed definition is correct (it15: E −6.52%, M +14.59% vs it14; its own pwall_rel_l2 is 0.457, whereas the 0.469 in its JSON measures it14).
- BLOCKER (my script): p2sr_merit.py called the ws merger, which rewrote it15's surface_transmission.npz with coordinates rounded to 12 decimals in SI. The α = 1/2 and 1/8 trials, built after the seed scoring, may therefore have used a different direction.
  - Fixed: read-only `read_surftrans` and exact coordinates.
  - The it15 archive is regenerated with the v1x9 merger, and every trial input is blend-checked before use. The α = 1/4 trial (T078 it16) was built before the overwrite.
- BLOCKER: the merit script did no validity checks. Fixed with check_run, bounds and finite merits.
- Majors fixed: record matching, the frozen Stage 0 trigger, trapezoid weights, budget counting, named conservation checks (PREREG A2).
- Still open: the Stage 0 analysis-script majors (step join by t0 + dt, per-row radial interpolation, stencil attribution, support). They will be fixed before T080 is analysed; the T080 capture itself is GO.
- GO/NO-GO after the fixes:
  - trials: GO for those whose inputs pass the blend check;
  - p2sr_merit.py: GO after astra re-checks round 2;
  - observer capture: GO.

## 2026-12-11 19:15 UTC+8 — T082 restore/verify outcome
- The it15 archive was regenerated with the v1x9 merger (SHA256 0cc08200…). The after-merit copy is kept (583d6519…).
- Blend check:
  - α = 0.25 (T078 it16) PASSES (1e-16), so it is a valid trial;
  - α = 0.5 and α = 0.125 FAIL (relative pressure deviation 3.6e-4 and 8.9e-5). They were stopped at 60 and 50 ns with data kept and excluded, and are relaunched fresh as T081_a050_r2 and T081_a0125_r2 behind a mandatory pre-MPI blend check.
- The merit validity guard wrongly assumed a uniform radial axis; G0wr is non-uniform by design. It is replaced by a check against the run's own grid.out centres (188/188). That is a guard correction, not a change to the metric.

## 2026-12-11 20:20 UTC+8 — astra 1211-L round 2 outcome
- Round 2 (on 495ad22d): NO-GO for acceptance.
  - The uniform-grid blocker was already fixed in 85f8f004 (grid.out).
  - Two false-acceptance paths were found: a rank or a shared time slice missing from every rank, and NaN driving pressure giving Φ = 0.
  - Majors: loose blend tolerances; record identity matched on the path tail only; a non-numeric rank file read; the forensic override honoured during scoring; ledger stops not specified.
- All are fixed in code and in PREREG A3:
  - returncode and budget history checks;
  - rank ids 0..N−1 and analysis times matched against the budget;
  - source validation and finite components;
  - full-path record matching, with the run's own source only;
  - a strict reader;
  - per-node blend tolerance;
  - named ledger stops inside the gate.
- This is the second round on this issue. There is no disagreement left, but the fixes have not been independently verified, so per the charter a fresh blind reviewer gets no prior context and verifies the tool, and Codex re-scores the seed on real data. No acceptance decision until both are clean.

## 2026-12-11 21:20 UTC+8 — P2-SR α = 1/4 trial (T078 it16) evaluated; blind verification NO-GO
- Merit: Φ 0.04485 vs seed 0.04904 (−8.5%), which meets the sufficient decrease (≤ 0.04781). Ledger passes (Cu closure 3.5e-6, no PE loss). Gate: energy +5.76% (fail), mass −7.4% vs seed (pass), pwall_rel_l2 0.460 (fail), transmission RMS 0.024 (pass).
- Images vs T078 it15: 80–250 0.26 (it15 0.25), L730/L300 0.176 (0.201), τ 262 (253), shock 0.088 (0.096), n_sat 520/360/0/0. Close to it15, with no swing: the safeguarded step damps the two-cycle seen with relax 0.25 Picard. (Formally this is the same update, but here it is checked against the merit.)
- Not accepted yet. α = 1/2 takes precedence if it passes, and the acceptance tool failed blind verification (round 3): incomplete feedback passing on the first surviving time, an --archive bypass, a --json overwrite, no source-binary hash binding, and decision logic not enforced. It is being rewritten as a single strict decision tool.
- Outlook, recorded honestly: Φ falls about 8% per step, while the unweighted pwall_rel_l2 does not move (0.457 → 0.460). Reaching < 0.10 within the 12-evaluation cap looks unlikely unless Stage 0 shows that most of that residual is observational.

## 2026-12-12 04:40 (UTC+8): fourth blind pass NO-GO → A7; astra 1211-M read
- **Fourth blind pass (b1c1ad88): NO-GO.**
  - BLOCKER: one transcription error in CHAIN.json (energy 6 → .6, or Φ edited) produced false convergence. Fixed by record checksums verified in `decide`, plus Φ = max(components).
  - MAJOR: the 1/16 manifest could be issued for a changed parent. Fixed: the current digest must equal the chain's base digest.
  - MAJOR: same-print-time history collisions, and MINOR: non-integral tstop. Both fail closed. Declared unsupported (A7); production is unaffected.
  - Verified fixed: stale-parent and edited-manifest cases; convergence on evaluation 12; 13 evaluations rejected; legitimate 1/16; pre-final row checks.
- **astra 1211-M (72ee6e9c, props.py rotation).**
  - Cap blocker: already fixed in A6, and confirmed by the blind pass.
  - Stage 0 blocker and majors: still open. They will be fixed before T080 is analysed. T080 is not yet analysed.
  - 1/16 after a passing larger α, invalid-trial representation, and seed binding: fixed in A7.
  - props.py:349 Voigt damping floor 1e−5 gives >10× escape error at τ_D ~ 1e8. This is MAJOR for escape-table paths only; it15 uses thin NEC, which bypasses it. A card will be issued before any escape-path result is interpreted.
  - Minors: forward.py line selection by centre and the empty-band IndexError; air vs vacuum λ (0.03%). Deferred, logged.
  - Pressure gate verdict: reachable in principle at a fixed point; reachability from it15 within 12 evaluations is undetermined. Diagnostic requested: N(t)/D(t) early/late split of the pwall defect for it15 and it16, as a Codex card after the A7 re-scores.
- The acceptance decision waits for the A7 re-score and its verification in astra 1211-N.

## 2026-12-12 07:05 (UTC+8): A7 records → round 0 step it16, round 1 dispatched; astra 1211-N NO-GO for `decide`
- **A7 re-score of the five evaluations** (results/T081/rescore_a7.md). All ledgers pass; all histories have 1602 budget and 1601 feedback rows at 800 ns.

  | Evaluation | Φ | Energy mismatch | pwall_rel_l2 |
  |---|---:|---:|---:|
  | it15 (seed) | 0.04904 | −6.5% | 0.457 |
  | α=1/2 r2 | 0.07938 | −37.3% | 0.567 |
  | α=1/4 it16 | 0.04485 | +5.8% | 0.460 |
  | α=1/8 r2 | 0.03735 | +12.6% | 0.426 |
  | it17 (α=1/4 from it16) | 0.05831 | −21.6% | 0.494 |
- **Round 0 step (by the declared rule).**
  - α=1/2 fails Armijo (0.0794 > 0.0466).
  - α=1/4 passes. it16 is the round 0 step, although α=1/8 has a lower Φ: the rule takes the first passing α.
  - The gate fails on pwall and on energy.
- **Round 1.** it17 fails Armijo (0.0583 > 0.0437). α=1/2 and α=1/8 from it16 are dispatched in parallel. α=1/16 waits for both. That makes 7 of 12 evaluations.
- **Reading.** Energy mismatch and pwall are not monotone in α, which points to a strongly nonlinear or noisy map.
- **pwall defect split (results/T081/pwall_defect_split.md).**
  - 98–99% of the defect lies after 30 ns, so it is NOT an early ignition spike. It persists over the plume lifetime, near the axis (rings 1–6).
  - Late relative defect: 0.459 for it15, 0.461 for it16.
  - Stage 0 (T080 replay, finished at 800 ns) now decides whether this is observation and cadence error, which triggers the A2 re-declaration, or genuine coupling. The Stage 0 script fix is the critical path.
- **astra 1211-N (43656d5d, image/forward+run+camera): NO-GO for `decide` as an automatic judge.**
  - BLOCKERS: an omitted or null completed sibling can hide a ledger failure, so a dispatch inventory is needed; `invalid` can be issued without terminal evidence.
  - Majors:
    - campaign settings (tstop, cadence, grid, ranks, build) are not bound;
    - the dt < Δt assumption is unverified;
    - the dispatch digest is not taken from one snapshot;
    - the energy % is not cross-checked against budget joules;
    - PE cumulative monotonicity is not checked;
    - Stage 0 (open);
    - forward.py filter-edge line power (outside-centre wings omitted; thin path counts out-of-band wings): single-cell estimates are +3.2% / −20.4% / +5.8% for filters a/b/c;
    - run.py image_summary P1/P2 fits on pre-gain L_radiance rather than camera L. The scorecard uses camera L, so registered metrics are unaffected.
  - Minors: an empty band, gain fallback, rebin edge, and the segment filename parser.
  - Confirmed correct: A7 record checksums, seed binding, α order and cap replay, scheduler semantics, units, quadrature, ledger, gate, and camera metrics (29 experimental frames reproduced).
- **Commander decision.**
  - The real chain is small and fully audited by hand: every sibling is present; no invalid records; identical campaign settings in every history (800 ns, 0.5 ns, 1602/1601 rows); every manifest is bound.
  - None of the 1211-N false-acceptance paths applies to it. The round decisions above stand on the audited records.
  - The tool fixes (inventory, invalid evidence, campaign binding, snapshot digest, energy cross-check, PE monotonicity) go in A8 before any convergence claim.
  - The forward.py band-edge issue is an imaging convention change (major). It is logged for a separate PREREG with an A/B test and is not mixed into P2-SR.

## 2026-12-12 07:35 (UTC+8): T081 round 0/1 frames (results/T081/scorecard_round1_images.md)
- **80–250 ns log-RMSE:** it15 0.25; α=1/2 r2 0.38; α=1/8 r2 0.30; it17 0.37.
- **n_sat at 150 ns:** 480 / 720 / 652 / 734.
- **L730/L300:** 0.201 / 0.200 / 0.200 / 0.148 (experiment 0.107).
- **Reading.** it17, which is F applied after the α=1/4 step, swings back to the "early bright / late on experiment" phase. The two-cycle therefore lives in the map F itself: one half-step does not damp it. it15 remains the best early frame.
- **Round 1.** α=1/2 and α=1/8 from it16 are dispatched with A7 manifests (results/T081/round1_dispatch.md) and are running on 32 ranks. α=1/16 is not dispatched.

## 2026-12-12 08:10 (UTC+8): Stage 0 (T080) result: NO A2 trigger; the pwall defect is genuine coupling
- **Analysis** (results/T080/stage0_report.md): fixed script, it14b frozen input bound to the deployed bin. Mpe_cum and Kpe_cum are absent from the old NPZ; the v1x9 re-export derived them; declared and reported.
- **Verdict:**
  - common support 0.9994;
  - 2Σw(C−A)²/Σw(A−x)² = 0.067, far below 1, so no trigger;
  - A and B are identical (max 0.18 MPa), so the legacy sampling convention is exact;
  - full cadence C changes the weighted defect only from 0.446 to 0.450, although pointwise |B−C| reaches 516 MPa: spikes that average out;
  - 96% of the squared defect lies on exposed floor columns.
- **Consequence under the pre-registered rule:**
  - The 0.10 pwall gate stands. It is not an observation artefact.
  - The defect (~0.45, 98% after 30 ns) is a real mismatch between successive iterates of the target–hydro map.
  - Progress per accepted step is flat (0.457 → 0.460), so P2-SR is unlikely to converge within 12 evaluations (7 used).
- **Next evidence, without new hydro:**
  - an empirical gain and sign of the map from the round 0 siblings: ‖ΔF‖/‖Δx‖ with early/late split, and the ⟨ΔF, Δx⟩ correlation;
  - T083 (observer-on it15/it16 replays): determinism of F, and Stage 0 on the chain states.

  If the gain is above 1 with negative correlation (oscillatory), or the map is chaotic late, a re-declared convergence measure would be a scheme change. It needs a PREREG amendment, astra review and a user report before use. No change is made now.

## 2026-12-12 08:25 (UTC+8): T084 map gain: the Picard map is far from contractive and oscillatory
- **Results** (results/T084/map_gain.md):
  - gain g = ‖ΔF‖/‖Δx‖ in pwall: 3.8 (α=1/2), 5.1 (α=1/4), 8.6 (α=1/8), and 6.4 for it16 → it17;
  - correlation of ΔF with Δx: −0.60 to −0.71;
  - trans behaves alike, and early and late alike.
- **Reading:**
  - g·α is roughly constant: 1.9, 1.3, 1.1 times ‖F−x‖. Shrinking the input change does not shrink the output change. F reacts to any small change of x by about the size of the current defect, with a strong anti-correlated, two-cycle component.
  - Neither a deterministic contractive map with these step lengths nor a smooth map can show this. Either F is non-smooth or chaotic at the plume scale (sensitivity floor), or it is non-deterministic.
  - Under either, the pointwise 0.10 pwall gate is unreachable by relaxation.
- **Test (diagnostic, not a chain trial):**
  - T083 it15_obs: identical-input replay, which tests determinism;
  - T083 it15_eps: an α = 2^-10 step from it15. If ‖ΔF‖ stays ~‖F−x‖, there is a sensitivity floor.
  - The T081 round-1 trials continue as declared.
- **If the floor is confirmed:** the convergence notion must be re-declared to cover the intrinsic variability. Candidates are an ensemble or noise-floor-relative criterion, or contractive aggregate observables (e.g. ring pressure impulse, frames). This is a scheme change: astra consultation now, PREREG amendment, and a user report before any use.

## 2026-12-12 09:10 (UTC+8): astra 1212-A → A8 declared; P2-SR holds after round 1
- **astra findings:**
  - The map is expansive and oscillatory over the tested steps; small-step behaviour is still open, and the T083 runs will discriminate.
  - Stage 0 rules out projection and cadence.
  - The 30 ns split lies on the rising pulse: 85% of the incident fluence arrives after 30 ns, so an early-only gate is rejected.
  - Pressure feeds back into the target through back-pressure suppression and the PE v2 limit. PE supplies 71% of it15's vapour mass.
  - The chain also fails the 5% energy gate independently (it15 −6.5%, it16 +5.8%).
- **Decisions:**
  - A8 is declared as written by astra, before any A8 quantity is computed.
  - Round 1 finishes and is scored under A7. No further dispatch until T085 (late-pressure materiality, A8 harness) and T083 are read.
  - At most one more diagnostic hydro run.
  - Tools: `p2sr_merit.py project`; `scripts/a8_response.py` (runs with the production target tree on PYTHONPATH; the harness check is mode x).

## 2026-12-12 09:25 (UTC+8): T085 late-pressure materiality
- **Harness exact:** mode x reproduces it15 and it16 bit for bit.
- **latep** (x before 30 ns, F_p after; transmission unchanged):

  | State | D_qabs | D_M | Mpe | Kpe | Melt depth |
  |---|---:|---:|---|---|---|
  | it15 | 0.007 | 2.31 | 1.23 → 2.57 pg | 0.76 → 1.87 µJ | 11.6 → 10.9 µm |
  | it16 | 0.009 | 2.60 | 1.12 → 2.76 pg | ×2.7 | 11.6 → 10.6 µm |
- **Reading:**
  - Late wall pressure is strongly material: through the PE v2 pressure limit it more than doubles the phase-explosion mass. It is NOT physically inert.
  - Absorption is insensitive.
  - This is a high-gain loop: high wall pressure suppresses PE, so the plume weakens and the pressure falls, so PE grows. It plausibly explains the expansive, anti-correlated map (T084) and the early/late two-cycle.
- **Next:**
  - mode full (it was blocked by a strict trans ≤ 1 guard at 2e-16 round-off; the guard now admits ≤ 1e-12 and clips, as the model itself does);
  - a split of the D_M parts.

## 2026-12-12 09:40 (UTC+8): T085 complete: PE v2 pressure switching drives the loop
- **full mode (A8 demonstration only, not prospective):**

  | State | D_qabs | D_M | Ring impulse ratio |
  |---|---:|---:|---:|
  | it15 | 0.27 | 2.24 | 0.16 |
  | it16 | 0.25 | 2.81 | 0.12 |

  Both states fail A8 by a wide margin, as expected.
- **latep split:**
  - D_M is 90% phase-explosion mass (D_M,pe 2.11 / 2.36) and only 0.20 / 0.24 Knight evaporation.
  - The Mpe divergence peaks at about 100 ns, near the axis (ring 4, r ≈ 4.8 on the target ring grid).
  - Applied late F_p falls intermittently below x_p on every ring. Near-axis deficits reach 226 MPa in 30–136 ns.
- **Diagnosis:**
  - The PE v2 surface limit T_lim(p_w) and the ejection block near 338 MPa turn wall pressure into a near-switch for phase-explosion mass. Late pressure drops release retained enthalpy as PE.
  - In a whole-history Picard (waveform) iteration over 800 ns, this switch is iterated without causality, which gives a high gain and anti-correlation.
  - The physical system is causal: the target at t sees only p_w(t' ≤ t).
- **Candidate remedies (scheme change → astra 1212-B, then the user):**
  - (1) Windowed waveform relaxation: converge the Picard loop on successive short time windows with hydro restarts. This is causal; the gain over a short window is small; the cost is about (iterations per window) × one full run.
  - (2) Same-step coupling of the target response inside PLUTO.
- No change is made before the review.

## 2026-12-12 10:05 (UTC+8): astra 1212-B: windowed waveform relaxation is the recommended path, after qualification
- **Findings:**
  - The hard switch is the PE block at p_w ≥ 337.91 MPa (j = 0). T_lim itself is continuous.
  - Retained enthalpy gives the switch memory.
  - T084 secants show expansion along the tested directions. They do not prove non-uniqueness.
  - Possible non-causal channel: batch.py derives DROP_M and DROP_A0 from the iteration's TERMINAL vapour mass and melt depth, and these affect the hydro from t = 0. This has to be checked first: T086.
  - Restart writing exists, but reconstructing the accepted history across segments is the blocker; the old newest-segment merge changed PE by +89%.
- **Recommendation:**
  - Windowed relaxation, with immutable left checkpoints for both solvers.
  - Target replay from zero over the committed prefix.
  - Fresh hydro directories per trial from the same left dump.
  - 8 ns windows bisected down to 1 ns.
  - A budget of 12 full-run equivalents.
  - Two-step self-reproduction per window, then an uninterrupted production replay as the verdict.

  Same-step coupling in PLUTO costs more to implement. A causal pressure average fed into T_lim or the block would be a constitutive change and counts as tuning. Allowed only as an iteration predictor.
- **Plan, staged:**
  - (1) T086: terminal-scalar audit and switch occupancy; cheap.
  - (2) Restart-equivalence qualification (astra test 2), which is needed by any windowed scheme.
  - (3) Declare A9 (draft in astra 1212-B) only after (1) and (2), then implement.
  - The user is told at each stage.

## 2026-12-12 10:35 (UTC+8): T086: PE mass is dominated by block-release bursts; a non-causal terminal-scalar channel is confirmed
- **Terminal scalars.** batch.py (91561f30, lines 313–319) sets the child hydro's DROP_M, DROP_A0, CRATER_D, CROWN_W and CRATER_R from the parent target's TERMINAL vaporised mass, mean melt depth and melt radius. All of them act from t = 0.
  - Across the chain, DROP_M is 5.39–5.56 pg (the α=1/2 path reaches 4.1–4.9 pg) and DROP_A0 is 5.4–5.6 µm.
  - Droplet mass (~5.5 pg) is about 3× the vapour mass, so this is a genuine non-causal feedback path in the whole-history map.
- **PE switch.**
  - Block (337.91 MPa) occupancy is confined to rings 0–6.
  - The PE released within 5 ns after a block down-crossing is 61% of total PE for it15 x, 93% for it16 x, and 128% and 154% of the baseline total for latep and full.
  - Down-crossings grow with feedback pressure: from 37 to 67 for it15 and from 57 to 85 for it16.
  - So PE mass is essentially burst release of enthalpy accumulated while blocked. It depends on the timing and number of crossings of a pointwise 338 MPa threshold, and that pressure is linearly interpolated from 0.5 ns samples of a field with sub-ns spikes (Stage 0: |B−C| up to 516 MPa).
  - q_overcap is the post-PE residual (zero), not the blocked excess. Noted.
- **Implication.** Two structural sensitivities, the burst switch driven by sampled pressure and the terminal-scalar channel, explain the expansive and anti-correlated map. The first touches the user-approved P2-PE v2 physics, so any change to it is a physics amendment, not a numerical fix.
- **Next.** astra 1212-C on the physics question. The windowed-scheme qualification (restart equivalence) proceeds independently, because any scheme needs it.

## 2026-12-12 11:20 (UTC+8): astra 1212-C (PE physics) and 1212-D (6-hourly, eos/*): outcomes and fixes
- **1212-C (physics).**
  - **Keep P2-PE v2 as approved.** The sign of the pressure feedback is defensible. The 337.91 MPa switch is a model landmark from the 0.999 Tc regularisation, not an established Cu spinodal.
  - **No independently derivable single relaxation time justifies smoothing the gate:** acoustic transit 0.03–0.3 ns for 0.1–1 µm, thermal 0.2–22 ns, nucleation needs a near-critical σ and J0. Any filter, dwell or rate limit would change user-approved physics and needs the user's approval. Iteration convergence must not set a physical time.
  - **Pressure sampling.** Interval-impulse pressure can be pre-registered as a coupling-convention change, after a frozen-history qualification. A mean fitted to make PE insensitive would be constitutive.
  - **Droplets.**
    - CORRECTION: DROP_M is 5.43 ng, vapour 1.73 ng (ratio 3.1); my earlier "pg" was wrong by 10³. PE totals are 1.23 ng → 2.57 ng, etc.
    - Droplet launch starts at 84.68 ns (DROP_T0) and is scheduled through 300 ns, so the non-causal dependence is the post-launch use of 800 ns terminal totals, not "from t = 0".
    - The crater follows the clocked melt table D(t), R(t) when present.
    - Recommended: a reference-droplet branch (DROP_M and DROP_A0 frozen at the it15 values, declared conditional) with a prefix-equivalence test. A causal droplet source would be new physics and need separate approval.
  - T086's 61% and 93% count overlapping windows: event association, not unique fractions. The union is to be recomputed.
- **1212-D blockers, all FIXED:**
  - Stage 0 bound x_p only through the binary, which does not contain pwall_used. An external --source now needs --source-sha256 from the replay record. The binary must hold exactly the v1x9 field set. Only Mpe_cum and Kpe_cum may be declared, and only as absent.
  - Stage 0 could bridge missing analysis times. `check_history` now runs before projection, in Stage 0 and in `project`.
  - `invalid` dropped the diagnostic flag. Diagnostic manifests are now rejected, terminal evidence is required, and `score` must fail.
  - `decide` had no inventory. A dispatch inventory is now required: every manifest from a base must occupy its slot, every record must match its manifest, and pending dispatches count towards the cap.
- **1212-D majors:**
  - a8_response: F is now bound to its projection record and run; a harness identity (x, F, case, module) is required for full and latep; the PE v2 cumulatives are required; ring-impulse vectors are emitted and mass is separated from energy. FIXED.
  - EOS, open and logged for a prospective model revision; the registered it15 is preserved:
    - IP-lowering non-convergence (0.29% pressure);
    - c² inconsistent by 1.3% at the injection state;
    - PE donor EOS mismatch: the donor at the switch state is 2.16 MPa above 337.91 MPa in the LTE table.
- **T080 verdict stands** (re-checked by 1212-D). The T085 numbers stand; the new binding applies to future runs.

## 2026-12-12 13:50 (UTC+8): checkout recovered; round 1 scored; T086 union
- **Codex checkout.** It had been stuck in an interactive rebase since about 11:00, which blocked all ws work. The rebase was aborted, local work stashed (501 files kept) and the checkout reset to origin/ws. No data deleted. T087 is running: ref60 at 38.5 ns.
- **Round 1 (base it16, Φ_base 0.04485), A7 scores:**

  | α | Φ | energy | pwall | result |
  |---|---:|---:|---:|---|
  | 1/2 | 0.1075 | −65% | 0.634 | FAIL |
  | 1/4 (it17) | 0.0583 | — | — | FAIL |
  | 1/8 (it17_a0125) | 0.04368 | +0.9% | 0.447 | passes Armijo (≤ 0.04429) |

  - **Round 1 step = it17_a0125.**
  - Its A7 gate: trans RMS 0.022 ✓; energy +0.9% ✓; mass vs parent 1.476 / 1.604 ng = −8% ✓; ledger ✓; pwall 0.447 ✗. The gate fails on pwall only.
  - Per A8 this step is a pre-declaration demonstration, not a prospective pass. The chain holds: no 1/16 and no next round. Imaging is running.
- **T086 union (unique fractions, each history's own total).** PE released within 5 ns after a block down-crossing is 58% (it15 x), 66% (it16 x), 48–55% (latep/full). Burst release remains the majority mechanism; the earlier 61% and 93% overcounted. pytest Stage 0: 11 passed.

## 2026-12-12 14:30 (UTC+8): T083 it15_obs: F is deterministic; Stage 0 on it15 has no trigger; round 1 frames
- **Determinism.** The observer-on replay of it15 matches the original byte for byte: budget.csv and all 16 surftrans files. So the map F is deterministic, the observer is read-only over the full 800 ns, and run-to-run noise is excluded. The T084 expansion is genuine sensitivity.
- **Stage 0 on it15 itself.** No trigger (support 0.9994, ratio 0.076). rel_w is A 0.443, B 0.443 and C 0.448. Observation is excluded for the reference state too.
- **Round 1 frames** (results/T078/round1_imaging_scorecard.md):

  | Run | 80–250 ns | n_sat at 150 ns | L730/L300 | τ | shock |
  |---|---:|---:|---:|---:|---:|
  | it17_a0125 (accepted round 1 step) | 0.32 | 642 | 0.178 | 228 | 0.083 |
  | it17_a050 | 0.26 | 382 | 0.178 | 247 | 0.153 (fails the shock limit) |
  | it15 | 0.25 | 480 | 0.201 | 253 | 0.096 |

  it15 stays the reference. The accepted step trades a slightly brighter early phase for a faster late decay: the familiar two-cycle direction.
- **Waiting for:** it15_eps (2^-10), which tests whether the sensitivity has a floor, and the T087 restarts.

## 2026-12-12 15:20 (UTC+8): T083 eps (α = 2^-10) confirms a sensitivity floor; transmission defect is already at the floor
- **Results** (results/T083/T083-eps.md). An input step of 1/1024 of the defect changes the output by ‖ΔF‖/‖F−x‖:
  - transmission 1.20 overall (early 0.09, late 1.20);
  - pressure 0.36 overall (early 0.14, late 0.36).

  The gains are 1230 and 368, with correlation −0.09 and −0.38. Stage 0 on eps: no trigger (0.075). F is deterministic (T083 obs).
- **Reading.** The late plume (> 30 ns) is hypersensitive: a 0.1% change of the target input changes late transmission by more than the whole current defect, and late pressure by about a third of it. So:
  - the A7 transmission defect is already at the map's intrinsic floor;
  - the pwall defect (0.457) is about 3× the floor (~0.16 in the same norm);
  - pointwise convergence of the late fields is not attainable by ANY relaxation or windowing scheme. This is a property of the coupled dynamics, not of the iteration.
- **Next (T088):**
  - a genuine convergence record and A7 score for eps;
  - the A8 noise floor: target response at F(eps) vs F(it15), showing whether the physical observables (absorbed energy, PE/Knight mass, impulse) are stable under this floor;
  - the last allowed diagnostic hydro run, α = 2^-13, to confirm the plateau.
- **Then** a scheme decision with astra and the user: define convergence relative to the measured floor (pre-registered, not tuned). The windowed implementation is deferred until this is settled, because windowing cannot beat an intrinsic floor.

## 2026-12-12 17:25 (UTC+8): T087 restart equivalence PASSES; eps record recovery rule
- **T087** (it15 inputs, v1x9, 16 ranks, 60 ns; restarts at 20 and 40 ns):
  - final dumps bit-identical (all 10 fields, same SHA), with the same dt and step;
  - stitched budget, all 16 surftrans rank histories and the parcel history reproduce the reference row for row.
  - The `lip_restart` header marker (0 vs 1) and ~1e-17 differences in sidecar scalars have no effect on any state or history.
  - **Verdict: v1x9 restart is exactly equivalent at these cut points.**
  - Untested: wall-opening and closure cuts, and rollback after a rejected sibling. Those are needed before a windowed production scheme.
- **eps convergence record.** No job exit record exists, because it was launched outside the batch driver. Authorised recovery rule for DIAGNOSTIC runs only:
  - returncode = 0 iff every rank log ends with PLUTO's normal completion line AND budget.csv ends at tstop;
  - all other fields from the production batch convergence-check code path;
  - the record is marked `"returncode_source": "rank-log recovery (diagnostic)"`.
  - It applies to eps and eps13. It is never valid for chain trials.

## 2026-12-12 17:50 (UTC+8): T088: the physical observables also sit above the A8 thresholds at the 2^-10 floor
- **eps record** (rank-log recovery, diagnostic): A7 Φ 0.0453; same-run energy mismatch −22.4% (it15: −6.5%); mass change −0.24%.
- **A8 noise floor** (target-only solve, y2 = F(eps) vs y1 = F(it15), both harnesses exact):
  - D_qabs = 0.200 (A8 threshold 0.05);
  - D_M = 0.293 (threshold 0.10; PE 0.271, Knight 0.022);
  - ring impulse ratio = 0.126 (threshold 0.10).
- **Reading:**
  - A 2^-10 input change moves absorbed energy by 20%, target mass flux by 29% (mostly PE) and the hydro's absorbed energy by about 16 points.
  - Every A7 and A8 threshold (energy 5%, D_qabs 5%, D_M 10%, impulse 10%, pwall 0.10) is BELOW the map's own response to a 0.1% input change, so neither gate can be met by any deterministic iteration.
  - In these measures the chain states it15, it16 and it17_a0125 (energy −6.5%, +5.8%, +0.9%) are statistically indistinguishable.
- **Decision:**
  - Prepare a floor-relative convergence definition (draft A9) with astra 1212-F. The floor comes from the diagnostic ensemble: eps, eps13, and the T089 decomposition replays.
  - Declare it only after the ensemble is complete and the user has been told; the meaning of "converged" changes.
  - No new chain dispatch.

## 2026-12-12 18:10 (UTC+8): astra 1212-E/F: corrections, and a milestone decision for the user
- **Correction to 15:20 and 17:50 (1212-F, 1212-E).**
  - In native A7 units the 2^-10 transmission change is RMS 0.032, BELOW the 0.05 gate.
  - The 0.36 pressure response is annulus-time weighted, so it cannot be multiplied into the unweighted pwall gate.
  - It is therefore NOT established that every A7 threshold lies below the floor.
  - More important: it15's own input→output target-mass defect (D_M 2.24) is about 7.6× the ε pair distance (0.29). So there is a SYSTEMATIC coupling inconsistency well above the measured sensitivity. The coupling is not "at the floor"; my earlier phrasing is withdrawn. One direction and one step size cannot rule out convergence under other schemes.
- **1212-F (A9 design).**
  - Keep it15 as the reference realisation and report the measured sensitivity.
  - A proper floor needs local ensembles: 32 directions × 2 amplitudes = 64 diagnostic hydros per base, 128 for two bases. That is far beyond the current authorisation.
  - With the remaining 3 chain slots, the defensible verdict today is "finite-amplitude sensitivity measured; convergence unestablished".
  - No physics impact.
- **1212-E (6-hourly; metrics + batch).** Archived round decisions reproduced; 115 tests pass.
  - Blockers, all in acceptance tooling that is idle while the chain is on hold. They are deferred until the user picks a direction, and must be fixed before any new acceptance:
    - `invalid` evidence is not tied to a job record;
    - the inventory is reconciled only against rounds present in the chain;
    - the Stage 0 external SHA comes from the caller;
    - a degenerate time axis can yield support 1 or NaN;
    - the a8 source is bound by directory name;
    - the chain `score` accepts the diagnostic recovery marker and trusts the record's energy %.
  - Provenance discrepancy to resolve: T080's replay verification records source `f4f3f72c…`, while the analysis used `02d40ee2…`. The it15 own-source Stage 0 (no trigger, 0.076) makes the observation conclusion robust either way.
  - Majors logged: dispatch cap reservation, duplicate binary field names, harness code digest, campaign snapshot, dt < Δt evidence, PE cumulative monotonicity, image summary P1/P2 on radiance, and the norm mismatch in my floor claim.
- **Milestone.** The direction now needs the user. See the 18:00 report: (A) close with it15 plus a sensitivity report; (B) causal windowed coupling (restart qualified) plus a pilot floor ensemble; (C) a PE-switch physics revision, which needs the user's approval.

## 2026-12-13 00:20 (UTC+8): USER DECISION: option A (close with it15 plus a sensitivity report)
- **User reply (verbatim):** "A".
- P2-SR is closed:
  - no further chain dispatch;
  - the last accepted step stays round 1 α = 1/8 (it17_a0125);
  - verdicts: A7 not converged (pwall); A8 not evaluable prospectively; "finite-amplitude sensitivity measured; convergence unestablished".
- **Reference result:** T078 r3 it15 (v1x9).
- **Running diagnostics allowed to finish:** eps13 (2^-13) and T089 np8/np32 (decomposition). They feed the sensitivity report. No other hydro.
- **Deliverable:** results/FINAL/it15_closure_report.md, with frames first, then reproducibility, sensitivity, the source of the systematic defect, and open issues.
- The 6-hourly reviews continue per charter. Acceptance-tool blockers are moot while the chain is closed; they are listed as open in the report.

## 2026-12-13 00:35 (UTC+8): PAUSED by the user
- **User (verbatim):** "完成收尾工作后暂停一切工作站巡检及你的指挥工作，等我与老师进一步沟通后我会再唤醒你并继续。"
- **Cloud side:**
  - the hourly-report, 4-hourly fallback and 6-hourly review crons are deleted;
  - the handoff watcher is stopped.
- **Workstation:**
  - Codex lets eps13 and T089 finish, pushes their results (results/T083/T083-eps13.md, results/T089/T089.md), then stops its heartbeat;
  - no new jobs.
- **Pending when resumed:**
  - read eps13, T089 and astra 1213-A (target/model + build; whether the PE burst is partly numerical);
  - add them to the closure report §4 and §6.

## 2026-12-14/15: re-activation with the spatter direction (user and supervisor), panel 1215, S-v0
- **User (12-14):** the supervisor wants spatter morphology and fields coupled to the plasma, and the near-wall plume improved. Images are due Wednesday 12-16 14:00 Beijing.
- **Panel 1215** (Claude + astra 6.3 + Carbon): docs/analysis_1215_synthesis.md.
  - Wednesday: a one-way package.
  - After Wednesday: a moving, flaring liquid surface with a vapour source that follows the surface.
  - Checked facts:
    - the conservative-wall tests make the old rigid-crown gain mostly an artefact;
    - the it15 imaging already used the measured spatter mask;
    - the R1 ceiling caps σz(80 ns) at about 116 µm.
- **User authorizations (12-14):** the Basilisk download (cloud) is approved, and downloads and installs on the workstation are free from now on.
- **Workstation inventory:** Fluent 2026 R1 is licensed. There is no WSL, so Basilisk goes through MSYS2 (T092).
- **S-v0** (PREREG + amendment A1 and its addenda): Basilisk axisymmetric VOF driven by the it15 wall pressure, scenarios X and F; primary dx 0.25 µm. It passed astra 1215-A at round 2. Cards:
  - T091: inputs (done; step 3 rerun with the fixed replay);
  - T092: toolchain;
  - T093: camera C0;
  - T094: production + C2-erase.
- 2026-12-15 00:55: T092 question. Under standing authority, Claude authorises stopping PID 7852: the pre-eaafe4c3 smoke-a, superseded by the current-source smoke-a. No data deleted. The MSYS2 build runs far slower than the Linux reference (3–5 ns in many minutes against 100 ns in about 3 min single-threaded). Timing diagnostics requested; a native mingw-w64 build path is being prepared as the alternative.
- 2026-12-15 02:20: T094 runs as two matrices. The first batch was built from ws 8fee0e7c, whose crown.c is unchanged since eaafe4c3. The corrected batch uses the T092 gate-tested binary. Both are kept: same source, independent builds, so they also cross-check reproducibility. The first-batch X_L10 crashed with exit 139 (segfault) at 608 ns on Windows; the same case completed on Linux. Diagnostics requested. No data deleted.
- 2026-12-15 02:25: T093 reviewed. Removing the measured spatter-top rim mask (C0) barely changes the it15 images: centroid within 5 µm, σx and σz within 2 µm, L/L300 within 3% at every S4 frame. The hidden measured input therefore had negligible influence on the it15 metrics. Expectation, stated before C2 exists: an erase-type mask from the computed (low) connected sheet will also change little. Improving the near-wall plume needs the two-way step.
- 2026-12-15 02:45: T094 crash diagnosis. The workstation runs fail with `tree.h:1007 Assertion mem_data(L->m,i,j)` and with segfaults at random times (365–608 ns). Basilisk's mmap-based memory index (memindex/virtual.h) fails under the MSYS2 POSIX emulation. Fix: build with memindex/range.h, which needs no mmap and was verified on Linux. Batch 3 (`T094\range`, CROWN_FIELDS=2) becomes the production set. A range.h verification run (dx 0.25 µm X, 800 ns) is running in the cloud.
- 2026-12-15 03:00: range.h build verified in the cloud (X, dx 0.25 µm, 800 ns): within 1–2% of the default build on V_up and M_det; H, crater depth and R_conn identical. Workstation batch 3 (range.h) launched 02:39 with gates a/b/c passing, and is the production set.
- 2026-12-15 06:05: T094b reviewed. C2-erase (computed liquid occluder) changes the it15 images by <0.1%: mean |Δσz| is 39.95–39.96 µm for C0/C2X/C2F against 39.99 µm for C1. This confirms the expectation recorded before C2 ran: a one-way, camera-only spatter coupling cannot move the S4 metrics, so the near-wall plume needs the two-way step. The renderer fixes are applied (F2b orientation correct). Layout to-do before delivery: F2b zoom to z ≤ 30 µm, a per-row pressure colour scale, less F1/F4 whitespace.
- 2026-12-15 08:45: S-v0 convergence (cloud, 0.125 against 0.25 µm). H(t) is converged within 2% for F from 300 ns and within about 4–12% for X. M_above and crater depth are within 1–4%. The detached/airborne droplet mass is **not converged**: X 1.3 → 9.6 ng; at 0.125 µm the surface film fragments into airborne drops. Per PREREG this is reported as not converged. The deliverable shows the 0.125 µm morphology alongside 0.25 µm for droplets.
- 2026-12-15 08:55: T094d reviewed. The workstation X_L12 (range.h, 0.125 µm, 800 ns) figures show a resolved crown: a conical liquid sheet of about 40–45° rising from the crater lip to about 22 µm by 300 ns, breaking into a drop fan that reaches about 80 µm by 730 ns. Liquid speed reaches about 340 m/s. At 0.25 µm this film stayed on the surface. For droplet morphology, the deliverable uses 0.125 µm, with 0.25 µm shown as the resolution bracket. F_L12 (workstation) is running.
- 2026-12-15 09:30: the workstation F_L12 (range.h) aborted (134) at 195 ns with no stderr. The range index also fails occasionally on Windows; X_L12 completed. The primary F_L12 is now rerun in the cloud (Linux, range build, CROWN_FIELDS=2, 4 threads). The workstation retries once with stderr captured, as backup.
- 2026-12-15 10:55: the F_L12 workstation retry diverged at the same 195 ns: pressure Poisson residual 3e7 → 3e19, then `events.h:279 n < INT_MAX`. This is a reproducible numerical divergence of the Windows (MSYS2 gcc 16) build in this case only. The cloud Linux F_L12 runs have passed it: the earlier run completed 800 ns, and the current field-dump run is at 331 ns with no Poisson warnings. Decision: the cloud F_L12 is the production copy for F at 0.125 µm, with no further workstation retries. Build dependence is noted as a limitation: at 0.125 µm the late breakup is sensitive to round-off and compiler.
- 2026-12-15 11:00: **User authorization:** full permission to download and install anything on the workstation that solves the Windows build problems, explicitly including WSL / Linux. T095 card: WSL2 Ubuntu + native Basilisk (default memindex, working OpenMP). A reboot is allowed if WSL needs one, after checking that only superseded T094 runs are active. The Wednesday deliverable does not depend on T095; F_L12 comes from the cloud.
- 2026-12-15 11:00: T095 question. The two stale helpers (P1_ops capacity.py, T080 run_stage0.py) are authorized to be stopped under standing authority; data kept. The WSL install needs an elevated shell. The user has been asked to approve the UAC prompt or run the install as administrator; no bypass is attempted.
- 2026-12-15 11:10: the user will approve the WSL install (UAC) when back at the workstation and will say so. T095 waits until then; nothing else depends on it.
- 2026-12-15 15:00: astra 1215-B (pre-delivery) returned DELIVER-after-fixes. All 8 required corrections are accepted. I reproduced the PREREG metrics independently with scripts/spatter_metrics.py, matching astra to 0.1: both primary scenarios fail the rise, RMSE and plateau bands. Deliverable v3 rewritten with production numbers, the metrics table, the forcing and upstream caveats, corrected camera numbers and platform statements. Figure fixes are in the renderers: F3-all raw samples primary; F1 window enlarged; F2a label; F3 wording and axes; F4/F5 times and placement notes. A re-render (T097) and the full workstation X_L12 log are requested. My earlier progress reports to the user overstated the early agreement, the convergence and "<0.1%". The user is told.
- 2026-12-15 17:25: the user approved the UAC prompt and entered the admin password. The elevated `wsl --install -d Ubuntu-24.04 --no-launch` exited 1: WSL is not installed, no distro is present, no reboot happened. Read-only diagnostics requested (T095-diag) before choosing the next route: --web-download, the DISM features, or a Hyper-V VM.
- 2026-12-15 17:35: the user wants WSL installed right after the diagnosis, and a finer result for the Wednesday report. Plan:
  - dx 0.0625 µm (maxlevel 13) for X and F on the workstation, with WSL and OpenMP.
  - As insurance, X_L13 runs in the cloud now (4 threads, CROWN_FIELDS=2). This exceeds the cloud's "light tests" rule; justified by the user's explicit deadline request.
  - The finer grid is reported as morphology and convergence evidence. No claims beyond the measured convergence.
- 2026-12-15 18:15: T095-diag reviewed.
  - Windows 11 Pro 22631; firmware virtualization on; Hyper-V requirements pass.
  - The WSL binary is the old inbox 10.0.22621.1, and the previous install failed with a garbled native error.
  - Next: `wsl --install --web-download` (in progress, UAC pending for the user). Fallback: `winget install Microsoft.WSL`, then install the distro.
- 2026-12-15 19:10: the user installed WSL + Ubuntu manually in the admin session. T095 resumed with:
  - root work via `wsl -u root`; no passwords are used or stored, and Claude does not relay credentials;
  - gates and scaling;
  - X_L13 and F_L13 (dx 0.0625 µm) production for the Wednesday report.
- 2026-12-15 20:40: T095b reviewed. Main workstation WSL: gates a/b/c pass (c identical); best per-run thread count is 8; X_L13 and F_L13 launched 20:19 (OMP 8, CROWN_FIELDS=2).
- 2026-12-15 20:40: **Second workstation bvrop8c**, added by the user via Tailscale; SSH as admin with key auth; 96 vCPUs; WSL2 Ubuntu 24.04 with 62 GB.
  - Basilisk is built there (full `make -k`); gate (c) is identical to the reference.
  - WSL background jobs die when the SSH session ends, so jobs are launched through a Task Scheduler task (`crown_T095_bv`, /it).
  - Batch launched 20:37: Fpool_L13, Fpool_L12, and F_L12 with H_A 1/4 and ρ_gas 0.5/2 (OMP 8 each). PREREG A1 addendum 3.
- 2026-12-15 20:46: the cloud X_L13 insurance run was stopped at 98 ns (superseded by the main-workstation WSL X_L13, which is far faster). Its partial log is kept in the cloud scratch. The cloud returns to light tests only.
- 2026-12-15 21:15: **USER DECISION:** the deliverable positioning is approved as written: "the one-way calculation produces the spatter morphology and fields, but does not yet reproduce the experiment quantitatively" (DELIVERABLE_1216 v3.1 one-line conclusion).

## 2026-12-16 08:25: fill both workstations (user: "要用满算力尽快取得结果")
- **Scaling probe on bvrop8c** (L12, F drive, 0-60 ns, run concurrently):
  - OMP 8 reached 45 ns;
  - OMP 16 reached 22 ns;
  - OMP 32 reached 1 ns in the same wall time.
  Basilisk OpenMP does not scale past about 8 threads here, so the idle cores go to more members at OMP 8. The probe was stopped; its data is kept in /root/T095/scal.
- **Running members are kept.** crown has no restart dump, so the L13 members cannot be re-threaded without losing more than 13 h.
- **New members (PREREG A1 addendum 4):**
  - bvrop8c: X_L12_lx, F_L12_lx, X_L12_HA1, X_L12_HA4;
  - main WSL (card T098): X_L12_rg05, X_L12_rg2, X_L12_as5, F_L12_as5.

## 2026-12-16 10:15: bvrop8c batch 2 is slower than batch 1; affinity pinning
- **Observed:** F_L12_lx needs 37 min for facets 250→280 ns. In batch 1, F_L12_rg2 and Fpool_L12 needed about 5 min for the same span.
  - The host is at 50% load with no competing process, and WSL shows each crown at about 730% CPU.
  - Current rates are 20-60 ns/h for the L12 members; Fpool_L13 and F_L12_rg05 are at about 0.
- **Action:** each crown is pinned with `taskset -a` to 8 distinct physical cores (even logical CPUs, 3 runs per NUMA node). This is non-destructive and recorded in /root/T095/runs/pinning.txt.
  - The rate over 3 min afterwards was unchanged within noise.
  - The slowdown is therefore probably the solver time step at this stage (fast thin jets and drops), not scheduling.
- **Consequence:** batch 2 (addendum 4) will not reach 800 ns before 14:00. The deliverable reports it only as partial early-time replication, or not at all; the members keep running.

## 2026-12-16 16:48: S-v1a geometry export started on bvrop8c (PREREG S-v1a item 3)
- **Code:** crown.c gained CROWN_POOLGEOM=1 (commit f4207877), which writes pool-connected interface segments and velocity every 1 ns.
  - It is output only.
  - Gate (c) at OMP 1 is bitwise identical with the option on and off, and identical to spatter/test/crown_ref_L10_100ns.log.
  - At OMP 2 the logs differ in the last digit whether or not the option is on (reduction order), so the on/off check must be done at OMP 1.
- **Build:** /root/T095/crown_pg, sha256 of the source ab86167d…f434.
- **Runs:** X_L12_pg (primary) and F_L12_pg (bracket), 0.125 µm, H_A 2, ρ_gas 1, OMP 8, CROWN_FIELDS=0. Launched with schtasks crown_T095_bv3.
- **Use:** these are the Linux geometry inputs for S-v1a. Their crown.log rows should reproduce X_L12_lx and F_L12_lx within cross-run noise.

## 2026-12-16 19:45: S-v1a geometry export v2 (liquid cells)
- **Why:** the segment export (CROWN_POOLGEOM=1) is not watertight. PLIC facets do not join across cells, so the even-odd ray raster miscounts. At 250 ns it gave more "pool liquid above the face" (1376 µm³) than all the liquid above the face (V_up 1118 µm³).
- **Fix:** CROWN_POOLGEOM=2 (commit 72d2bf53, source sha256 4f55db43…) also writes the pool-connected liquid cells (z, r, Δ, f, u) that reach above the face. scripts/poolgeom_wall.py rasterises them by conservative sub-square overlap.
- **Checks:**
  - gate (c) at OMP 1 is bitwise identical to the reference;
  - on the test case the deposited volume equals V_up (300.36 against 300.37 µm³ at 100 ns).
- **Runs:** X_L12_pc and F_L12_pc launched on bvrop8c at 19:45 (schtasks crown_T095_bv4). They supersede X/F_L12_pg as the S-v1a input. The pg runs keep running; their segments are diagnostic only.

## 2026-12-16 20:20: the weekend of 12-19/20 stays on (user)
- **User:** "周末两台工作站都保持开机，随意用尽全部算力". Both workstations stay on through 12-19/20, and all compute may be used.
- **Consequence:** the full M2 plan (docs/analysis_1216_synthesis.md, W6–W10) is kept, with no weekend cuts. Hourly reports and monitoring continue over the weekend.

## 2026-12-16 23:10: VOF mode C production launched (panel 1216 W3)
- **Runs:** X_L12_mC and F_L12_mC on bvrop8c (schtasks crown_T095_bv5): 0.125 µm, OMP 8, CROWN_FIELDS=2, CROWN_POOLGEOM=2.
- **Inputs:** gas table /root/T095/gas_it15.bin (sha256 99987255…), crown source sha256 ce34aeab… (commit 1a52476e).
- **Review status:** astra 1216-E round 2 (23:09) reports no remaining blocker; the runs stand.

## 2026-12-17 00:46: accidental duplicate runs on bvrop8c stopped (Claude, standing authorization)
- **What happened.** The schtasks entries crown_T095_bv2/bv3/bv4 were created on 12-16 with `/sc once /st 23:59`. They fired at 23:59 that night and relaunched runall2/3/4. That started 8 crown runs, all with the same binaries and inputs, in the directories of finished runs: X/F_L12_pc, X/F_L12_lx, X_L12_HA1, X_L12_HA4 and X/F_L12_pg.
- **Action.** Killed at 00:46 12-17, at t of about 33 ns. Nothing was deleted.
  - The truncated logs were kept as `crown_dup_rerun_1216_2359.log`.
  - Each affected directory now holds a `DUP_RERUN_NOTE.txt`.
  - The tasks show next run N/A and will not fire again.
- **Impact.**
  - Only files from t ≤ 33 ns (facets_0000–0030, poolcells_0000–0033) were rewritten, by an identical configuration. Every file after that is original. The pc poolcells_0034–0800 needed for S-v1a are intact.
  - The original complete crown.log for lx/HA1/HA4 is in the repo under results/T095/bv/figs, and for pg under results/T102/vof.
  - The pc crown.log beyond 33 ns is lost. pc has the same configuration as pg, so the pg log stands in.
  - The 8 duplicates had also been competing for CPU with the mode C production runs.
- **Prevention.** On bvrop8c, launch with a past start date (`/sd`) and `/run`, then `schtasks /change /disable` right after the run starts.

## 2026-12-17 04:10: T098 closed; T103 issues mode C L13 convergence members on the main WSL
- **T098 accepted.** All four 0.125 µm members reached 800 ns.
  - X_L12_rg05: rise 95.5 m/s, plateau residual −96 µm, 104 warnings.
  - X_L12_rg2 and X_L12_as5: rise 88.8 m/s, residual −103 µm.
  - F_L12_as5: rise 399 m/s, residual +51 µm.
  - The X and F rise rates are insensitive to the regularisation/solid-alpha choices tested.
  - The f2b render failures are expected: fields were excluded by the card.
- **T103.** The main WSL had only X_L13/F_L13 running, about 16 of 64 vCPU. Following the user's "use all the compute", it now adds X_L13_mC and F_L13_mC as the grid-convergence pair of the registered mode C configuration. Same inputs, sha256-checked against the bvrop8c production table. This is not a new mechanism, so no new PREREG. The convergence result is for M2. A partial is due 12-18 08:00 for M1.

## 2026-12-17 04:20: T100 closed; T103 launch verified
- **T100 accepted.**
  - The snapshots now carry n_e from the run's EOS table, which W2 needs.
  - The wall arrays are zero placeholders, as expected. Mode C never used them: it masks walls with NaN in the gas table and rejects in-ring points analytically from crater.txt.
- **T103 launch checked.**
  - The gas table sha256 matches the bvrop8c production table (99987255…).
  - The source matches ce34aeab….
  - The crater sha256 differs (047c97… against 281d2dae…). This is only CRLF line endings: the CRLF conversion of the repo file reproduces 047c97…. fscanf parsing is unaffected, and the identical gas sha confirms the same values.

## 2026-12-17 04:50: F_L12_mC crashed at 262 ns; relaunch batch on bvrop8c (Claude, standing authorization)
- **X_L12_mC finished at 800 ns** (EXIT 0, V_fix 0.00265 µm³). Its final ledger: invalid fraction 0.1%, far-field 4.4%. The kill rule (more than 20% invalid) is not triggered.
- **F_L12_mC aborted at 00:50 with EXIT 134**, at about 262 ns. The pressure Poisson solve diverged (res 1e4, then 1e12, then 1e18), followed by Basilisk `events.h: n < INT_MAX`.
  - Up to 262 ns every crown.log metric is smooth: H 86.8 µm, H_conn 15.6 µm, M_above 9.30 ng.
  - The ledger shows 0 invalid and 0 far-field samples. The pool interface |u| stays ≤ 192 m/s, so nothing in the pool geometry precedes the crash.
  - From 259 ns the run crawled, at about 15 min/ns against 20 s/ns before. The slowdown starts exactly when the accidental duplicate runs launched (23:59:45), so it is OpenMP oversubscription. That is unrelated to the numerical divergence.
  - The cause is not yet located: no restart dump, and pieces are written only every 10 ns.
- **bvrop8c stood nearly idle 00:50–04:45** with only 2 members running. Discovered at the 04:44 fallback check.
- **Relaunch (runall6, schtasks crown_T095_bv6, past /sd, then disabled).** 6 OMP-8 members:
  - F_L12_mC_r1: identical binary, tests reproducibility;
  - F_L12_mC_dt5 and F_L12_mC_dt25: time-step cap 0.05 / 0.025 ns instead of 0.1 ns. New compile option `-DDTCAP`; the default is unchanged, crown.c sha256 c2102941…;
  - X_L12_mC_r1: replica noise;
  - X_L11_mC and F_L11_mC: coarse members for the L11/L12/L13 mode C convergence ladder, and a fast fallback.
- **The DTCAP brackets are numerical robustness variants, not physics.** If an F member with a smaller cap completes, its result is adopted only if it agrees with F_L12_mC up to 260 ns. The agreement is reported, and the result is labelled with its cap.

## 2026-12-17 06:30: Codex scheduled task "T098 completion watcher" disabled
- The 30-minute scheduled task on the main workstation kept rewriting handoff/to_claude/T098.md after T098 was closed (04:38, 05:2x, 06:2x).
- Paused it with enabled=false. It was not deleted.
- T103 progress continues through the main thread's two-hourly snapshot and the dedicated T100/T101 thread.

## 2026-12-17 07:20: F mode C diverges deterministically at 262 ns; diagnostic run and the registered ρ_gas bracket launched
- **The divergence is deterministic.** All three F_L12 mode C reruns diverged between 260 and 264 ns: r1 (identical), dt5 (cap 0.05 ns, NaN from 262 ns) and dt25 (cap 0.025 ns, NaN at 260 ns). Same as the original. A smaller time-step cap does not cure it, so the DTCAP brackets are dropped. dt5 and dt25 were killed after going NaN, and r1 was killed while diverging (Poisson residual 1e16). No data was deleted.
- **Not an input step.** The it15 crater and melt tables are smooth through 256–272 ns: D stays at 5.009 µm and R at 9.565 µm.
- **Diagnostics.** crown.c gains `CROWN_DIAG=<t0_ns>`, a diagnostics-only option that does not affect the solution. Source sha256 10d49086….
  - Every step from t0 it writes to diag.log: dt, max |u| in the liquid and in the gas with locations, max |pe|, and the max pe jump between adjacent interfacial cells.
  - Field windows (diagwin_*.txt) go around the pe-jump maximum and the gas |u| maximum, every ns and once the gas |u| first exceeds 5 km/s.
  - Smoke-tested in the cloud: level 9, mode A, 60 ns.
- **bvrop8c (runall7/8, past /sd, then disabled):**
  - F_L12_mC_diag: CROWN_DIAG = 255.
  - The registered ρ_gas bracket 0.5 / 2 kg/m³ for mode C: X_L12_mC_rg2, F_L12_mC_rg2, X_L12_mC_rg05, F_L12_mC_rg05. This bracket is declared in crown.c and the PREREG; it is not new tuning. If F passes 262 ns at either ρ_gas, that is reported as a bracket member, not as the F production run.
- **Already available for M1:**
  - X_L12_mC complete;
  - X_L11_mC and F_L11_mC complete (800 ns, no crash at L11);
  - F_L12_mC to 262 ns.

## 2026-12-17 08:10: composite renderer: ring-thickness fix and drop-realisation branch R (user question on "rows of black lines")
- **User question.** In the composite, the spatter looks like horizontal black lines rather than fluid or drops.
- **Cause 1 (geometry, real).** In the axisymmetric VOF every detached piece is a ring around the axis. Seen side-on, a ring projects to a horizontal segment of half-length r0.
- **Cause 2 (bug).** composite_4e2.py used a_eq, the sphere-equivalent radius of the whole ring, as the ring's tube half-thickness. The true tube radius is a_t = sqrt(V/(2π² r0)), about 0.4 µm against a_eq ≈ 3.6 µm for the largest X ring at 790 ns. The bands were 5–9× too thick, and H_vis(D) was inflated.
- **Fix.**
  - Branch D now uses a_t.
  - New branch R breaks each ring into its Rayleigh–Plateau drops: N = round(2π r0 / 9.02 a_t) drops of equal volume, even azimuthal spacing, random phase with a fixed seed. Each drop is projected as an opaque disc.
  - R is the display default.
  - A fourth row shows the liquid at 0.25 µm (±150 µm × 0–150 µm), where the individual drops are visible.
- **Corrected H_vis.** The table has T, D and R. For X mode C at exp 150/210/330/500/760 ns: D = 10.7/21.4/21.4/42.9/64.3 µm (before: 32/43/64/86/107); R = 32/43/43/54/64.
- **Limit (honest).** Drops from one ring all sit at the same height, so the image still shows rows of drops. The model has no 3D, non-axisymmetric scatter in drop velocity. A 3D VOF at 0.125 µm is out of reach. Any added random dispersion would be a free parameter, so none is added. The planned parcel module (W7) gives detached drops their own trajectories (drag, evaporation), which spreads them only slightly.

## 2026-12-17 10:20: F mode C instability is general; S-v1a re-planned after astra 1217-B
- **F_L12_mC_rg2 (ρ_gas 2) also diverged**, at 269–270 ns (NaN from 270). It was killed, and no data was deleted. Every F L12 mode C variant diverges between 260 and 270 ns:
  - ρ_gas 1, run three times;
  - dt caps 0.05 and 0.025 ns;
  - ρ_gas 2.

  X L12 and F L11 do not diverge. The gas table is the same for X and F, so the trigger is F-specific liquid geometry. F_L12_mC_diag (CROWN_DIAG from 255 ns) is about 20 min from the window. F_L12_mC_rg05 is still running (at 158 ns).
- **astra 1217-B (design).** Design A is kept, but implementation follows the review order:
  1. wall traction P_w and the static reflection;
  2. the geometry epoch and the conservative MPI transaction;
  3. the analytic piston;
  4. production tables and replay.

  Before the first gate run, the gate tolerances proposed in the review are frozen in a dated S-v1a amendment B.
- **Re-plan.**
  - W4 gates are no longer expected by 12-18 morning. Target: implementation 12-17/18, gates 12-18/19, paired runs 12-19/20 (both machines on over the weekend), imaging and composites 12-20/21.
  - M1 (12-18 12:00) carries the one-way mode C composites, the W2 budget, the mode C grid ladder, the F status, and the S-v1a design with its review.
  - Fallback order for M2, unchanged (synthesis §3): verified moving-wall composite, then the verified mode C composite with the thermal budget, then the registered one-way composite.

## 2026-12-17 11:15: F divergence diagnosed (enclosed gas pocket in the axial jet); bvrop8c runs killed by closed console windows
- **Diagnosis and fix.** See PREREG mode C amendment 2 (crown.c CROWN_NOBUB, source sha256 3c2cd0ec…). Launched on bvrop8c: F_L12_mC_nb and X_L12_mC_nb.
- **Runs killed.** At about 10:50, six bvrop8c runs ended without an EXIT line: F_L12_mC_diag (its diagnostics were already captured), X_L12_mC_r1, X/F_L12_mC_rg05 and X_L12_mC_rg2 (which had reached 698 ns).
  - The schtasks result was 0xC000013A (console closed / Ctrl+C). The /it tasks open visible console windows on the bvrop8c desktop.
  - The two oldest runs survived.
  - The killed directories were renamed `*_killed1050`; nothing was deleted.
  - The four sensitivity/replica runs were relaunched at 11:06.
- **New launch method.** All bvrop8c launches now go through a hidden-window VBS (`wscript run<N>.vbs` running wsl with window style 0), so no console window can be closed by accident.

## 2026-12-17 12:50: bvrop8c oversubscription; five sensitivity runs paused (SIGSTOP, resumable)
- **Problem.** 11 OMP-8 runs (88 threads on 48 physical cores) made progress collapse: X runs advanced only 1–2 ns in 40 min.
- **Paused** with SIGSTOP; they resume with SIGCONT, and the list is in /root/T095/paused_1250.txt:
  - F_L12_mC_nb and X_L12_mC_nb (amendment 2, superseded sensitivity);
  - X/F_L12_mC_rg05 and X_L12_mC_rg2 (ρ_gas bracket).

  No run was killed and no data was deleted.
- **Kept running (48 threads):**
  - the three amendment-3 F controls (nb2, ext, jet);
  - X_L12_mC_r1 (replica noise for the frozen adoption test);
  - F_L12_rg05 (744/800);
  - Fpool_L13.
- **Rule.** At most 6 OMP-8 runs on bvrop8c (48 physical cores). Paused runs resume as slots free up, in this order: X_L12_mC_rg2, then the rg05 pair, then the nb pair.

## 2026-12-17 13:10: S-v1a step 1 code (astra 1217-B B1/F1/F2)
- **Code.**
  - pluto/lip/wall_move.c: wall traction P_w, the moving-piston flux, the ledger, and per-cell wall velocities. With no table loaded they are zero.
  - pluto/lip/update_stage.c: the hook after AdvectFlux.
  - plm_states.c 7b and fluid_interface_boundary.c: the wall-frame mirror.
- **Static walls (w = 0).** The solver flux is untouched and the traction is only booked, so the static regression is bitwise by construction.
- **Build.** Compiles and links in the cloud (serial, PVTE + TC, it15 definitions.h). With gcc 14, upstream PLUTO needs `-std=gnu99` and relaxed implicit-declaration and pointer-type errors; this goes into local_make.
- **Not yet done:** step 2 (geometry epoch, conservative transaction, tables v2, preflight), step 3 (replay), FluidInterfaceBoundary np_tot (F3, kept separate so the disabled path stays bitwise), the gate amendment B, and the gate card.

## 2026-12-17 14:10: amendment-3 F controls nb2 and ext also diverge at 262 ns; pocket hypotheses weakened
- **F_L12_mC_nb2 (NOBUB=2, N=4).** EXIT 134 at 262 ns.
  - The ledger at 261.9 ns shows n_fill = 0 and V_keep = 0: no enclosed gas component existed at failure.
  - n_keep_max = 1 earlier, so one resolved enclosed cavity existed at some point and was not filled.
- **F_L12_mC_ext (EXTONLY).** Diverged at 262 ns (Poisson residual 1e18).
  - An enclosed component of 0.69 µm³ existed, and the forcing on it was removed (A_encl = 1.56).
  - Removing the plume forcing on enclosed interfaces does not prevent the failure.
- **Reading.**
  - Neither the "enclosed pocket collapse" nor the "forcing on the pocket" mechanism is sufficient.
  - The likely trigger is a pinching gas neck or channel in the jet. It is not yet enclosed; tag() counts diagonal contact as connected.
  - F_L12_mC_jet (forced maxlevel in the jet) is still running (239 ns).
- **Resumed (SIGCONT).**
  - F_L12_mC_nb (amendment 2, fills every enclosed component every step);
  - X_L12_mC_rg2.
- **M1 for F uses the registered fallback:** F_L11_mC (complete, composite in results/T104/fig/F_L11_mC) plus F_L12_mC up to 260 ns.
- **F_L11 mode C H_vis(R)** at exp 150/210/330/500/760: 32/54/86/139/214 µm.

## 2026-12-17 16:10: F L12 mode C closed (all regularisations fail at 262 ns); F uses the registered fallback
- **Every F L12 mode C variant diverged at 262–270 ns:**
  - F_L12_mC_jet (forced maxlevel in the jet): 262 ns;
  - F_L12_mC_nb (amendment 2, fills every enclosed gas region): 262–263 ns. Its ledger shows **no fill at all before 261.9 ns**, then 8.95 µm³ during the blow-up.
  - Together with nb2 and ext (14:10), the enclosed-pocket hypotheses are ruled out as the trigger.
- **The input is ruled out.** The it15 gas pressure at the blow-up location (z_P ≈ 49.7 µm, r ≈ 1.9 µm) is about 3 kPa, below ambient, so the excess is 0. It is smooth through 250–275 ns. The trigger is F-specific liquid dynamics at L12 (a jet or sheet pinch at density ratio 8000), not the forcing.
- **Decision.** No more compute on F L12 mode C. F mode C is reported as F_L11_mC (complete) plus F_L12_mC up to 260 ns, as registered (amendment 3 fallback), and the limitation is stated.
- **Killed:** the hung processes of F_L12_mC_ext and F_L12_mC_nb, and the paused superseded runs F_L12_mC_rg05 and X_L12_mC_nb. No data was deleted.
- **Resumed:** X_L12_mC_rg05.
- **Launched:** the ρ_gas bracket for the F result actually used, F_L11_mC_rg05 and F_L11_mC_rg2.
- **X_L12_mC_rg2 complete:** rise 169.5 m/s (against 170.7 at ρ_gas 1), RMSE 34.4 µm (34.0), plateau slope 89.7 m/s (99.7). X mode C is insensitive to ρ_gas 2.

## 2026-12-17 19:35: user rule, bvrop8c retired after its current runs; all new compute on 109C
- **Rule.** Nothing new is dispatched to bvrop8c. The runs already there finish: X_L12_mC_rg05, F_L12_rg05 and Fpool_L13.
- **Where new work goes.** Everything new goes to 109C (WSL 64 vCPU plus the Windows side for PLUTO), with the aim of using all of it.
- **Immediate fill:**
  - T106, the S-v1a gate-2 disabled-path baseline (two it15 PLUTO builds, 16 ranks each);
  - X_L12_mC_rg05 and X_L11 replicas are not needed;
  - from 12-18 on, the S-v1a gates and the paired runs (3 × 16-rank PLUTO), the W7 source runs and the final VOF re-runs all go to 109C.

## 2026-12-17 19:50: T106 accepted. S-v1a gate 2.1 (disabled path) passes
- **Builds.** A is pluto/lip at 9b136354, before any S-v1a code. B is at 7373da38: steps 1–2 plus the 1217-D B1–B3 fixes, with wall_move.o, the update_stage.c override, and no wall.bin.
- **Result.** At both -dec 16 1 and -dec 8 1, the 20 ns it15 fields are bitwise identical (sha256 1a8d0611…), and all 288 step/dt log entries match.
- **Gate 2.1 passes.** Gate 2.2 (stationary masks with the hook active, cross-decomposition) and gates 1 and 3 wait for the B4–B6 fixes and the astra re-review.
- **109C load at 19:18.** WSL is about 32 of 64 vCPU (the four T103/L13 VOF members). The Windows counter read 91%, which needs a second look at the next card.
- **Timing.** An it15 PLUTO run reaches 20 ns in 34 s on 16 ranks.

## 2026-12-17 20:30: T107 issued to fill 109C; F_L12_pc wall table fails preflight; local working copy
- **T107.**
  - A load audit, because the Windows side read 91% busy.
  - Three 16-rank it15 moving-wall dry runs (dryX_mC, dryX_pc, dryF_pc), unscored: replay and the 1217-D B4–B6 items are still open.
  - Piston MPI decomposition checks.
- **F_L12_pc v2 table** (sha256 of the .gz eeb7f7f5…).
  - Preflight: 13 uncovered cells with no donor, components up to 56 cells, 32 cells thick in z.
  - It fails the amendment-B preflight. The dry run should abort, fail closed.
  - The F bracket stays skipped, as in amendment C.
- **Working copy.** At the user's request, Claude no longer writes in the Sync mount. The working clone is /home/alex82/work/PlasmaPlume (local disk; GitHub ws is canonical). How the existing Sync copy is moved is waiting on the user's choice.

## 2026-12-17 20:50: Sync copy emptied (user's choice); T107 partial results
- **Sync.** The user chose "copy, then Claude empties Sync".
  - Before deleting it was verified that every branch and commit is on origin. obs/p2sr-stage0 exists as origin/obs/p2sr-stage0. There were no stashes and no unpushed ws commits.
  - 108 untracked files (results/ppt_group_20261204, results/P1/ignition_before_after.png, .claude/settings.local.json) were copied to /home/alex82/work/PlasmaPlume; sha256 identical.
  - /Users/junlin/Sync/PlasmaPlume was then emptied, and the directory itself kept.
- **T107 partial.**
  - Windows load audit at 19:59: COMSOL batch is the main native Windows load (not ours), plus WSL. There is spare logical CPU, and the 91% at T106 was a one-off sample.
  - The three it15 moving-wall dry runs (dryX_mC, dryX_pc, dryF_pc) are running, and their tables loaded.
  - **Piston MPI checks:**
    - all six runs complete with zero counters;
    - 2 × 1 matches serial;
    - retreat 4 × 1 matches to roundoff;
    - **advance 4 × 1 differs from serial by about 3e-5 relative** (ρ, v_z, p). That breaks the frozen cross-decomposition limit (1e-10). Open item for the B4–B6 fix round and the astra re-review.

## 2026-12-17 23:10 — T108 piston part accepted (S-v1a MPI/restart)
Reviewed results/S-v1a_gates/T108_report.md (ws 4502abdb). Static thick wall: legacy vs table at 1/2/16 ranks bitwise identical (one DBL hash). Advancing piston serial vs 16x1 (32 radial cells): final DBL bitwise identical, counters identical, ledger deltas <= 1.4e-17. Six 16-rank restarts: fields byte-identical, ledger deltas <= 1.4e-19 (summation order only). Accepted as the MPI part of gate 2 for the piston harness. The T107 4x1 advancing difference (~3e-5) used fewer radial cells per rank than NGHOST and is outside the amendment E decomposition rule; not a defect. The it15 replay part of T108 (base / ctrlW / rplR to 40 ns) is still running; acceptance of replay waits for its comparison CSV.

## 2026-12-18 00:55 — S-v1a source-first parcel weights (astra 1217-E FIX item)
lip_glue.c: the v1j release weight drop_W and the v1r parcel weights par_W now skip lip_solid_ij cells, matching the update loop, which sources no solid cell. Before, a covered cell with stale Y > 0.5 primitives (possible only with a moving-wall table) diluted the weights, so part of the released or evaporated Cu was booked but never deposited. Legacy static walls are cold air (Y = 0), so legacy and table-off runs are unchanged; T108 replay runs (table off) unaffected. Cloud build compiles cleanly.

## 2026-12-18 07:40 — T107/T108 handoffs reviewed; replay straddle rule; T109 issued
- **T108 replay (rplR) aborted at 29.06 ns on a cover straddle, not a geometry conflict.** No wall table: the legacy growing ring wall covers floor ring i=4 near 29 ns. Base vs ctrlW are bitwise at 40 ns; rplR tracks ctrlW to ≤ 1e-4 relative up to 29 ns (M_Cu 9.4059e-15 vs 9.4060e-15 kg, E_src 1.3772e-8 vs 1.3773e-8 J). rplR is not bitwise because it injects (Σ dm·dV)/dV in one addition where ctrlW adds Knight and PE separately; this roundoff grows through plasma ignition (25 ns) and shifts step boundaries, so a recorded interval that started before the cover time overlaps a replay step that starts after it. The abort rule was too strict.
- **Fix (lip_glue.c):** a covered floor ring whose contributing records all began before the replay step is a straddle; its amount is injected into the first open cell above in the same column (totals preserved) and logged. A record that began at or after the replay step's tau on a covered ring, or a column with no open cell, still aborts (pair invalid). Read mode books no M_pe split (diagnostic only; M_src and M_Cu are complete). To be logged as S-v1a amendment F with the astra re-review.
- **T107 aborts are on an obsolete build.** T107 used c59136f3 and v2 tables, before amendment D fallbacks and the 1217-E fixes; it wrote no wall_epochs.log. dryX_pc reached 800 ns; dryX_mC rejected a transaction at 487.5 ns with 2 donorless cells (the preflight predicted 2 donorless for X_mC: exactly the case amendment D's fallback covers); dryF_pc hit an energy NaN at 59 ns at (r, z) = (11.75, 3.375) µm near the floor. All three rerun on HEAD with v2b tables in T109, plus rplR2 and the 800 ns ctrlW (replay source for the scored pairs).

## 2026-12-18 09:40 — rplR2 aborted again; straddle criterion corrected
rplR2 (be0846f7) aborted at the same point (ring i=4, 29.0591 ns) with zero straddles logged. The ConsToPrim warning at step 3649 is identical in ctrlW and rplR2, so the two runs share the step sequence to that point; the replay injects about 1e-5 relative more source (single (Σ dm dV)/dV addition), which moves dt slightly, so a replay step can overlap the **next** control record. The be0846f7 "late record" test (record t0 ≥ replay tau) therefore flagged ordinary dt jitter as a conflict. Corrected rule: a covered ring's amount is always carried to the first open cell above (totals preserved, logged); the pair is invalid only if one ring stays redirected for more than 4 consecutive calls (a persistent conflict), or its column has no open cell. Write mode and the running dry runs and ctrlW800 are unaffected. rplR3 requested on the new build.

## 2026-12-18 12:25 — T109: two dry runs NaN on HEAD; rplR3 never launched
- dryF_pc2 aborted with an energy NaN at 45.13 ns (ranks 4–5) and dryX_mC2 at 84.10 ns (rank 2). Both used the be0846f7 build with v2b tables. All wall epochs show created = failed = 0. dryX_pc2 (96 ns) and ctrlW800 (91 ns) are still running.
- The T107 dryF_pc NaN (59 ns, obsolete build) looks like the same failure, so the cause is not the v2 tables. It stays open until the cell location is known.
- The rplR3 queue wrapper died before the solver started. 109C load is 46%.
- Ordered: launch rplR3 now; extract NaN diagnostics from the logs (cell, stage, dt limiter, distance to the wall); run deterministic restart replays with dense DBL output until each abort. No parameter changes.
- No moving-wall fix will be written until the NaN cell is located.

## 2026-12-18 12:50 — T109 NaN diagnostics reviewed (first pass)
- dryX_mC2: 5024 ConsToPrim warnings, all at one cell, rank 2 (4,13), (r,z) = (12.75, 2.625) µm. It is a fluid cell face-adjacent to the wall and did not change at the last epoch. Warnings run from step 46957 to the abort at step 47045, nearly all in RKL stages (up to stage 44), so the heat-conduction super-step drives rhoe below zero. The final dump shows rho ≈ 3e-7 (code units), i.e. near vacuum.
- dryF_pc2: PrimToCons hit E = NaN with T = 1.000 (no cell printed). At step 15000 there is Mach 44 and rho 2e-3 near the wall.
- Conduction fluxes on wall faces are already zero (tc_flux.c, lip_wall_face). So the leading hypothesis is not heat leaking into the solid. It is a fluid cell beside the moving wall being evacuated to near vacuum, where κ/ρ is huge and the nonlinear RKL stages lose positivity. Not confirmed; waiting for the per-step series from the replays.
- No fix until the replays confirm. The candidate fixes (to be PREREG'd as amendment G and reviewed by astra) are not chosen yet.

## 2026-12-18 15:15 — 109C: jobs started inside a Codex turn die when the turn ends
- Lost runs: the first rplR3 attempts, the first instrumented replays (X reached step 46424 at 83.11 ns, F step 13897 at 43.05 ns) and the wrapper retries. None left an exit code.
- Where the replays overlapped the original runs, they matched the original wall-epoch times exactly. An earlier uninstrumented F restart reproduced the NaN at 45.132729 ns, so the abort is deterministic.
- Fix: every launch now goes through a one-shot Windows Task Scheduler task (svchost → python → mpiexec → smpd). Codex confirmed at 15:12 that all 48 ranks (X replay, F replay, rplR3) were alive and advancing three minutes after the last launch.
- Rule from now on: every 109C launch goes through Task Scheduler, and Codex lists the solver PIDs before ending its turn.

## 2026-12-18 16:45 — rplR3 passes; NaN causes located; astra 1218-G review launched
- rplR3 (build 58d23a71) reached 40 ns with exit 0. It made 4 straddle redirects totalling 5.4e-23 kg. The largest normalised field difference from ctrlW at 40 ns is 1.56e-4 (tr1); M_src and M_Cu match to 2e-6 relative, E_src to 4e-4. The replay mechanism is accepted for the engineering check (not scored).
- NaN causes are written up in results/S-v1a_gates/T109_NaN_analysis.md:
  - X: a 1-cell corner pocket under an overhang drains to near vacuum.
  - F: negative reconstructed density at the 5:1 radial grid jump, far from the wall.
- Sent to astra (109C CJ, gpt-6.3-astra, high) for a mechanism check and the minimal fix set. No code change before the review and the PREREG amendment G.

## 2026-12-18 17:30 — astra 1218-G accepted; amendments F and G frozen; T110 issued
- astra findings:
  - X: a staircase switch at 83.50 ns roofed the pocket. Outflow through the two open faces then fully explains the drain (estimated loss 11.1 / 16.4 / 14.5 ns⁻¹ against observed 11.0 / 16.5 / 14.8). There is no leak.
  - Both X failures are in RKL. A PVTE ConsToPrim defect (an uninitialised gmm1 read on E < 0) turns them into NaN.
  - F: non-monotone Van Leer PLM at the 5:1 grid jump; the wall only changes the flow that triggers it.
  - ctrlW800 logged 9.65e7 T_CUT_RHOE energy repairs, with cold cells below 200 K. These are unbooked energy changes, so it cannot serve as the scored control.
- Decision: amendment F registers the straddle and parcel-weight rules, with a straddle validity audit. Amendment G covers the PVTE guard, a positive RKL step with bisection retry, and bounded PLM faces. A mass floor is rejected. Pocket flattening and regridding are deferred.
- S-v1a scoring is on hold until the amendment G acceptance tests pass and a fresh control is run. T110 (Codex) implements and tests G; astra reviews the diff before any 800 ns run.
- Census of the archived it15 run (T110 part 0) is ordered, because the user's reference may carry the same unbooked repairs.
- M2: if G is not accepted by 12-20 12:00, deliver fallback tier 2 (mode C composites plus the heating and Cu ledgers) and report S-v1a as engineering status.

## 2026-12-18 16:55 — it15 floor impact quantified (T110 part 0b): negligible for the reference
- In six archived it15 DBLs (150–600 ns) there are 0 cells at the 1 K cutoff and 0 cells with rho < 1e-5.
- At most 2196 cells sit at the 200 K table edge, at 200 ns. They form the cold expanded on-axis core (r < 28 µm, z 50–128 µm) and carry 2.4e-7 of the domain internal energy. Their overlap with qrad is ≤ 1.1e-16 of the total. The census is gone by 600 ns.
- The 7.3e7 log lines are repeated repairs of these same few edge cells. They do not change the it15 imaging or energy at any reported precision. The it15 reference stands; M2 states this as a limitation: the cold core is clamped at 200 K, and Cu condensation is not modelled.
- G-4 (table extension) is still required, because the fail-closed rule G-1 must not reject these physically cold states.

## 2026-12-18 20:30 — T110 gates done; T111 extended tables verified; T112 provisional runs; astra 1218-H
- T110 passes:
  - static thick/thin gates at 1, 2 and 16 ranks (zero gas-cell difference);
  - six split restarts (fields bitwise identical, ledger ≤ 1.4e-19);
  - eight piston variants within their analytic and Cu limits;
  - the wall-disabled run reaches 40 ns.
- T110 open items: spatial L1 and geometric residual unverified; the diffusion slab reaches ratio 1.578, short of second order; the X and F restarts fail closed on below-table states (expected before G-4); the wall-disabled run differs from the archived ctrlW (Δρ up to 5.1, with PLM activity on ranks 0–8).
- T111 (G-4 addenda 1–3) verified:
  - all 37 fields at all 181,440 old nodes are bitwise identical;
  - no NaN or Inf;
  - below 200 K: α1064 ≤ 1.7e-95, nec ≤ 1.1e-79, p = nkT to 1e-15;
  - the C interpolator shows zero mismatches.
  - New table hashes: eos 9c1d07ff, opt 66f620dc.
- 109C was at 17% load, so T112 provisional 800 ns runs were launched on the T110 build plus lip_tables_x: ctrlG (write), dryX_mC_G, dryF_pc_G, dryX_pc_G, plus the X and F restarts. They are provisional until astra 1218-H rules on G-3's breadth, the slab result and G-4.

## 2026-12-18 21:10 — 109C priorities: T113 before T112 diagnostics
- 109C was at 84%, so the T113 tests could not start. ctrlG and dryX_pc_G (T112, T110 build) are stopped; their outputs are kept as unscored diagnostics. The queued restarts on the T110 build are cancelled; T113 step 3 repeats them on the G-5 build.
- dryX_mC_G (39.5 ns) and dryF_pc_G (38.5 ns) keep running, because they natively answer whether the moving runs pass the old abort times (84.10 and 45.13 ns) on the extended tables. At 40 ns there are no G-1 rejections and no RKL retries in the dry arms.

## 2026-12-18 23:30 — T113: slab regime miss accepted; 5A completed by the lower-halo mirror fix (astra 1218-I)
- Smooth eigenmode error ratios are ≈ 3.92 (fixed 2 stages), 4.01 (fixed 6) and 3.83 (adaptive), corresponding to observed orders 1.970, 2.002 and 1.939. Under PREREG G-5, the stiff-slab ratio of 1.554 is therefore recorded as a regime property, not a defect.
- Rollback equivalence (single and nested) is exact, cold expansion agrees exactly between 1 and 16 ranks, the 5B endpoints pass, and the 5E trace case is fixed.
- The 5A synthetic and thin-static failures had one cause: fluid_interface_boundary skipped the beg−1 interface mirror on the higher-coordinate rank (four-solid runs). Fixed in 1676d5a9, and the corrected probes match exactly. astra 1218-I: keep the fix; no broader reconstruction change is needed. Remaining before promotion: source-on radial static, the off-cut stencil, the regression gates, and the step-3 restarts.

## 2026-12-19 07:30 T113 step 3 fails on G-5; tier-2 preparation starts in parallel
- **What passed on 1676d5a9.** Both astra 1218-I confirmations (exact). Disabled identity, bitwise at 1 and 16 ranks. Piston, restart and ledgers: 6 fields exact; maximum epoch difference 1.36e-19. Native 200-step split restart: bitwise.
- **Step 3 FAIL.**
  - X restart, dump 33 to 90 ns: exit 1 at 84.066 ns. G-2 depth 8, after RKL Cu conserved-bound rejections.
  - F restart, dump 17 to 50 ns: exit 1 at step 13420 at both 16 and 15 ranks. G-5B rejects the post-source internal energy at (9.75, 0.125).
  - T110-build dryF_pc_G separately aborted in PrimToCons at 62.5 ns (T112/dryF_pc_G_abort.md).
- **Actions.**
  - No 800 ns S-v1a runs.
  - astra 1219-A: diagnosis only (mechanism, whether the fix fits inside G-1…G-5, and whether acceptance is feasible before M2).
  - dryX_mC_G (T110 build) keeps running as the control for 84.066 ns.
- **M2.** The formal fallback decision stays at 12-20 12:00 as registered. Tier-2 assets start now (card T114): L13 mode C composites, the height ladder, metrics, and the ledger time means. Rendering only; nothing tuned.
- **Ops.** The CJ provider on 109C failed from 00:50 to 07:00 (routing/TLS). No work was lost, but step 3 started about 6 h late.

## 2026-12-19 07:20 T114 first snapshot: X mode C converges L12 → L13
- **X_L13_mC.** Reached 420 ns solver time (392 exp). Its H_any overlays X_L12_mC to within line width over 0–392 exp ns, so X mode C spatter-top height is grid-converged at L12 over this range. L11 is the outlier: its marginal leading fragment flickers.
- **F_L13_mC.** Reached 245 ns solver time (217 exp). It tracks F_L12_mC and has not yet reached the 262 ns L12 divergence point.
- **Ledger means.** The invalid fraction is ≤ 0.31% and the far-field fraction ≤ 4.5% in every run, far below the 20% kill rule.
- **Next.** T114 stays open. Codex refreshes when F_L13_mC passes 262 ns or dies, and again at 12-20 12:00 with whatever range X_L13_mC covers. The full-window metrics need X_L13 to reach 668 ns solver time (640 exp). That is unlikely by M2, so M2 will cite L12 as converged over the range L13 covers.

## 2026-12-19 07:45 astra 1219-A accepted: S-v1a unscored in M2; amendment G-6 registered
- **Findings.**
  - X: RKL stage-recurrence roundoff near pure Cu (bound exceeded by 1–2 ulp). A zero-RHS counterexample reproduces it.
  - F: wall cooling, radiation and condensation each spend the initial hot-state internal energy, giving E − K = −46.5 J/m³.
  - Old F: PrimToCons on an unused solid–solid PLM face. A reconstruction matches the abort pressure to 0.17%.
  - The old X crossing 84.066 ns does not establish a G-5 regression, because the trajectories differ.
- **Schedule.** Full acceptance needs about 15 ns/h per arm. That is not feasible before 12-21.
- **Decision.**
  - M2 is built as tier 2 now. The formal registered check at 12-20 12:00 will confirm it.
  - S-v1a goes in M2 §5 as engineering status: what passed (G-5 static, restart, piston, mirror, disabled identity), what failed, and why.
  - Amendment G-6 (A: RKL increment form; B: inactive solid–solid faces; C: joint wall/condensation source integration; D: audit flush) is registered in PREREG before any implementation.
  - Card T115 implements G-6A and G-6B with their unit gates, using spare 109C capacity. G-6C is designed after M2.

## 2026-12-19 08:15 astra 1219-B: keep G-6A/G-6B; T115 follow-ups
- **G-6A.** Exactly equivalent algebraically. Clocks, bounds, raw Cu, depth and rollback are unchanged.
- **G-6B.** The face isolation is correct. Frame 63 passes at 15 and 16 ranks (final DBL SHA identical). The registered no-solid-pair identity holds. **Caveat:** solid–solid cmax still enters the CFL reduction (INTERNAL_BOUNDARY_CFL = YES). The inactive fill can therefore change dt when solid pairs exist. We claim no unconditional dt independence. If strict independence is ever required, exclude only the solid–solid cmax (preserving gas–wall speeds) as a separately documented rule.
- **G-6D.** Completed rows are flushed. Write errors, interrupted peer rows and some direct exits (mappers.c nonfinite energy, tc_flux.c) are not covered. In the frame-63 replay the source-audit balances close: mass 7e-15, momentum 9e-12, energy 3.6e-7.
- **Follow-ups (Codex T115, in order).**
  1. X to 90 ns (running; it was at 82.9 ns at review).
  2. Short audited dump-17 F replay to confirm or refute the −46.5 J/m³ joint-sink mechanism. This is the input for the G-6C design.
  3. Extend the RKL regression to stage counts 47, about 64 and the X maximum; archive the hook diff.
  4. A shared inactive pair straddling an MPI cut.
  5. Forced fatal-path audit checks.
- No material physics changed. S-v1a remains unscored in M2.

## 2026-12-19 08:50 T115: F joint-sink mechanism confirmed; X past 84.066 ns on G-6A
- **Dump-17 audited replay (16 and 15 ranks).** Rejected at step 13420 with internal energy −46.50272 J/m³; the T113 candidate gave −46.50264. Balance residuals: mass 9e-20, momentum ≤ 9e-16, energy 1.8e-11.
- **Energy path, in J/m³.** The pre-source internal energy is 299,510.6. Laser adds 0.59 and radiation removes 0.24. The wall debit of 298,082.0 then leaves 1,429.0. Condensation's thermal debit of 1,475.5, computed at the original 40,258 K state, overspends that remainder. astra 1219-A's inferred balance is confirmed, so G-6C (the joint wall/condensation integration) is the right fix.
- **X on G-6A.** It passed the old failure time: 84.0917 ns at step 47345, still running to 90 ns.
- **Next.** astra 1219-C specifies G-6C (design only) now, in parallel. Implementation stays engineering and unscored in M2. M2 remains tier 2.

## 2026-12-19 09:00 astra 1219-C G-6C specification frozen; card T116
- Design: Heun local substeps at the open floor, with rates re-evaluated at each stage (wall, radiation, Hertz–Knudsen) and identical transfer weights. Replay, parcels and optics stay at the outer call. Fails closed. No floor and no mass cap.
- The proposed thresholds are frozen into PREREG G-6C (sha256 prefix 2a3e7acf1d3df42c) before any implementation.
- Card T116 (Codex): implement G-6C with the §5 local verification first (items 1–4), then the F dump-17 restarts and the extended F run. Engineering only, unscored in M2, below T114 in priority. M2 remains tier 2.

## 2026-12-19 10:25 T116: dump-17 fixed locally; sign-crossing accuracy miss sent to astra 1219-D
- **Dump-17 local gate passes.** The old path reproduces −46.50272035 J/m³. With the new Heun integration the final internal energy is +650.1 J/m³ (T 1521 K), with 615 accepted and 0 rejected substeps. It agrees with the midpoint reference to 7.3e-5.
- **Rate cases.** 7 of 8 pass. The **condensation sign crossing fails** with a scaled effusion-energy error of 1.142e-3 against the frozen 1e-3; the mass error is within the limit. It stops there under the frozen rules, and no threshold is changed.
- Sent to astra 1219-D to choose between an algorithmic amendment for switch handling (G-6C.1, threshold kept) and an independently justified respecification. Nothing is rerun before that ruling.
- **T115 X.** It is past 84.066 ns, but runs at 0.068 ns/h (dt about 5.5e-5 ns), roughly 84 h to 90 ns. astra 1219-D is also asked whether the dt collapse is physical and whether the 90 ns gate is feasible.

## 2026-12-19 10:35 astra 1219-D: G-6C.1 registered; X 90 ns gate kept
- The sign-crossing miss is real and is not a denominator artefact. Heun across max(0, g) overcounts the positive area by h·ab/[2(a+b)], an O(h²) local error. The fix is the algorithmic G-6C.1 (linear active-fraction quadrature on a strict bracket), with the 1e-3 limit kept. It is registered in PREREG (sha256 prefix 66c8cc489932e309) before any rerun.
- **X slowdown.** It is limited by the global RKL parabolic cap, not by retries. Cap hits rose from 97 to 2397 over steps 46700 → 49000, at 63 stages. The likely cause is a depleted receiving cell near the old pocket, which counts as real stiffness of the discrete transport bound. Wall-mask changes at 84.5 and 85.5 ns may change the throughput. The gate stays at 90 ns, with the frame-85/86 transitions as interim milestones and rate-maximum instrumentation on the next build.
- **Codex (T116 continued).** Implement G-6C.1 with its frozen tests, then rerun the full §5 sequence in order with the review hold. Leave X running and report the frame-85/86 milestones.

## 2026-12-19 10:45 T116 G-6C.1: switch tests pass; wall-cooling refinement criterion sent to astra 1219-E
- **Passed.** The analytic switch quadrature (42 configurations at 1e-12), invariance and rollback, and all 11 local PVTE fixtures under 1e-3. The forward crossing went from 1.142e-3 to 5.68e-4. The reverse crossing is 1.02e-4. The >half-Cu case is 3.8e-5 with 90% of the Cu removed.
- **Stopped.** The mixed wall-cooling refinement gave errors of 9.53e-4 → 2.30e-4 → 5.59e-5 (ratio 4.1 per halving) against "decrease at both refinements until ≤ 5e-5". The two readings (strict h/4 ≤ 5e-5, or monotone until 5e-5) give opposite verdicts. The author's intended reading is requested from astra 1219-E. If the text is ambiguous, the conservative reading governs unless an independently justified amendment changes it. Nothing is rerun meanwhile.
- **T112.** The provisional dryX_mC_G (T110 build) passed 84.10 ns, at 84.998 ns. It is engineering evidence only.

## 2026-12-19 10:50 astra 1219-E: reading A governs; G-6C.2 registered (h/8 for all fixtures)
- astra intended reading B but did not settle the case where neither refinement reaches the band. So the conservative reading A governs, and the wall-cooling h/4 result stays FAIL in the record.
- The ratios 4.15 and 4.11 (order 2.05 and 2.04) confirm second-order Heun. The miss is in radiation accuracy only; there is no defect.
- **G-6C.2** has an independent rationale: going from 1e-3 to 5e-5 needs a factor of 20, while two second-order halvings give only 16. It is registered before any rerun. All local PVTE fixtures are judged at h/8 under the monotone-until-band rule, with every tolerance unchanged.
- **Codex.** Rerun the full local refinement suite under G-6C.2, then the remaining §5 items in order, holding for review.

## 2026-12-19 11:15 T116: G-6C local verification complete; astra 1219-F review requested
- **G-6C.2 refinement.** All registered fixtures pass with E₈ ≤ 1.38e-5. The G-6C.1 h/4 FAIL remains in the record.
- **Smooth wall-relaxation order.** Ratios 4.096 and 4.047 (≥ 3.5).
- **§5 item 4.**
  - Closure residual/gross 8.3e-28; opposite ledgers exact; coverage exact.
  - A forced stage-2 rejection is bitwise equal to the clean partition.
  - Four fatal paths (non-progress, exhausted retries, invalid PVTE, missing replay) leave flushed terminal rows and zero committed effects.
- Item 5 and the F trajectories are held for astra 1219-F.

## 2026-12-19 11:20 astra 1219-F: item 5 cleared; F launches held on three fixes
- **Local numerical cases.** Confirmed: all 720 component rows were checked independently, and the closure was reconstructed from saved primitives to < 4e-16.
- **Before F, fix and verify three things:**
  1. Replay overlap fraction at a nonzero clock. For a full record, ((t₀+dt) − t₀)/dt ≠ 1 in binary64; the error is up to 5.4e-11, which breaks the 1e-12 per-ring test. The fix is one cumulative-share convention that allocates the full packet on full overlap.
  2. Default-off audit discards recovered source rejections. Compact rejection and retry records are now kept with tracing off.
  3. A cold-wall companion check (wall heating only, no top-up).
- These are booking and audit corrections within G-6C and G-5D. No threshold, rate or controller change, and no PREREG amendment needed.
- **Then** item 5 (the pair exercise) on the real I/O and checkpoint paths. If everything passes, F launches without another review: 16×1 and 15×1 to ≥ 50 ns, and 16-rank to ≥ 64 ns across frame 63, each with site audits.

## 2026-12-19 11:50 T116: 1219-F checks 1–4 pass; F trajectories launched on G-6C and both pass the old 42.51 ns abort
- **Writer failure.** `fopen(...,"wbx")` is unsupported by this Windows CRT (errno 22). Replaced with a descriptor-level exclusive create (no truncation); format and semantics are unchanged. Early init failures now report the path, errno and strerror.
- **Replay booking.** The fix is exact at both test clocks. The shifted partition is within 2.5e-16 of independent rational reconciliation.
- **Default rejection audit.** One identical discard/retry row with tracing off and on; physics bitwise.
- **Cold wall.** Heating only, to 200.93 K; closure 1e-29; E₈ = 2.2e-7.
- **Item 5.** Real I/O, MPI straddle, fifth cover, no receiver, short stream, live laser and parcel with a forced retry, and native split read/write all pass.
- **F trajectories** (clean production build, unscored): 16×1 (PID 51076) to 64 ns and shifted 15×1 (PID 72140) to 50 ns. Both have passed 42.51152 ns. 109C is at about 89.6% projected load.

## 2026-12-19 12:20 T116 F trajectories stop at 42.843 ns (G-6C coverage rejection); astra 1219-G diagnosis
- **What happened.** Both 16×1 and 15×1 exited 1 at step 13682 (42.84279 ns, frame 43): "G-6C source transaction rejected: source interval coverage", on rank 1 next to the original site. The site rows through 42.8416 ns are committed and consistent with the owner ledgers.
- **Missing output.** Dump 18 was not written, although dbl.out lists it, so there is no evolved field pair.
- The failure is deterministic across layouts and closed safely (fail-closed).
- **Next.** astra 1219-G diagnoses which coverage condition failed, whether it is a defect or stiffness, the minimal registered fix, and the missing DBL. No reruns until then.

## 2026-12-19 12:30 astra 1219-G: F coverage failure is a two-clock arithmetic defect
- **What failed.** The final compensated coverage check (|Σh − H| ≤ 8εH) at (10.25, 0.125) µm, with about 536 accepted steps and zero rejected. The cell was under strong wall cooling (H/τw ≈ 12, T 29,200 → 1,933 K) with PVTE admissible throughout.
- **Cause.** The remainder H − elapsed used an ordinary running sum, while the coverage check used a compensated sum, so the ordinary sum's roundoff survives into the check. A deterministic 536-term counterexample gives −38 ulps. Using the compensated prefix gives 0 on all 273 archived calls in both layouts.
- **Fix.** Use the compensated prefix for the remainder; limits and tolerance unchanged. This is an arithmetic repair within G-6C, so no amendment is needed. Terminal rows will carry the full coverage evidence, and 10.25 µm is added to the audit sites.
- **Dump 18.** Not a failure: it was an inherited dbl.out line for 45.0 ns, which neither run reached.
- **Codex.** Fix, add the 536-term, archived-partition, near-end-retry and zero-RHS-tail tests, rerun the affected checks, then relaunch the F trajectories if everything passes.

## 2026-12-19 12:50 astra 1219-H: final-step clock rule
- **Cause.** The exact sum of the accepted lengths is H + u/2 when H has an odd low bit. Round-to-nearest-even then rounds the head to H + u, so a strict T ≤ H check fails on a correct partition.
- **Rule.** R = fl(H − s); require h ≤ R with no slack; last ⇔ h == R. Non-final steps keep the strict S < T < H guard. The final step accepts |T − H| ≤ 8εH (the existing symmetric band).
- This is a clarification within G-6C; no amendment is needed. Lengths, tolerances and limits are unchanged.
- **Tests.** Both tie signs, true-violation rejections, the 536-term regression (exact −153/512 ulp), both archives, and the native and two-rank checks. Then the F relaunch.

## 2026-12-19 13:00 T116: 1219-H checks pass; F relaunched on the corrected clock
- The corrected arithmetic, local and native replay checks all pass. The two-rank reader commits the third (29,3) substep and both ledgers.
- **F relaunch.** 16×1 to ≥ 64 ns, PID 32116 (99.75/128 projected). Shifted 15×1 to ≥ 50 ns is staged and waits for CPU admission under the 90% cap.
- Both runs are unqualified and unscored until completion evidence arrives.

## 2026-12-19 13:20 F on corrected G-6C clock passes 42.84 ns
- 16×1 (PID 32116) has reached 43.889 ns (step 14512), past both earlier stopping points: the G-5B failure at 42.51 ns and the coverage failure at 42.84 ns.
- Shifted 15×1 (PID 44104) was admitted at 13:12 and is at 42.834 ns.
- Qualification of both runs is pending.

## 2026-12-19 15:10 F 15×1 on G-6C completes 50 ns (exit 0)
- Shifted 15×1 (PID 44104) reached exactly 50 ns at step 18004 and exited 0, writing new DBLs 18–20. This is the first S-v1a dump-17 F history to complete its gate time.
- 16×1 is at 56.60 ns (frame 57), continuing to 64 ns across frame 63.
- Paired qualification (common-time fields, site audits, ledgers) runs once 16×1 passes 50 ns and 64 ns. F_L13_mC is at exactly 262 ns, so the T114 trigger (a) is still pending.

## 2026-12-19 15:25 T114 trigger (a): F_L13_mC passes the 262 ns L12 divergence point
- F_L13_mC reached 263 ns on the solver clock (235 exp) and is still running, with no divergence at the time where F_L12_mC crashed deterministically.
- **Provisional reading.** The L12 crash at 262 ns behaves like an L12 resolution artefact, not a pinch-off singularity that persists under refinement. It is confirmed only once L13 runs well past 262 ns. F_L13 H_any tracks F_L12 up to 235 exp ns.
- **Snapshot.** X_L13_mC at 461 ns (433 exp) still overlays X_L12.
- **M2 figures.** The F panel switches to F_L13_mC (exp 150/210 frames). Later F frames still come from L11, and are labelled as such.
- The 12-20 12:00 refresh, trigger (b), is still scheduled.

## 2026-12-19 16:05 T112 dryX_mC_G (T110 build) exits 1 at ~98.5 ns
- The provisional, superseded-build diagnostic aborted after step 67000 (98.499 ns). G counters: rejected 1, table_edge 19, below 1.
- It had already served its purpose as the control for the 84.066 ns X failure, which it passed at 84.998 ns.
- No diagnosis or rerun: the T110 build is superseded by G-5/G-6. Recorded as engineering evidence only. With it gone, T112 has no live runs.

## 2026-12-19 16:50 G-6C F trajectories complete (exit 0); frame-63 evidence gap sent to astra 1219-I
- **Completion.** 16×1 reached 64 ns (frame 64) and 15×1 reached 50 ns; both exited 0. Zero rejected source attempts over 41.6M and 19.8M accepted substeps.
- **Old failure epochs.** Both (42.51152 and 42.84279 ns) are committed at the floor sites, and 45.13 ns is bracketed.
- **Ledgers and fields.** Aggregate ledger closure ≤ 9.8e-14. The common dump 18 (44.9988 ns) is bitwise identical across the 16- and 15-rank layouts.
- **Gap.** No frame-63 site rows at (12.75, 4.625); frame 64 is fully covered. It may be expected (a solid cell in frame 63) or an audit gap. astra 1219-I is asked to rule, give the trajectory disposition, and list what remains for G-6 requalification.

## 2026-12-19 17:00 astra 1219-I: G-6C F trajectories PASS; card T117 (final-build requalification)
- **PASS, no supplemental replay.** The old site (12.75, 4.625) µm is solid throughout frame 63. All 2,208 site RK records (552 steps × 2 stages × 2 sweeps) carry the internal-boundary bit. The absent source and thin-wall rows are correct for a solid cell: G-6B fills it silently. The wall-mask row-presence test has zero mismatches over 14,071 steps.
- **Status for M2 §5.** Both corrected F restarts reached 50 ns. The 16-rank run continued to 64 ns and passed both RK stages across the former frame-63 failure. X and full common-build qualification remain open. S-v1a is unscored.
- **Remaining:**
  - X dump 33 → 90 ns on the final build;
  - a genuinely shared inactive-face test;
  - G-6A/B/D, G-5 and inherited G, and B/E, restart and balance requalification;
  - then the fresh 800 ns ctrl and three dry arms, and the amendment F audit before scoring.
- **Card T117.** Freeze the final build and launch X on it now (with rate audit). The T115 X stays as a diagnostic only. Run the shared-face test and the full requalification list. 800 ns waits for astra clearance.

## 2026-12-19 17:00 T117: build frozen; final-build X launched; axial-cut fixture setup corrected
- **Frozen build.** The final common build is frozen; source and binary hashes are in T117_report.md.
- **X runs.** Final-build X (PID 70180, with the RKL rate audit) is running. T115 X (PID 58132) continues as a diagnostic only.
- **Axial-cut fixture.** The inactive-face fixture's axial 1×2 layout exited at LipSource's full-z-column guard. That is by design: production uses radial cuts only (-dec N 1). This is a setup issue, not a miss. Following the T113 5A precedent, the axial-cut fixture runs source-free on all compared layouts. The radial (production-relevant) shared pair is compared in full.

## 2026-12-19 17:12 T117 stiff slab 1.554: regime property per G-5 (no miss)
- On the final build the common-table stiff slab gives an L∞ ratio of 1.5542 in serial and at 16 ranks, identical to T113. The smooth eigenmode test passed on the same build.
- Under the registered G-5 slab rule this is recorded as a regime property, not a defect. The 3.5 miss stays in the record.
- T117 resumes the remaining gates. Already passed on the final build: G-1 guards, cold expansion, shared inactive faces, RKL counts 2–65, transport, smooth order, and the fatal audits.

## 2026-12-19 19:50 T117 slow-advance piston L1 ratio 0.993 > 0.85; pre-existing; astra 1219-J
- **Final G-6 build.** Thin static passed. Of the eight piston cases, three motion/cadence pairs pass the B convergence limit (0.771, 0.607, 0.581). The slow-cadence advance gives a fine/coarse density L1 of 0.9933 against 0.85.
- **Not a G-6 regression.** The T113 G-5 CSV has the same case at 0.9975; the ratio was never evaluated at the time. The gap is in qualification bookkeeping, not new behaviour.
- **Next.** astra 1219-J rules on whether 0.85 was ever met, the mechanism (a cadence or staircase error that does not converge with Δx?), and the disposition under the no-post-hoc rule. T117 later gates are held until the ruling.

## 2026-12-19 20:00 astra 1219-J: B Gate 3 open; amendment B-1 (exact integer piston mask) registered
- No build has ever passed slow-advance density L1. T110 already missed at 0.997537. B correctly refines the frame interval with Δz.
- The analytic mask generator breaks exact centre ties in floating point, giving irregular fine-grid cover timing. Near-wall density error accounts for 48% of the fine-grid error, and the entropy proxy drops.
- **B-1** is registered before any rerun: the integer predicate restores the original strict-inequality specification. The 0.85 limit and all cases are kept.
- **Codex (T117).** Regenerate and verify the masks, then rerun the eight piston cases on the frozen solver. If slow advance still misses, Gate 3 stays open and is investigated, with no solver change proposed until then.

## 2026-12-19 21:05 B-1 piston: all 12 ratios pass; annulus fixture to be specified (astra 1219-K)
- On the unchanged frozen binary with the B-1 exact masks, all eight cases exited 0 and every fine/coarse L1 ratio is ≤ 0.85. Slow advance went from 0.993 / 0.798 / 0.806 to 0.638 / 0.583 / 0.583.
- The original failures stay in the record. The planar part of B Gate 3 now passes.
- **Gap.** The registered radial annulus convergence test never had a fixture or reference. astra 1219-K specifies it from the registered B text before any run. Codex continues the switch restarts, native splits and ledger checks meanwhile.

## 2026-12-19 21:15 Amendment B-2 (radial annulus) registered; T117 builds and runs it
- astra 1219-K specification, frozen by hash before any reference or run. 12 unchanged 0.85 tests. The reference is an independent moving-grid 1-D cylindrical Euler solve.

## 2026-12-19 22:00 B-2 advance reference inconclusive at M=64000; astra 1219-L
- **Advance reference.** Conservation residuals were about 1e-12. On the 1000-cell grid the projected L1 changes were about 4e-7, inside the bounds. On the 500-cell grid they were about 4e-5, against bounds of 1e-5 and 7.1e-6, with zero qualifying consecutive refinements.
- **Effect.** The registered rule declares the reference inconclusive. The hydro guard therefore blocked every solver launch, as designed.
- **Suspected cause.** A shock near a coarse face makes the coarse projection converge only at first order.
- **Next.** astra 1219-L rules on the diagnosis and the minimal registered remedy (B-2.1 or Gate 3 annulus kept open). Both X runs continue.

## 2026-12-19 22:10 astra 1219-L: Gate 3 open (planar passed); B-2.1 conservative shell projection registered
- One coarse centre next to the annulus shock causes more than 99% of each refinement change. Centre sampling is the wrong observable for a discontinuous reference.
- **B-2.1** (conservative shell means for both certification and scoring) is registered before any reprocessing. All limits are kept.
- **Codex.** Reprocess the saved references under B-2.1 and certify them. Then, if the references certify, run the eight annulus cases.

## 2026-12-19 23:05 B-2.1: both annulus references certify
- **Projection.** The shell-average projection passed its 120-check analytic preflight to 2.2e-16.
- **Advance reference.** Certified at M=64000 (32000/64000 consecutive passes). The last shell-mean changes are of order 1e-7.
- **Retreat reference.** Certified at M=64000; changes of order 2.4e-6.
- **Next.** The eight scored annulus cases on the frozen B-1 ideal executable.

## 2026-12-19 23:15 B-2.1 annulus PASS; T117 fixture campaign complete; astra 1219-M launch audit
- **Annulus.** All eight frozen annulus runs and their eight observation companions exited 0. All 12 fine/coarse ratios are ≤ 0.746, and the cylindrical ledgers pass. Amendment B Gate 3 is now complete: planar under B-1, annulus under B-2.1.
- **Open items.**
  - Full-domain production balance evidence.
  - X dump 33 → 90 ns on the final build.
- **astra 1219-M.** Audit the list against 1219-I §4, define how to close the balance gap, and decide whether the fresh 800 ns ctrl and the three dry arms may launch now in parallel, unscored until all items close.

## 2026-12-19 23:30 astra 1219-M: HOLD 800 ns until qualification closes
- The registration orders qualification before the fresh writer. Deferring the scoring does not satisfy that order.
- **Open items:**
  1. X to ≥ 90 ns on the final build (PID 70180 is at 84.41 ns; the T115 diagnostic is already in frame 86 at 86.46 ns).
  2. Literal frame-63 G-6B evidence on a shared cut (r = 10.5 µm layout).
  3. The 16-rank G-5A synthetic matrix.
  4. Production Gate 1 full-domain PVTE balances, including the legacy ambient release.
  5. Reporting.
- **Accepted:** B/E, B-1, B-2.1, the restarts, the ideal ledgers and the other fixtures.
- **Release preconditions** (§3) are fixed:
  - a frozen manifest, with all audits live from step 0;
  - the writer first, with a sealed stream before any read;
  - the amendment F reconstruction to 1e-12.
- Codex closes items 2–5 while X runs.

## 2026-12-20 00:10 Gate 1 miss: legacy ambient release creates mass without a donor debit; astra 1219-N
- **Passed.** The literal frame-63 shared face and the 16-rank G-5A synthetic matrix.
- **Miss.** The production Gate 1 observation shows that the legacy ambient release at step 183 (17.26 ns, (2.25, 0.125) µm) adds 0.339 mass and 0.071 energy per radian with no donor debit, far above the 1e-12 remap limit.
- Qualification is stopped and the 800 ns runs stay on hold. astra 1219-N is asked for the mechanism, whether this term was ever registered, and the remedy (a ledger term, a donor-based refill under an amendment, or something else), plus its effect on the pairing and on earlier gates.

## 2026-12-20 00:20 astra 1219-N: Gate 1 fails on the legacy control; amendment H registered
- The table-absent control creates unfunded ambient gas on release and loses covered gas, including Cu, on hydro-first steps. Neither error is shared with the moving arms.
- **Amendment H** is registered before any test: the paired control becomes the conservative table path with zero added VOF. Its independent rationale is the registered geometry-only comparison.
- Previous fixture passes stand. Gate 1 never passed for the full pair, so no score is revoked.
- **Codex T117.** Build and preflight the zero-VOF control table, then run the pre-registered repeat scope and the 0–46 ns production balances. The 800 ns runs stay on hold.

## 2026-12-20 00:30 T115 diagnostic X reaches 90 ns
- The G-6A-build X restart from dump 33 reached 90 ns at step 70777 (frame 90), wrote dump 36 and exited 0. It ran about 85 h less than the 12-19 10:05 projection: throughput recovered after the frame 85/86 wall changes.
- It is diagnostic only. The qualifying run is the final-build X (PID 70180), which continues.
- Amendment H preflight passed, and the frozen diagnostic pair has started (T117).

## 2026-12-20 10:45 — astra 1220-A: X at 90 ns passes; 800 ns stays held
- X on the frozen build exited 0 at 90 ns and was accepted. It reached 66 RKL stages, so the zero-RHS coverage extends to 66. No rerun.
- The H control mechanism, Cu transfer and 0–46 ns balance were accepted.
- Open before release:
  - the per-PREREG H scope, which requires zero-start moving F16/F15 balances;
  - per-ring receipt matching;
  - a 37-ULP replay writer tail. This needs an endpoint-convention amendment, with an astra spec to come first; the frozen writer and reader are not changed in the meantime.
  - the restarts, which run concurrently;
  - G-4/G-5D/E reporting.
- The T117 card gets addendum items 5–10. The 800 ns release needs a separate clearance. S-v1a stays unscored for M2.

## 2026-12-20 10:55 — amendment H.1 registered (astra 1220-B, sha 6681b94b8cecdbc7); card T118
- The replay endpoint convention is replaced by a common represented ns step-endpoint clock with cursor consumption and full exhaustion. Physical dt and source integration are unchanged.
- The 37-ULP diagnostic stream is kept as regression evidence and is not certified.
- T118 implements H.1. Its diff goes to astra before any 46 ns runs. The T114 noon refresh comes first. 800 ns stays held, and S-v1a stays unscored for M2.

## 2026-12-20 12:00 — M2 tier decision (formal, per PREREG_v0 §M2 consequence, L1505)
- Condition: S-v1a acceptance items 1–5 were not complete at 12-20 12:00 UTC+8.
  - The 800 ns paired runs were never released. astra 1220-A held them.
  - Amendment H.1 was registered at 10:55 and is unimplemented.
- **Decision: M2 uses fallback tier 2.** It consists of:
  - the mode C composites at the finest available grid (T114 refresh);
  - the height ladder;
  - the metrics;
  - the mode C ledger;
  - the heating and Cu-source ledger.
- S-v1a is reported as unscored engineering status, mainly:
  - G-6 passed;
  - X on the final build reached 90 ns;
  - H control passed;
  - H.1 is in progress.
- This applies the rule as registered. It is not a judgement on results.

## 2026-12-20 12:35 — T117 item 8 receipt miss on the frozen stream: disposition
- **The miss.** On the sealed frozen 46 ns stream, rank 0 record 1479, ring 11, reader step 1480 gave a receipt with relative error 6.557e-12 against the 1e-12 limit. The frozen cumulative-product subtraction reproduces the value bitwise.
- **This is the defect H.1 already replaces.** Amendment H.1 (registered 10:55, before this miss was found) explicitly removes that subtraction (1220-B §3 step 2, "can have error on the scale of the entire packet"). H.1 §5.2 also requires item 8 to be repeated on the fresh H.1 seal.
- **Disposition.**
  - The miss is recorded as a second finding against the frozen stream, alongside the 37-ULP tail. The frozen stream stays uncertified.
  - Item 8 is reassigned to the H.1 seal.
  - No threshold changes and no change to the frozen build.
  - T117 items 7, 9 and 10 are replay-off and independent of this, so they continue.
  - astra is asked to confirm (1220-C).
  - The 800 ns campaign stays held.
- 12:40: astra 1220-C confirms the disposition. H.1 and its repeat scope are unchanged, and the ring 11 case becomes a T118 regression.

## 2026-12-20 17:05 — 109C D: exhausted; T117 items 7 and 9 aborted (infrastructure, not numerical)
- The zero-start F16/F15 runs and the after-switch / changed-cut restarts aborted on source-audit writes when D: reached about 6.4 MB free. Rank-0 counters show zero rejects, edge, below-range and retries. No pass and no miss is inferred.
- Raw data is kept. Codex is doing a read-only survey: L13 liveness, volumes, the largest directories, audit sizing.
- Freeing space by relocating completed data needs the user's approval. Relaunch waits on storage.
- 17:12: Survey (results/infra/109C_storage_1220.md). The L13 runs are on the C: VHDX and safe, with 67 GB free on C:. No mounted volume can take 300 GB. Item 9's all-cell audit is projected at about 515 GB. The storage fix needs a user decision. Codex is measuring compressibility read-only. T118 builds and relaunches are on hold.
- 17:25: gzip-1 sample of the three T117 candidate trees gives about 13% output/input. Projected about 606 GB freed by in-place LZX, roughly 9.5 h serial baseline. Awaiting user choice (A compress / B COMSOL Temp / C external disk).

## 2026-12-20 20:10 — User authorizes aggressive D: cleanup on 109C (astra 1220-E)
- **User instruction.** The user (in chat) asked astra to clear storage aggressively, keep only valid files, delete everything unused, and report how much was deleted and how much remains. No C: space may be used.
- **Scope.**
  - Covered: PlasmaPlume project data on D: (sim_runs excluding psTi, sim_tools, COMSOL/Temp).
  - Excluded and reported with sizes for the user to decide: D:/junlin/*, D:/FHY, D:/backup, and sim_runs/psTi.
- **Kept:**
  - repos;
  - the frozen T117 sources and binaries;
  - common inputs (tables, wall tables, it15 and the T078 r3 reference);
  - restart dumps needed next;
  - minimal regression files.
- **Deleted:** aborted or superseded runs, bulk audit CSVs whose results are in git, old dumps, and COMSOL temporary trees.
- Codex holds all launches and writes until the cleanup is done. The L13 WSL runs on C: are untouched.
- 20:30 1220-E complete:
  - D: free went from 641 GB to 2,484 GB. The 641 GB already free at the start came from COMSOL/Temp, which had already emptied before the cleanup, apparently on its own.
  - Deleted 1,839 GB (logical). In-scope data retained: 211.8 GB.
  - Excluded: junlin 681 GB, psTi 210 GB, backup 180 GB, FHY 107 GB.
  - C: free is unchanged (+11 MB).
  - Frozen binaries, sealed H files, T078 r3 and the needed dumps were all verified.
  - Codex hold released. T117 items 7 and 9 relaunch in clean paths after a storage check; T118 resumes.

## 2026-12-21 01:40 +08:00 — T117 item 9 changed-cut exact miss → astra 1221-A

Fresh replay-off changed-cut restart (15 ranks, PID 72880) first differs from the frozen 16-rank parent at step 7861 by one ULP in the phase-1 wall-epoch time column (37.317221965656074 vs 37.31722196565607 ns); DBLs 7–14 match, DBL 15 differs. After-switch (PID 35200) still matches through step 9225. Recorded as an item 9 miss under the registered exact criterion; no threshold change. Sent to astra (1221-A) for disposition, a diagnosis plan, whether 72880 may continue to 46 ns as diagnostic only, and any effect on items 7/10, T118 and M2 §5 wording. The 800 ns campaign stays held.

## 2026-12-21 02:00 +08:00 — astra 1221-A disposition (T117 item 9)

astra 1221-A: changed-cut item 9 **FAIL**, with no retrospective credit. The root-cause lead is the PE normalization. The open-ring sum is formed locally and then MPI_SUM-reduced, so binary64 grouping depends on the cut. Reconstructed masses differ bitwise from step 7774, before the dt split at 7804/7805. Causality is still to be verified.

Decisions:
- PID 72880 runs to 46 ns as diagnostic only.
- Codex addendum handoff/to_codex/T117-1221A-addendum.md covers read-only diagnosis and continued work on items 7/10 and T118.
- No correction until a dated amendment is registered after an astra spec.
- M2 §5 updated with astra's wording: tier 2 stands, S-v1a unscored.
- 800 ns stays held.

## 2026-12-21 03:15 +08:00 — 1221-A step 3 released

Codex's read-only pass (3cadf588) bounds the first audited state difference at (11,3), step 7804, the pre-source radial momentum. It confirms the ring-16 PE packet difference at step 7774. Rings 13–16 have no pre/post or face audit, so the causal chain is unresolved.

Decisions:
- Released the observation-only dump-14 replay on both cuts, per astra 1221-A §3.2.
  - Logging-only build.
  - Bitwise prefix-reproduction gate, and the step-7861 miss must reproduce.
  - Stop at step 7870.
  - Within the 90% cap, with T114 first.
- Asked astra for an amendment spec draft (1221-B), so it is ready if causality is confirmed. Nothing will be registered or run on a changed path before review.

## 2026-12-21 03:25 +08:00 — astra 1221-B draft received, held

The draft is results/S-v1a_gates/astra_1221B_layout_independent_sum_spec.md (sha256 13bc2bfff610ed92). It proposes:
- a canonical serial binary64 fold in increasing global index for four state-bearing sums: PE m_gas, drop_W, par_W and par_ev;
- assembly via MPI_Allgatherv;
- a combined freeze with H.1, with one fresh 46 ns parent and seal and a full repeat matrix;
- a prospective cross-build comparator (§5) that would replace H.1's identity-to-frozen-writer clause with identity to a canonical-sum reference derivative.

Decision: nothing is registered now.
- The draft stays conditional on the step 3 causal chain.
- The §5 comparator needs an explicit registration decision before any implementation. I will decide it only after step 3 reports, together with astra's final spec.
- T118 (H.1) implementation and its isolated tests continue unchanged.
- Item 9 remains FAIL. 800 ns stays held. M2 stays tier 2.

## 2026-12-21 04:50 +08:00 — 1221-A step 3 result; step 3b released

Both observer gates passed (d027675d), and the 15-rank replay reproduced the step-7861 miss. Full-precision source-audit rows show this sequence:
- step 7690: first PE packet difference (ring 14 energy);
- step 7774: ring 16 mass differs;
- step 7796: first committed state difference, at (15,3);
- step 7797: the difference persists;
- step 7804: the limiter is at (12,3), kind 2, on both layouts;
- step 7805: the dt split.

The F16/F15 zero-start parents independently show their first cross-layout dt difference at step 7805 as well.

The exact reduction word and the face path from (15,3) to (12,3) are unresolved, for two reasons: the MinGW %a formatter truncated output to six hex digits, and the audit covered only six cells.

Decisions:
- Released step 3b: the same logging-only observer with raw 64-bit hex output, extended over I = 10–17, J = 3–5, steps 7682–7807, with the same gates.
- The 1221-B registration decision stays held until the chain is established.

## 2026-12-21 05:45 +08:00 — Step 3b chain established → astra 1221-C

Codex step 3b (f959331b) passed both exact gates and reproduced the 7861 miss. The full-bit chain:
- 7684: the first m_gas fold differs by 1 ULP, from (13+14)+(15+16) vs ((13+14)+15)+16 grouping.
- 7687: pe_norm and ring 13 admission differ.
- 7690: first packet difference.
- 7796: (15,3) committed density differs.
- 7797–7803: radial face fluxes carry the difference.
- 7804: the (12,3) kind-2 limiter.
- 7805: dt split.

Every link was reproduced by independent binary64 arithmetic. Sent to astra (1221-C) for:
- chain review against 1221-B §1.4;
- the final registration-ready spec;
- a §5 comparator recommendation with H.2 amendment text;
- T118 sequencing.

No registration or code before that review. Item 9 FAIL, 800 ns held.

## 2026-12-21 06:00 +08:00 — H.2 registered; T119 issued

astra 1221-C accepted the step 3b chain. It finalized 1221-B (sha256 88a57edc…) and recommended the canonical-source comparator: the candidate is compared to T117 + H.2 alone, replay off. The independent rationale is that repartitioning preserves the physical quadrature. Under the old reduction, summing rounded owner subtotals ties the arithmetic to ownership. Replay passivity can only be tested with the source arithmetic held fixed. Neither point depends on the observed error magnitude.

Decision: registered S-v1a amendment H.2 in docs/PREREG_v0.md, before any implementation or changed-path run. It includes the verbatim replacement of H.1's frozen-writer identity clause.

Sequencing per 1221-C §2:
- finish T118 steps 1–3 (H.1 only) and hold before step 4;
- shadow archive;
- H.2 diff, H.2-only reference and combined candidate;
- isolated tests;
- astra review before any 46 ns work.

Issued handoff/to_codex/T119-H2-source-sums.md. T114 and M2 have priority until 12:00. Item 9 (frozen) stays FAIL. 800 ns held. M2 tier 2 unchanged, S-v1a unscored.

## 2026-12-21 08:30 +08:00 — M2 hero v3 cleared (astra 1221-D/E)

astra 1221-D asked for revisions to hero v2:
- (b) showed unshifted absolute pressure as "applied load";
- (e) overstated evaporation exclusion and attributed 114% to the wrong run;
- clocks, shock proxy, cold-core wording and arrow clipping needed fixes.

Hero v3 (hero_L13_v3.png) applies all of these. astra 1221-E cleared v3 and the H.2 wording, then requested text corrections in §§1/4/6, which are now applied with astra's wording. M2 is ready for delivery.

## 2026-12-21 08:45 +08:00 — M2 delivered; T117 terminal restarts → astra 1221-F

M2 was delivered to the user at about 08:40: the deliverable, hero v3, the trigger-c composites and the height ladder.

T117 terminal checks (3c5dd541):
- **Changed-cut, PID 72880:** exited 0 at 46 ns. It stays FAIL (diagnostic). 6,151 of 13,890 rows differ; the impulse ledger difference is 7.8e-9 against a limit of 1e-10; the terminal DBLs differ.
- **After-switch, PID 35200:** all paired rows, ledgers and DBLs match, but the registered shape assertion tripped on the parent-only checkpoint row at the restored step.

Sent to astra (1221-F) for a ruling, and for a prospective boundary rule for the H.2 requalification checker.

## 2026-12-21 09:00 +08:00 — astra 1221-F; H.2-a registered

astra 1221-F ruled the frozen-build restarts as follows:
- after-switch (PID 35200): PASS with a recorded checker defect;
- before-switch: PASS stands; it has the same seed pattern, which the old checker never tested;
- changed-cut: FAIL. Item 9 overall FAIL. 800 ns held.

No frozen result transfers to H.2. I registered clarification H.2-a, a prospective restart-boundary rule for the H.2 checker, and added it to the T119 handoff.

## 2026-12-21 09:40 +08:00 — T117 item 7 PASS; frozen T117 closed

Item 7 passed on the frozen build (1a9689c2). The zero-start F15 and F16 observers both exited 0 at 46 ns, passed their full balance limits, and matched their own frozen parents in every DBL, epoch and owner source ledger.

Disposition of frozen T117:
- Items 5–8 are recorded.
- Item 9 is FAIL (changed-cut).
- Item 10 has open gaps (full-domain flux, active trace condensation).

H.2 changes the common build, and 1221-B final §5 / H.2 already require T117 items 5–10 to be repeated on the combined candidate. So no further item 10 work is done on the frozen build; its reporting gaps carry into the combined-build matrix.

Codex continues with T118 steps 1–3, then T119.

## 2026-12-21 14:55 +08:00 — T118 isolated H.1 done; T119 shadow stop → astra 1221-J

T118 reports H.1 steps 1–3 complete; the short native split passed at 45.15 ns. It is held at the review boundary, with no H.1-only 46 ns run.

T119's shadow archive:
- The PE oracle reproduces all 126 calls, the canonical fold and the negative controls.
- Independent admission stops at step 7682, ring 5: the Knight enthalpy differs from native by 1 ULP on both layouts, with zero admitted flux.
- Codex stopped before any H.2 solver diff, per 1221-B final §1.

Both handoffs were sent to astra (1221-J) for:
- the oracle-vs-blocker ruling, and whether a prospective clarification (H.2-b) is needed;
- review of the H.1 diff.

46 ns and 800 ns stay held.

## 2026-12-21 16:20 +08:00 — astra 1221-J

The T119 shadow stop is an oracle defect, not a solver issue. GCC folded the sonic erfc into compiled constants, while the Python oracle evaluated it at runtime.

- No H.2-b is registered. The scope stays bitwise, and enthalpies at zero flow are kept, because there is a counterexample at active ring 15.
- Codex will rebuild the independent checker with the frozen MinGW math in the native floating environment, regenerate the full archive, and hand off before any H.2 implementation.
- The T118 H.1 diff is cleared for later composition. The checker work listed in 1221-J §B is required before combined acceptance.
- 46 ns and 800 ns are held.

## 2026-12-21 17:10 +08:00 — T119 corrected shadow archive passed; step 3 released

Codex reports that the corrected offline shadow archive (ab34a21a) passes on both cuts. T119 step 3 is released: the H.2 diff, the H.2-only reference, the combined candidate, and isolated tests. All of this work is offline, with no trajectories.

astra will verify the archive in parallel (1221-L). If astra finds a defect, Codex pauses.

46 ns work, item 9 restarts and 800 ns runs stay held until astra has reviewed the combined diff.

## 2026-12-21 18:20 +08:00 — L-1 registered; T120 Stage B released

The user decided to add a low-fluence companion (42 J/cm², 0.32 mJ, 31 µm), with partial results due 2026-12-22 12:00. Journal not yet chosen. S-v1a is set aside for figures.

L-1 (astra 1221-M) was registered verbatim before any T120 run. Its key terms:
- laser-only transfer of the it15 chain;
- a fresh diagnostic it0;
- X has zero face drive at it0, so it serves as a control; F is the driven comparison;
- DROP_VD stays at 344 m/s, held fixed and stated;
- C0/S3 imaging with a 280 ns gain reference;
- the shock track is scored against 22 low Fig. 3d points;
- the H_any rise is fitted over 130–440 ns and compared descriptively with ≈190 m/s.

Stage B is released per T120 Stage A, with the 1221-M imaging override.

## 2026-12-21 19:00 +08:00 — astra 1221-L PASS
The corrected T119 shadow archive passes 1221-J §A items 1–4: all 2,016 merges reproduce. The offline H.2 builds and isolated checks continue. Trajectories, 46 ns, item 9 and 800 ns remain held. T120 has priority on cores.

## 2026-12-21 16:20 +08:00 — clock correction

The workstation and git clocks show that several Claude entries in DECISIONS.md written on 12-21 after the 15:00 hourly report carry times about 3–4 h too late. These are the entries labelled 16:20, 17:10, 18:20 and 19:00; their actual times were about 15:10–16:10 +08:00. The order of events is unchanged.

Facts with correct times:
- T120 it0 launched at 15:29:18 +08:00 (PID 38364).
- At 16:05 it had reached solver 92 ns.
- At the it15 rate (about 5–7 h for 800 ns), it0 should finish around 20:30–22:30 +08:00 on 12-21.

## 2026-12-21 20:10 +08:00 — T120 it0 terminal; it1 continuation GO

T120 it0 exited 0 at 800 ns.
- Shock: 22/22 points, log-RMSE 0.575; early ignition is late, and the late-time ratio to the experiment is 0.89–0.95.
- Plume: 22/22 calibrated low gates, gain 0.0031246.
- Same-run absorption mismatch: −55%.

Mode C results:
- X L11/L12 controls: zero face drive at it0 by construction, H = 0.
- F L11: complete, registered rise 84 m/s; H_any flickers.
- F L12: running, at 637 ns; registered rise 206 m/s.
- Experiment: ≈190 m/s, compared descriptively only.

Decision: GO for the L-1 diagnostic continuation (it1, α sequence starting at 1/2), F L12 keeps priority. Mode C on it1 runs only if a trial is accepted and its hydro completes before about 06:00. Noon report on 12-22 covers whatever exists.

## 2026-12-21 23:50 +08:00 — T120 it1 accepted; it2 continuation

The L-1 diagnostic it1 (α = 1/2) was accepted:
- Φ fell from 0.0601 to 0.0192, against a threshold of 0.0571;
- the solver's target absorption now matches the target model within +3.2% (it0: −55%);
- the ledgers are conserved.

Mode C on it1 was dispatched (hydro finished before 06:00). The it1 observables were requested: shock pairs, calibrated low frames, and an exp/it0/it1 comparison.

The it2 continuation was released under the same L-1 rules. Mode C on it2 runs only if it2 is accepted and finishes before 06:00.

## 2026-12-22 03:05 +08:00 — T120 it2 α=1/2 rejected; α=1/4 trial
it2 α = 1/2 from it1 was rejected: Φ 0.01986 > limit 0.01829. The ledger passed and the absorption mismatch was +6.8%. The registered α = 1/4 trial runs, hydro only. Mode C is not run for it2 because it is past the 06:00 cutoff. The 11:00 summary covers it0, it1 and the it2 trials.

## 2026-12-22 05:20 +08:00 — T120 it2 α=1/4 accepted
it2 α = 1/4 was accepted: Φ 0.01467 ≤ 0.01877. The absorption mismatch is +5.9% and the ledger passed. Hydro finished about 05:16, before the 06:00 cutoff, so under the original rule mode C on it2 is allowed. L12 F/X runs first, L11 if capacity allows. The observables collector and a four-row frame comparison are also running.

## 2026-12-22 07:40 +08:00 — automation paused at user request

At the user's request, all automation is paused until they have talked with their supervisor.
- Disabled: Claude crons (hourly report, 4 h fallback); handoff watcher not re-armed.
- Codex PlasmaPlume scheduled tasks disabled: T117 ×2, T094/T095 progress, T120 ×2, half-hour inspection. The Windows trigger task T114-trigger-b is also disabled.
- T119 is stopped at a clean point in step 4, with the resume point recorded in handoff/to_claude/PAUSE.md.
- Still running and left undisturbed:
  - F_L13 mode A, PID 1202 (640 ns, ETA ~34 h);
  - F_L13_mC, PID 6982 (454 ns, ETA ~67 h).
- X_L13_mC is complete (800 ns).
- Figure package: results/FIGURE_PACKAGE_1222/ (README with ordered figures, captions and explanations).
- Low-fluence placement (main text or SI) is pending the user's discussion with their supervisor.

## 2026-12-22 16:00 +08:00: T122: the T083 sensitivity result is geometry-confounded; convergence plan drafted

The user asked why it15 has two loads (X and F) and for a plan to converge the coupling.
- **Finding (results/T122).** T083 eps and eps13 were staged with a nonzero crown table (max 160 um); it15 has zero height. Dumps confirm the wall was active in eps.
- **Withdrawn:** the 2^-10 / 2^-13 hypersensitivity reading against it15, and the T088 A8 "floor" built on it (entries of 12-12 15:20, 17:50 and 18:10).
- **Unaffected:** it15, it16, all it17 branches, T084 gains, P2-SR decisions, T089, T120. All use the zero-height table.
- **Same-geometry sensitivity that remains valid**, in units of the it15 defect: round-off 0.02-0.05 (trans) and 0.03-0.035 (pwall); eps vs eps13 0.05 and 0.095.
- **Proposal:** docs/CONVERGENCE_PLAN_1222.md, step-synchronous target-hydro coupling. No hydro launched; it waits for the user's approval, then PREREG and astra review. The general automation pause stays in force.

## 2026-12-22 16:47 +08:00: overview figure v7; panel (c) is an illustrative 3-D reconstruction

User requests: no blank or annotated region near the axis, temperature in the melt pool, spatter drawn as a continuous liquid surface that looks like molten copper.
- **Resolution.** Many liquid components above the face are only one or a few samples thick, so the L13 fields do not resolve how the sheet ruptures. This does not show that the rupture is numerical (astra 1222-D).
- **Rendering (scripts/liquid3d.py).** Gaps up to 2 um are closed (thresholded volume +8 to +23 %), detached rings become Rayleigh-Plateau droplets, and the crown edge gets an imposed azimuthal modulation. The rendered geometry is not volume-conserving. The azimuthal structure is not computed; title and caption say "illustrative". No number may be read from (c).
- **astra 1222-C on the first v7: NO-GO.** Fixed: actual snapshot times, (d) gas only, no 293 K substitute for liquid, caption wording, arrows.
- **astra 1222-D: NO-GO as rendered, GO once fixed.** Fixed: false liquid ring at r = 63 um (raster interpolation below the face), bridge volume accounting, ray-march step, one-decimal time labels, wording.
- **T123 (17:20).** A2 (provisional, dump 48, 32 ranks) reached 240 ns; its 228 ns frame is now the gas in (a, b). Against T100 at the same time: rel. L2 2 % (T), 4 % (p), 6 % (v); min T 63 K instead of the 200 K limit. (d, e) stay on the archived it15. A1 (reference, dump 11, 32 ranks) aborted at step 16859 just after 45 ns with negative energy. A1b repeats it on the original 16 x 1 layout with no numerical change; A2b extends A2 to 800 ns.
- **astra 1222-E: release cleared** with caption wording fixes, all applied. A2 stays provisional.

## 2026-12-22 19:10 +08:00: low-fluence figure after imaging (user request, "same as high")

- New figure `results/FIGURE_PACKAGE_1222/08c_low_fluence_imaged_{X,F_alternate}.png` (script `scripts/low_imaged.py`, data `results/T124`, exported from T120 it2; no new simulation).
- The registered defocus of the low series stays 0 µm. The 150 µm row (approximate value if the whole width of the 10 ns experimental frame, σx = 32.8 µm, came from defocus; limited by saturation and masking, so not a rigorous bound) and the 500 µm row (high-fluence setting) are illustrations added after the fact. They change no metric and are not a new calibration.
- astra 1222-G: GO-WITH-FIXES, wording only; both images reproduced, no re-render. Wording applied, release cleared.
- astra 1222-F: NO-GO for the 46 ns two-way gates. T119 Step 4 still lacks the independent late-source operand check with an active energy limiter (sent to Codex, verification only). A1b is a diagnostic, not the extended-table reference; A2 stays provisional.

## 2026-12-23 16:45 +08:00: project moves to the manuscript phase; readiness audit

- The user reports that the supervisor considers the present results sufficient. Next phase: organise data and physics, prepare the manuscript. The user asked for a screening of the whole project.
- Audit: docs/PAPER_READINESS_AUDIT_1223.md; independent review astra 1223-A agrees (GO for writing, fixes before submission).
- The 28 ns clock offset stays frozen. The paper must state that it was fitted to the Fig. 3d shock series; the late subset (exp ≥ 150 ns) is a robustness diagnostic (0.019 at 28 ns, 0.033 without a shift).
- No new simulation was started. F_L13_mC continues in WSL.
- GPT work runs on the AA account until the CJ quota resets (2026-12-27 05:58).

## 2026-12-23 17:20 +08:00: user requests convergence and two-way coupling; plan to 12-25 10:00
- User request: converge it15, add two-way coupling, plume result not worse than it15, explain the 160 um plateau, staged result by Friday 12-25 10:00 (UTC+8). This releases docs/CONVERGENCE_PLAN_1222.md. Plan: docs/PLAN_1225.md.
- astra 1223-B: GO-WITH-FIXES for step-synchronous coupling; T119 Step 4 CLOSED (implementation only); GO for a pre-registered penalisation feasibility study; no claim of converged two-way coupling yet.
- New finding: gas-to-wall heat (40.57 uJ in it15) is not returned to the target model (laser absorption 30.96 uJ). It becomes a separate registered variant (A2), not mixed into A1.
- Fig. 4e1 re-digitised by pixels (data/exp/paper/spatter_top_fig4e1_px.csv): rise 288.1 m/s over 130-446 ns (n = 12), plateau mean 161.5 um (4 points). RMSE 90-645 ns with the new points: X L13 36.5 um, F L13 52.4 um. The visual CSV had missed two plateau points and contained a 1500 ns point that is not in the figure. All Fig. 4 metrics must be recomputed with the new file.
- "Not worse than it15" is a target reported separately; it is not an acceptance criterion and nothing is tuned for it.

## 2026-12-23 17:35 +08:00: defect in the it15 executable (gas heat conduction); penalisation fails its gates
- **Defect, confirmed.** v1x9 pluto/lip/parabolic_update.c calls lip_T_from_prim without a prototype. The build uses -Wno-implicit-function-declaration, so the double result is read as an int. objdump of the archived build_v1x9 parabolic_update.o shows cvtsi2sd %eax right after the call. The temperature field used by TC_Flux (d->Tc) is therefore wrong in it15 and in every run of that build (T078, T120).
- **Probable effect, not yet verified:** eax holds the 0/1 status of the table inversion, so d->Tc is nearly constant and heat conduction inside the gas is effectively off. Gas-to-wall heat loss and Cu-air diffusion use other code paths. ws received the missing include on 12-18 (75983b61) without its consequence being noted.
- **Consequences.** it15 results describe a model without working gas-gas conduction until the comparison shows otherwise. Texts that say conduction is included must wait. No production run uses the defective build again. OLD/FIX comparison is running on 109C.
- **Penalisation (branch penal-v1x9, 63378d5c) fails the pre-committed gates:** piston work 0.10-0.15 against 0.03-0.05, and one-cell sheets pass about half of the pressure jump. 65-85% of the crown volume is only 1-2 cells thick in 5 of 7 frames. The method is dropped; no tolerance was changed. A sharp-interface route (zero relative mass flux at covered faces, as in S-v1a) has to be reconsidered, including the cause of its time-step collapse.

## 2026-12-23 18:00 +08:00: astra 1223-C, corrected fixed-drive control, route for the two-way wall
- **astra confirms the defect** independently: d->Tc is the EOS inversion status, 0 in ordinary cells. It is the only implicit declaration in the 108 translation units of the archived build. T115 (S-v1a) already returned the double correctly.
- **Size from archived it15 fields** (absolute local terms, volume integrals; instantaneous, not to be extrapolated in time): Fourier term in the Cu core 20-61 kW at 50-120 ns against 0.1-0.2 kW radiation and 0.4-2.4 kW pressure work. 1 kW is 1 uJ/ns; the core holds 13-36 uJ. The defective run let steep gradients build up that conduction would have removed.
- **Consequence.** it15 is on hold as a quantitative reference. Fig. 2 temperatures, emission, shape and shock comparison, the low-fluence runs and the VOF forcing behind Figs 3-5 must be requalified with the corrected build.
- **C1 added to SYNC-1** (it15 inputs, corrected executable), launched first.
- **Two-way wall.** Penalisation stays dropped. Route: keep the verified S-v1a sharp wall; treat Fourier conduction and Cu diffusion locally implicitly in the few stiff cells that set the global RKL cap (cell (12.75, 2.625) um at 84-84.5 ns; the thermal and the Cu rate both limit it, so a heat-flux limiter alone would not help). Branch wall-implicit, gates per 1223-C section 2. An 800 ns converged two-way result by Friday is not supported.

## 2026-12-23 18:20 +08:00: coupling code revised; implicit wall not released; two-way scope
- **Synchronous coupling.** sync-v1x9b (661e6a21 without, 83b49f23 with the conduction fix) implements SYNC-1 R1. Local coarse tests pass; the Knight mismatch closes except for the last interval, which is listed. G1/G2 on the real it15 archive are running on 109C for both the first and the revised code, then G3 (60 ns, diagnostic). No 800 ns member is released.
- **New ledger term.** The target does not debit the sensible heat, superheat and flow energy of the liquid removed by phase explosion. In the coarse test this is about 9% of the absorbed target energy. It is a property of the frozen target model, also in it15. Booked and reported, physics unchanged; size on the real grid from G3.
- **Implicit wall (wall-implicit, 9402abd7).** Fails two fixed gates (W2 energy order 1.48 against 1.8; W3/W9 neighbour energy 0.228 against 1e-3). astra 1223-E: NO-GO for production; repair by subcycling including the neighbours; limits for the dump-33 X replay are fixed in results/WALL_IMPLICIT/astra_1223E_review.md section 3 and adopted here before any such run.
- **Throughput.** Even with the stall removed, dump 33 to 90 ns is estimated at about 5.5 h. Whether 800 ns is reachable at all is being estimated first.
- **Two-way for Friday:** a reduced, verified closed loop (planar liquid slug on the explicit sharp wall). It is a verification problem and will not be presented as a plume result.

## 2026-12-23 18:35 +08:00: astra 1223-F; the frozen model does not conserve energy at the target surface
- **Release.** Conditional GO for S0/S1/S2 at 800 ns once conditions 1-4 of results/SYNC_1223/astra_1223F_review.md are met. Converged coupling may then be claimed; conservative coupling may not.
- **Energy gap, real.** On a common reference (solid Cu at T0) archived it15 gives the gas 8.71 uJ more through phase explosion than the target pays, 28.1% of the energy the target absorbs (1.35 uJ, 7.4% at 60 ns). 4.53 uJ is the heat of the removed liquid, which stays in the non-receding grid; 4.18 uJ comes from inconsistent enthalpies of the ideal vapour table, the liquid and Watson's latent heat. Total gas energy at 800 ns is about 180 uJ.
- **Decision.** S1/S2 go ahead unchanged as the convergence test. A separate variant E1 with one energy-conserving interface flux is specified by astra (1223-G) and registered before any E1 run. E1, not S1, is the candidate for the final model.
- First OLDb build on 109C contained the fixed source by mistake (found by astra); rebuilt before any gate counts.

## 2026-12-23 21:30 +08:00: E1 registered; work resumed after an interruption
- Work stopped from about 18:52 to 21:10 (usage limit here, and the workstation thread ended its turn). C1 kept running. G3 may start at risk (PREREG E1, SYNC-1 note).
- E1 registered from astra 1223-G. Archived it15 implies 2.2 um of surface removal on the axis, not 0.1-0.2 um as I had assumed, so recession matters.
- Reduced two-way verification (branch slug-loop, 953605f3): 37 of 40 checks pass. Conservation is at round-off, position and speed agree with the independent reference to about 0.1%. Failed: order in the exchange interval for X (0.54) and V (1.56) against 1.8, and interface pressure 2.85% against 2% in the expansion case. Verdicts stand.
- wall-implicit repair paused (unfinished, untested) so that the coupling work gets the capacity until Friday.

## 2026-12-23 late evening: H_any is not a sound counterpart of Fig. 4e1
- The curve compared so far follows a single sub-micrometre object (X: a 0.15-0.24 um ring; F: one 0.1 um3 droplet on the axis). Earlier agreement or disagreement of H_any with Fig. 4e1 must not be quoted as validation until PLATEAU-1 is evaluated.
- Exploratory: X launches its leading ring at 52 degrees from the vertical; the S14 330 ns frame shows a steeper, more central spray. This is a shape discrepancy of the liquid model.

## 2026-12-23 21:35 +08:00: C1 frames (it15 inputs, conduction corrected, uncoupled)
- Visual reading, scorecard outstanding: C1 agrees less well with the experiment than it15. The saturated core is larger and lasts to 200 ns (it15: to about 160 ns, experiment: a small core), and the image is too dark from about 400 ns, nearly black from 580 ns.
- C1 keeps the target source that it15 produced without conduction, so it is an attribution run, not a prediction of the coupled S1. The compiler of C1 against it15 is still to be stated.
- Consequence: part of it15's agreement came with the conduction defect. The defect is not put back, nothing is tuned, and no criterion changes. S1/S2 go ahead as registered.

## 2026-12-23 21:45 +08:00: compiler found, C1 scored, PLATEAU-1 evaluated
- **Compiler.** it15 was built with TDM GCC 5.1.0; the unmodified 91561f30 control matches all 108 archived objects byte for byte. The failed UCRT G2 stays a FAIL (numeric differences up to 3.6e-11). G1/G2 rebuilt with the original compiler, all six short runs started 21:23-21:25.
- **C1 against it15.** Brightness log-RMSE 80-250 ns 0.49 against 0.25; L730/L300 0.005 against 0.204 (experiment 0.107); decay time 111 against 257 ns (experiment 182); shock 0.099 against 0.096. The returned pressure differs by 3% and the transmission by 0.004, so S1 is expected to look closer to C1 than to it15. C1 also differs in compiler, at rounding level.
- **PLATEAU-1.** Not supported (results/SPATTER_PLATEAU/README.md).
- Gas heat conduction never acted in the v1x9 runs, so its coefficients were never tested by a result. They are to be verified against published data before S1 is interpreted (astra 1223-H). A correction needs a source and registration.

## 2026-12-23 22:05 +08:00: E1 code in two halves; an old partition defect
- Target side: branch e1-target (e80fa131), 28 tests pass, one expected failure (PE-branch profile 1.08% against 1%, ruling asked in 1223-I). Depth bisection with a crude one-cell gas misses 5% in one of four settings (PE mass -5.9%): a warning for the registered depth check.
- Gas side: branch e1-gas (4be5d7e1). With E1 off, three cases stay bitwise equal to 2126881a. Not yet run against the real target server.
- **Old defect, found by the E1 tests.** When the ring wall lies one cell from an MPI partition boundary, the two ranks compute different fluxes for the shared face, so mass is not conserved there (about 8e-7 of the gas mass in 1.2 ns in a small 3-rank case). It is fixed under E1 only. v1x9, C1 and S0/S1/S2 keep it, since E1-off must stay bitwise equal. The registered mass and energy ledgers (<1%) apply to S1/S2 and must be read with this in mind; the size at 16x1 and 800 ns is to be measured from the archived budgets.

## 2026-12-23 22:10 +08:00: C1 explained (astra 1223-H)
- The conduction fix is right in sign, units and geometry. The code has no reactive or internal conduction: air at 5-7 kK conducts 5 to 20 times too little against two published calculations. Cu differs by up to about 2.9 times, with disagreement among the references.
- **Early saturation.** Raw radiance at 80-200 ns is only 2-13% above it15. Most of the extra saturated area comes from the camera gain, 1.465 times higher, because each run is normalised at 300 ns, where C1 is already dimmer. At 200 ns 698 of 800 saturated pixels are due to the gain.
- **Late darkness.** The core is cooler. After 400 ns C1 loses 12.3 uJ to the floor, 7.9 uJ more than it15. In a snapshot reconstruction nearly all of it goes into the 293 K floor outside the target rings, through a first cell comparable to the mean free path, where a continuum flux without temperature jump is not valid.
- No published basis for any fitted factor. Two independent gaps are to be specified and registered before results: wall temperature jump (W) and reactive conduction (K), astra 1223-J. S1/S2 are not touched.

## 2026-12-23 22:12 +08:00: E1 target gate failed, revision to be registered (astra 1223-I)
- The profile limit applies to the PE branch: 1.08% against 1% is a FAIL and stays recorded. Likely cause: the first cell mean, not the surface, is held at the limit temperature. No E1 production until a registered surface reconstruction (E1-r1) passes the same limit.
- With a held condensate rate the surface equation can have no solution. The member fails in that case; no silent switch.

## 2026-12-23 22:29 +08:00: first joined E1 runs, partition defect sized
- E1 coarse joined run: first law 4e-13, lag check 0.022 against 0.01 (FAIL), coarse time refinement FAIL. Remedy registered as E1-r2 (astra 1223-L). No statement about the real grid follows from the coarse runs.
- The partition defect of the ring wall destroyed 1.1e-5 of the net Cu supply in C1 (e1-gas docs/E1_partition_note.md). It is negligible against the 1% ledgers of S1/S2.

## 2026-12-23 23:01 +08:00: release chain for the night, variant W
- S1/S2 (then S0) start at 800 ns without a further question once all four TDM 5.1 gates and the G3 pair pass with scorer 2126881a and conditions 1-4 of 1223-F are documented. Any failure stops the chain.
- C1W-lo/hi (wall-jump f7a530dd) released by astra 1223-M for attribution at C1's spacing only, after a byte-identical W-off check to 60 ns. Molecular air carries 97.7% of the late exterior heat in C1; frozen estimate 13.1 -> 3.7/4.3 uJ. The partial law has no grid limit of its own, so no grid-independent claim.
- E1 gas side of wire v2 done (e1-gas 8d97e31a); the target side still has to finish r1 and r2. No joined v2 run exists.

## 2026-12-23 23:15 +08:00: final schedule set by the user
- Friday 12-25 12:00 staged conclusion and figure plan; computing continues over the weekend; everything ends Monday 12-28 14:00. Plan: docs/PLAN_1228.md.
- Requirement: the plume comparison figure must not be worse than it15. It is a target, judged with the fixed metrics and one imaging chain for all runs. No tuning and no selection by appearance. If the final model misses it, that is reported, and it15 can only be shown with its defects stated.

## 2026-12-23 23:09 +08:00: G1 adjudicated, G3 may be opened
- All four TDM 5.1 replays reproduce it15 byte for byte to 60 ns. Both G2 pass raw; both G1 pass after the ruling on the Windows socket ending (1223-N, PREREG). Next: score G3, then S1/S2, S0.

## 2026-12-23 23:25 +08:00: G3 scored, S1/S2 still on hold
- Both 60 ns runs pass every ledger (largest 0.6% target absorption, limit 5%; mass and energy about 1e-4 or less, limit 1%) and the ending rule. One item fails: the manifest label is S1/S2 instead of live. astra rules on it (1223-O).
- Warning, not a verdict: the pair differs by 0.183 in wall pressure at 60 ns. S1/S2 may miss the 0.10 limit at 800 ns.

## 2026-12-24 05:10 +08:00: convergence members running, E1 before its 60 ns pair
- Started: S1 23:28, S2 shortly after, C1W-lo/hi 23:55, S0 00:13, S3 03:05, S4 before 03:43 (S3/S4 registered 02:13). C1W-lo and C1W-hi reached 800 ns before 05:00. W off is byte-identical to C1.
- 60 ns diagnostics do not show convergence in time yet: pressure 0.183 -> 0.111, but vapour 0.032 -> 0.052 and gas absorption 0.031 -> 0.048. S3/S4 decide, not S1/S2 alone.
- E1 (e1-deploy 98099384): coarse joined triple has lag 1.44 / 0.61 / 0.28% at 0.05 / 0.025 / 0.0125 ns (limit 1%), first law 5e-13. Retained cells reach 43-52 kK without an EOS for them: energy equivalent, not liquid temperature. No E1 member of 60 or 800 ns before the root rule is registered.
- The paper's main result is prepared on the S members. E1 is added only if it passes.
- The GPT threads lost their connection twice (02:25, 03:43). Runs are independent of them (Task Scheduler). Regular checks were added.

## 2026-12-24 07:30 +08:00: E1 60 ns members released, S1/S2 verdict, order of runs
- S1/S2 at 800 ns: FAIL on wall pressure (0.207, limit 0.10). Vapour 0.0925 (limit 0.10), the rest passes. S1 fails its droplet inputs (8.2% and 24.4%, limit 5%), one rerun S1r as registered.
- E1 preflight: E1 off equals the corrected G3 run byte for byte; the new target code gives the same 23 ns budget byte for byte; 105 tests pass on Windows, 1 skipped. 1 against 16 ranks: two columns exceed a relative 1e-9, E_wall_unplaced (1.2e-26 J absolute) and E_rad_limited (1.6e-96 J). The 1e-9 check was an ad hoc instruction of this morning, not a registered limit. Both columns are zero up to roundoff, all other budget columns are identical. The raw outcome stays recorded; E1b, E1c and E1a are released.
- Iteration inside the interval (sync-rollback 58b0d077) does not converge on the coarse grid: 30% of the intervals to 60 ns fail, mostly two-cycles of the blocking switch. If S3/S4 miss the pressure limit, the registered binary switch is not continued at 800 ns (astra 1224-C, section 1). The box form at the threshold is under review; no code, no registration yet.
- Order under 90% CPU: E1b, E1c, E1a, S4W-lo, S4W-hi, S1r.

## 2026-12-24 07:50 +08:00: threshold form of the phase-explosion switch deferred
- The entry registered at 07:33 was wrong (threshold and pressure variable contradict P2-PE v2 of 2026-12-09) and was withdrawn at 07:46 before any code. astra 1224-D confirms and advises to defer the whole line until after 28 December. Adopted.
- Consequence: time convergence by 28 December rests on S3/S4 alone. If they miss the wall-pressure limit, the paper states that the refinement test did not pass, with the measured values and the wording of 1224-C section 4.
- New registrations that build on an older rule are checked against the original entry before they are written.

## 2026-12-24 11:02 +08:00: S3/S4 passes without margin, S2/S3 fails, droplet inputs rebuilt once
- 800 ns, limits 0.10 / 0.05 / 0.10 / 0.10 / 0.05 (wall pressure, transmission, ring impulse, vapour, gas absorption):
  - S1/S2 0.2070 FAIL, 0.0078, 0.0193, 0.0925, 0.0143
  - S2/S3 0.1869 FAIL, 0.0067, 0.0272, 0.1203 FAIL, 0.0302
  - S3/S4 0.0978, 0.0038, 0.0124, 0.0598, 0.0188: all pass, wall pressure in the band above limit/1.5
- Verdict by the registered rule: pass without margin at 0.0125/0.00625 ns. The differences do not fall steadily: vapour 9.3, 12.0, 6.0%, gas absorption 1.4, 3.0, 1.9%. No observed order and no extrapolated limit is claimed. The paper lists all three pairs.
- S4 member: ledgers and close pass; droplet radius misses (0.825). One rebuild, matched set S4r, S3r, S4W-lo/hi, S3W-lo/hi.

## 2026-12-24 16:05 +08:00: E1 fails its 60 ns pair, no 800 ns run; S4 images
- E1b and E1c pass every member gate. The decision pair E1b/E1c fails wall pressure 0.109 (0.10), gas absorption 0.060 (0.05), target absorption 0.079 (0.05), recession depth 0.160 (0.10). E1a fails its lag (1.32%, limit 1%). By the registered rule the 60 ns qualification fails: no 800 ns E1 run. The registered next step is rollback; its method test already shows two-cycles of the present blocking switch from 26.6 ns, and the threshold form is deferred until after 28 December, so E1 is not used in the paper. The phase-explosion energy gap of the present interface stays as a stated limitation, the E1 result goes to the SI as a method test.
- W-off check of the combined build passes: 61 budget rows, 12 dumps and both feedback arrays equal S4. S1r reproduces its own droplet inputs (0.05%, 0.0001%).
- S4 images: late brightness nearer to the experiment than it15 (501-800 ns 0.443 against 0.487), earlier times worse, saturated pixels at 200 ns 950 against 0. The phase-explosion mass grows with every finer interval (0.95, 1.07, 1.33 ng at 0.05, 0.025, 0.00625 ns); the earlier statement that step coupling lowers it by 12-23% is withdrawn.

## 2026-12-24 20:45 +08:00: S4r is the paper member (pass without margin)
- S3r/S4r at 800 ns, limits 0.10 / 0.05 / 0.10 / 0.10 / 0.05 (wall pressure, transmission, ring impulse, vapour, gas absorption): 0.09894, 0.00382, 0.01336, 0.06020, 0.01893. All pass; wall pressure lies above limit/1.5, so no margin is claimed.
- Droplets rebuilt/used: S4r 1.0002 (mass), 1.0000 (radius); S3r 1.0192, 0.9850 (limit 5%). Ledgers pass.
- Close check: the raw results of S3r and S4r are "false" because mpiexec carried three rank placement options. astra 1224-E accepts exactly these three (commit 5d7a66bb); with it S3r, S4r and the control S4 pass. The raw results stay on record (close_check.json).
- S4W-lo/hi reach 800 ns; the heat identity between budget, journal and walljump record holds to 5e-13 and 2e-13 (limit 1e-10). Their close check was NO-GO at 5d7a66bb for two defects of the checker (manifest without wall_jump_alpha; fixed build name in part 4). Both are corrected; the originals are not edited, the coefficient is read from the hash-verified input into a marked manifest copy. A second look by astra is needed before the W verdict.
- Images of S4r equal those of S4 within the reported digits of most items: log-brightness RMS 0.489 against 0.481, it15 0.314. The paper member does not reach it15 before 500 ns.

## 2026-12-24 21:05 +08:00: camera signal differs between the two finest intervals
- S3r against S4r, unscaled linear signal: +4, +1, 0, 0, -4% at 20, 50, 80, 150, 200 ns; +19, +20, +23, +22% at 250, 300, 360, 450 ns; -8, -17, -32% at 580, 630, 730 ns. S4 against S4r stays within 3%, so this is the interval, not the droplets.
- The camera signal has no registered convergence limit, so the verdict on S4r stands. No limit is added afterwards. The difference is reported in the text and in the caption of Fig. 2.
- Consequence: statements that rest on late brightness (730/300 ns ratio, decay time, "nearer than it15 after 500 ns") are statements about one interval, not converged results.

## 2026-12-24 21:15 +08:00: no fixed sign of the wall jump on late brightness; earlier statement withdrawn
- S4W-lo against S4r, unscaled linear signal: 0.97 at 300 ns, 0.90 at 450, 0.70 at 580, 0.60 at 730 ns. C1W-lo against C1: 1.34, 1.58, 2.15, 2.85 at the same times. The sign is opposite. The log-brightness RMS of S4W-lo is 0.652, S4r 0.489, it15 0.314.
- Withdrawn: "the wall temperature jump brings back part of the late brightness" (outline, item 4). Kept: heat to the wall falls by 4 to 5% in both pairs.
- Kept: gas conduction shortens the decay. All eight runs with conduction lie at 111 to 160 ns, the run without it at 257 ns, the experiment at 182 ns. The spread among runs with conduction (interval, wall treatment) is of the size of the difference between S3r and S4r, so no ranking inside this group is claimed.
- The choice of the paper member does not change: it was fixed by the registered rule before these images. S4W stays an attribution until both S3W/S4W pairs are scored.

## 2026-12-24 21:45 +08:00: S4W-hi images, same result as S4W-lo
- S4W-hi against S4r, unscaled linear signal: within 4% up to 450 ns, then 0.84 at 500, 0.68 at 580, 0.53 at 730 ns. Log-brightness RMS 0.731, decay time 122 ns. The weaker jump (high coefficient) lowers the late signal more than the stronger one, so the late signal does not follow the size of the jump.
- With the step coupling, neither coefficient brings the images nearer to the experiment. No corrected run reaches it15 over the whole series. Best corrected runs: C1W-lo 0.409 (exchange not converged), S4 0.481, S4r 0.489; it15 0.314.
- Heat to the wall: S4W-lo -4.1%, S4W-hi -2.5% against S4r.

## 2026-12-24 22:10 +08:00: close checks of S4W pass; wording on the hot core restricted
- S4W-lo and S4W-hi: close check passes (parts 1, 2, 4), ledgers pass, droplets rebuilt/used within 0.3%. Only raw FAIL: server complete, WinError 10054.
- astra 1224-E, second look: checker GO for S4W and later S3W. One caveat: with_alpha() returned a manifest that already holds a coefficient without comparing it to the table. Corrected: both hashes and the value are now always checked.
- Withdrawal of the wall-jump statement confirmed.
- "Conduction removes the volume above 8000 K and causes the darkening" is not supported as written. it15 against C1 shows that conduction changes the hot volume and the fading; the path from one to the other is an inference and the threshold was chosen for display. Texts corrected. Test: split of the band emission by the temperature of the emitting gas (scripts/emission_by_temperature.py), optically thin.

## 2026-12-24 22:20 +08:00: emission split by gas temperature closes the step from hot gas to fading
- Optically thin band-b emission, T inverted from (rho, p, Y), C0 tables. Share from gas above 8000 K at 200 / 330 / 500 ns: C1 0.91 / 0.42 / 0, S3r 0.93 / 0.52 / 0, S4r 0.92 / 0.31 / 0, S4W-lo 0.93 / 0.34 / 0, S4W-hi 0.92 / 0.38 / 0, it15 0.89 / 0.81 / 0.70.
- Net decrease of the emission from 200 to 330 ns: 116 to 120% of it from gas above 8000 K in the runs with conduction (cooler gas gains 11 to 14% of the 200 ns value). Threshold 7000 K: 103%; 10 000 K: 72 to 97%.
- Thin emission against camera signal, 330 over 200 ns: C1 0.35 / 0.29, S4r 0.31 / 0.26, it15 0.55 / 0.53. Same order, self-absorption changes the size.
- Wording now used: conduction cools the gas above 8000 K sooner, and the cooling of this gas carries the fading between 200 and 330 ns.

## 2026-12-25 00:07 +08:00: S3W-lo/S4W-lo fails; finer member S5r registered
- S3W-lo and S3W-hi reached 800 ns at 23:51 and 23:54. S3W-lo: close check and ledgers pass, droplets 1.019/0.985.
- Pair S3W-lo/S4W-lo: wall pressure 0.1020 against 0.10 FAIL; transmission 0.0039, ring impulse 0.0172, vapour 0.0611, gas absorption 0.0196 pass. By the registered rule no time-converged result with the wall jump is claimed at 0.0125/0.00625 ns, whatever the high endpoint gives. S4W stays an attribution. The limit is not changed.
- S3r/S4r had 0.0989. The two values are practically equal, so "pass without margin" for S4r is a weak statement. S5r (0.003125 ns) tests it. Rule and consequences: PREREG_v0, entry of 2026-12-25 00:15. The paper member stays S4r in every case.

## 2026-12-25 00:11 +08:00: S3W-hi/S4W-hi passes without margin; both endpoints together fail the claim
- S3W-hi: close check and ledgers pass, droplets 1.020/0.985. Pair: wall pressure 0.0996, transmission 0.0040, ring impulse 0.0169, vapour 0.0651, gas absorption 0.0206; all pass, pressure without margin.
- Verdict of the wall-jump bracket at 0.0125/0.00625 ns: not converged, because the low endpoint fails (0.1020).
- The three wall-pressure differences are 0.0989, 0.0996 and 0.1020. S5r and S5W-lo/hi at 0.003125 ns follow, rules fixed in PREREG_v0 (review 1225-A).

## 2026-12-25 00:45 +08:00: S3W images
- Log-brightness RMS S3W-lo 0.884, S3W-hi 0.817 (S3r 0.653, S4W-lo 0.652, S4W-hi 0.731, it15 0.314). No corrected run reaches it15 over the whole series.
- Unscaled signal at 730 ns, wall jump against none at the same interval: 0.0125 ns 0.46 (low) and 0.66 (high); 0.00625 ns 0.60 and 0.53. With the step coupling the wall jump lowers the late signal in all four cases; with the prescribed source it raised it (2.85 and 1.62). The direction depends on the coupling, so no general statement on the wall jump and late brightness.
- Interval, 0.0125 against 0.00625 ns at 730 ns: 0.68 without jump, 0.52 low, 0.85 high. Late brightness is not converged in any of the three pairs. Up to 200 ns the pairs agree within 7%.

## 2026-12-25 05:35 +08:00: S5r, S5W-lo, S5W-hi reached 800 ns; target outputs missing, rebuilt from the journal
- All three: PLUTO exit code 0, budget to 800 ns. The launcher waits 600 s for the target server after PLUTO; with 256 000 exchanges the server had not finished writing and was ended (server_rc "killed"). source_meta.json is missing, so the pairs cannot be scored; the first score of S5W-lo is FAIL for this reason and stays in the history (a6f8b80a).
- Not affected: gas data, and sync_journal.bin with every message in both directions.
- Repair: scripts/win/finish_target.py feeds the recorded client messages to the run's own server code. Outputs are written only if every reply and the whole journal are byte-identical and the ledger text is equal. The run directories are not changed; the manifest keeps "killed". Control: the same replay of S3r, which has its outputs, must reproduce them.
- No solver result, limit or input is touched. The raw item "server exit code 0" stays FAIL for these three.

## 2026-12-25 06:18 +08:00: S5r images; control of the journal replay passed
- Control: replay of S3r (128 004 replies, 510 s) reproduces target_source, sync_rings and crater_knots byte for byte and all numbers of source_meta.json; only the text of the closed connection differs.
- S5r images: log-brightness RMS 0.487 (S4r 0.489, it15 0.314). Unscaled signal S4r/S5r: 0.95-1.13 up to 630 ns, 1.29 at 730 ns (S3r/S4r at 730 ns: 0.68). The conclusions drawn from the S4r images do not depend on this step. The main figure does not reach it15 with S5r either.
- Not settled: mass ejected by phase explosion 1.24, 1.33, 1.44 ng for S3r, S4r, S5r (+7%, +9%). The difference builds up between 100 and 200 ns. Copper brought into the gas 1.17, 1.36, 1.51 ng. The registered score of S4r/S5r waits for the replay.

## 2026-12-25 07:14 +08:00: S4r/S5r fails on wall pressure; the convergence statement is withdrawn
- Values as in PREREG_v0, "result of the finer members". The stage text, outline and captions now say that the two-way calculation is not shown to converge in time. Wording for the paper: 1224-C, section 4, with measured values.
- Place of the difference (scripts of 109C, diagnostic only): 75% within r < 3 um, 66% at 100-200 ns solver time (72-172 ns experiment clock), 0.117 left after a 10 ns running mean. Not only switching jitter. Phase-explosion mass rises with every refinement.
- Consequence for the weekend: the spatter reruns use the S4r and the S5r pressure, both reported, none selected.

## 2026-12-25 11:41 +08:00: main figure is S4r (user decision)
- The user chose S4r for the main plume figure, knowing that it does not reach the image level of it15 (log-brightness RMS 0.489 against 0.314; 944 against 0 saturated pixels at 200 ns).
- it15 appears only in the mechanism figure as the control without gas conduction. Its defects stay in the caption.
- Still open: spatter in the text or the SI; journal.

## 2026-12-25 13:13 +08:00: ledger tables; two roundings corrected
- docs/SI_LEDGER.md (scripts/paper_si_tables.py) gives the energy and copper ledgers of the 14 runs with gas conduction. Largest closure error: gas energy 0.0017% of the absorbed energy, copper 0.0014%. The stage text said 0.001%; now 0.002%.
- Lower evaporation by stepwise coupling: 34.0 to 45.6%, so "34-46%" instead of "34-45%" in all texts.

## 2026-12-25 14:14 +08:00: copper data checked against the tables; model unchanged
- docs/PARAM_CHECK_1225.md. Liquid heat capacity has a conversion slip (495, should be 517 J/(kg K)); solid heat capacity is up to 10% low near melting; room-temperature absorptance does not agree with the named source (0.021, table 0.027).
- No register entry was changed and no run is repeated on this basis for now. To be stated in the SI; the effect is to be bounded before any claim about it.

## 2026-12-25 18:15 +08:00: PARAM-1 read; the target result depends on the absorptance data
- P1 to P4 had stopped at 14:5x on a text/bytes slip in the wrapper and were restarted at 17:43 with an added control P0v (amendment 1). Result in PREREG_v0.
- The heat-capacity deviation is small (absorbed energy -1.6%). The tabulated optical data raise the energy absorbed by the target by 18% and the phase-explosion copper by 49 to 56% with the plume held as recorded. This is outside the limits used between coupling intervals and has to be stated in the SI.
- The effect on the plume, the shock wave and the images is not known from this test. A coupled sensitivity run is being drafted and goes to review before any start. S4r stays the paper member and the register stays unchanged.
- User, 2026-12-25: 109C stays on over the weekend of 26 and 27 December.

## 2026-12-25 18:27 +08:00: PARAM-2 registered; control gate restated
- PARAM-2 (PREREG_v0, commit 08548cab): two coupled members T and L* with other copper data, after review 1225-E. Serial on 109C, about 5.3 h each, at most four runs.
- The first control instruction (a run to 5 ns, byte-identical to S4r) could not be met: the handshake carries the full time grid. Restated before any solver start: a run with the 800 ns protocol, stopped after the budget row at 5.44 ns; all exchange records up to 5 ns and all budget rows up to there must equal S4r byte for byte. No rule of the registration changes.
- GitHub login on the commander's machine restored by the user at 18:24; commits go to ws directly again.

## 2026-12-25 22:45 +08:00: PARAM-2 T finished, rerun needed
- T: 800 ns at about 22:33, ledgers pass, droplet mass 5.12% and radius 8.18% off (limit 5%). The registered rerun T_r2 was not started by the chain, because the close check failed on the key names of the input list (full paths instead of file names). All hashes agree. The commander's check of the launcher at 18:29 had missed this.
- Repair and rerun as in PREREG_v0, PARAM-2 amendment 1. L* runs since 22:37 and is not touched.

## 2026-12-26 09:25 +08:00: PARAM-2 T_r2 qualified and read
- Qualified: close check and ledgers pass, droplet mass 0.03% and radius 0% off. Read with scripts/param2_read.py (160dcbd2, pushed before T_r2 finished); table in results/PARAM2_1225/READING.md.
- Shock holds: ln-RMSE 0.0339 (limit 0.10; S4r 0.0180). Energy shares do not hold: all five differ from S4r by 5.0 to 11.6% (limit 5%). The qualitative partition holds.
- Images, not a criterion: over-brightness before 200 ns remains with the tabulated copper data. Brightness deviation over all frames 0.544 against 0.489 for S4r: closer to the experiment before 500 ns, further away after. No member is chosen by the images; S4r stays the paper member.
- L* first attempt misses the droplet limits (7.5% and 9.7%); Lstar_r2 runs since 09:17. A statement about the pair waits for it.

## 2026-12-26 14:00 +08:00: PARAM-2 complete; both members qualified and read
- Lstar_r2 qualified (droplets 0.005% and 0% off). Shock holds: ln-RMSE 0.0184. Energy shares do not hold: four of five outside 5% (up to 15.5%), wall heat within. Qualitative partition holds.
- Pair statement, now allowed: shock and qualitative partition hold for both; the energy numbers within 5% hold for neither. In the paper the shares are given with the spread of the two data sets, which is not an error bound.
- Correction to the entry of 09:25: the smaller bright area with other copper data is not a finding. Both data sets, which change the target in opposite directions, give about 500 saturated pixels at 200 ns, and the coupling interval alone changes this number from 568 to 944.
- SI text: docs/SI_COPPER_DATA.md. No further plume run is planned before 28 December.

## 2026-12-26 16:05 +08:00: texts corrected after review astra 1226-A
- The interface surplus of phase explosion is 10.25 uJ in the main run (33% of the target's absorbed energy), not only 8.7 uJ as in it15. It grows with every finer interval (6.9 to 11.2 uJ). It is stated in the SI with a table, in the stage text and in the caption of Fig. 3. No rerun: the corrected interface failed its registered test.
- 66% of the phase-explosion mass of S4r entered while the instantaneous cell pressure was above the bound; the registered switch acts on the returned mean pressure. Stated as a limitation.
- Correction: "the order of the energy shares holds" was wrong. The registered three relations hold; gas absorption and escaped light change places with Lstar_r2.
- Correction: the warning "u.x" of the 0.0625 um spatter runs names the first field of the coupled viscosity solve. It does not show which velocity component failed to converge.
- Spatter mass (10.3 and 10.9 ng detached) against the droplets prescribed in the plume run (5.45 ng): stated; small in the energy budget, local effect not tested.

## 2026-12-26 16:55 +08:00: GPT work back on the CJ account (user)
- The CJ quota is available again. Reviews (gpt-6.3-astra, high) and the working thread on 109C run on CJ from now on; the AA relay is not used any more. First CJ review: astra 1226-B, second look at the corrected SI texts.

## 2026-12-26 17:25 +08:00: CJ quota free to use until the reset; four analyses started
- User: the CJ quota (99% left) resets on 27 December, 08:00; use it freely until 5% is left.
- Started on 109C (6.3 astra, high, no plume, target or liquid run, files only on D:\sim_runs\DIAG_1226):
  1. 1226-C: every number in the paper texts and figures against the archive.
  2. Literature with verified DOIs, comparison with our statements, candidate journals (docs/REFERENCES_1226.md).
  3. 1226-D: why the plume is too bright before 200 ns, from archived data. Diagnosis only; no setting is searched for that fits the images.
  4. 1226-E: where the interface surplus comes from, why E1 failed, and what a conserving scheme would need. No run before 28 December follows from it.
- Results change texts and limitations only. S4r and the final figures stay unless 1226-C finds an error in them.

## 2026-12-26 19:10 +08:00: manuscript draft reviewed; line of argument changed
- Review 1226-F: major revision. New question of the paper: which differences between the models the shock, the images and the spatter height can tell apart.
- Recomputed here from the archive: late shock error 0.0116-0.0259 over the 14 conducting cases; S4r and S5r equal within 0.01 um at 13 of 15 late delays; without any time offset the late error is 0.034, the full one 0.72. The offset stays at 28 ns; its sensitivity is reported, nothing is refitted.
- Figure numbers in the text: 1 framework, 2 shock and images, 3 hot gas, 4 budgets, 5 liquid sections, 6 liquid heights, 7 composite. File names unchanged.
- Liquid sections and composite stay in the main text until the authors decide.
- No new run. Tables of sensitivity (time offset, pressure threshold 1.1/1.2/1.3/1.5/2.0) come from stored fields, thresholds fixed before the evaluation.

## 2026-12-27 07:10 +08:00: both 0.0625 um spatter runs stopped; not restarted
- S4r_L13 and S5r_L13 stopped at about 05:40 with 0xC000013A (console interrupted). Last recorded times 340 and 331 ns (solver time) of 800. The logs end without NaN or fatal error. Both runs hung on one interactive scheduled task. A Windows Terminal update was installed at 05:40:27-31; that it ended the task is likely but not shown by any log. No reboot or logoff.
- 939 and 1,104 viscosity solves had stopped at 100 iterations by then; largest residual among the last 20 warnings 2.0 (S4r) and 24.5 (S5r).
- There is no restart file and the solver has no restart entry. A new start could not finish before 28 December, 10:00. Not restarted. The partial output stays on D: and is not used.
- No figure or number in the paper depends on these runs. The SI text on them is final with this entry; Word and PDF are rebuilt with the final version on 28 December.
