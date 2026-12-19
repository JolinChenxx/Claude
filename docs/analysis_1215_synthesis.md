# Panel 1215 synthesis: spatter simulation and spatter–plasma coupling (Claude + astra 6.3 + Carbon)

2026-12-14 23:xx Beijing. Brief: docs/brief_1215_spatter.md. Claude's independent view: docs/analysis_1215_claude.md (written before reading the other two).
- astra 6.3 thread: mcp:e3405e03…
- Carbon thread: mcp:9d61ec57… (the first attempt was blocked by a content filter; the rerun used reworded framing).

## 0. Checks (each cited fact verified against the repo)

| Claim | Who | Verdict |
|---|---|---|
| **The brief's crown evidence is out of date.** With conservative walls (T060/T061), the growing crater + crown gives \|Δσz\| 36.7 against 35.8 for the growing crater alone. The crown adds no shape gain and fails the shock (0.109) | astra | **Confirmed** (DECISIONS.md 2026-12-03 09:xx and 14:xx). The rigid-crown "over-collimation" in my brief came from the mirror walls, which leaked Cu (−43%) |
| **The it15 imaging already uses the measured spatter curve.** v3_rim_kz rim_occlusion reads spatter_top_fig4e1.csv | astra | **Confirmed** (configs/imaging/v3_rim_kz.yaml). Any "predicted" image must first remove this measured input |
| 5.4 ng of 5.5 µm droplets is **0.97 drops**, total projected area 9.3e-11 m² | astra, Carbon | **Confirmed. My view's "970 drops, 9e-8 m²" was an arithmetic error (I took the reciprocal of the drop mass).** Withdrawn. Drag of large drops is negligible. Fine fragments (≤100 nm) or the near-wall throat before breakup need their own check |
| Axis-minus-edge impulse 46–58 Pa·s, giving a radial speed scale of 600–761 m/s; impulse and energy are not limiting | astra, Carbon (same T088 data) | **Confirmed** (results/T088/it15_full.json). The mechanism is credible. The vertical speed still has to come out of the computation; neither scale is a prediction |
| Carbon: "zero free parameters, 315–350 m/s" | Carbon | **Not accepted as a prediction.** It assumes a launch angle of 70–80° and an "on-axis 480–540 MPa" estimate. It counts as plausibility only |
| A steady Bernoulli conversion at 338 MPa gives only 291 m/s; 344 m/s needs 473 MPa | astra, Carbon | Confirmed (arithmetic). It is one more reason the vertical speed must be computed |
| A ballistic 344 m/s front reaches about 232 µm at 730 ns. It does not stop at 160 µm; even the earlier 10 nm droplet run (T030) gave no plateau | astra | Confirmed (consistent with T030). **The plateau is the most discriminating test.** Physical height and "detectable height" must be reported separately |
| **R1 ceiling:** with the current S4 camera model, no emission inside the shock can make σz(80 ns) larger than about 111–116 µm, against 148 µm in the experiment | Carbon | **Confirmed** (DECISIONS.md 2026-12-03 08:xx R1). This must be said plainly to the supervisor: spatter coupling cannot close the 80 ns height gap fully. Part of the gap is instrumental or comes from the metric |
| WSL is not installed on the workstation | Carbon | Confirmed for 11-06 (results/T001/env.txt). Today's inventory is pending |
| ANSYS v261 exists | Carbon | **Only SCADE Rapid Prototyper (with its MinGW) is confirmed** (T005). Whether Fluent exists and is licensed is unknown; inventory pending |
| COMSOL 6.4 is present; earlier ALE melt-flow runs failed by mesh inversion | Carbon | Confirmed (prior/comsol/README.md). If its CFD module is licensed, a level-set two-phase model has no mesh-inversion problem. Added to the inventory |
| melt_depth_hist is a running maximum, not the instantaneous liquid thickness | astra | Confirmed (target/model.py: melt_max). The liquid fraction and temperature field need an instrumented replay of the target model (about 2.5 min) |
| The Fig. 4e1 point at 1500 ns lies beyond the plotted range (about 700 ns) | astra | Noted. Do not use the 1500 ns point; the plateau test uses 480–640 ns |

## 1. Consensus physics

**Mechanism.** The plume's uneven pressure on the melt pool pushes the melt outward. At the pool edge it turns up into a crown, which thins, breaks up and flies as droplets.

**Forces:**
- Marangoni stress is 10⁻³ to 10⁻⁴ of the pressure: negligible.
- Gravity is negligible.
- Viscosity is weak (Re about 3000–11000).
- Surface tension dominates only once the sheet is thinner than about 1 µm.

**Quantities to predict and test, with no fitting:**
- spatter-top h(t) on the fixed +28 ns clock;
- rise speed (high fluence 344 m/s, low fluence 190 m/s, ratio 1.81);
- the 480–640 ns plateau (about 160 µm);
- the ejected mass, which replaces the 5.43 ng assumption borrowed from a 532 nm, 6 ns experiment;
- the crater profile.

Run both forcing histories as two scenarios: x, the pressure fed to the target, and F(x), the pressure the it15 hydro returned. Their impulses differ by 16%. Do not pick the one that matches the experiment.

## 2. Solver route (ruling)

**Wednesday's critical path is "zero install + guaranteed delivery"** (astra and Carbon agree; I adopt it):

**A. Reduced-order model (ROM), guaranteed:**
- a radial shallow-melt layer driven by the it15 p_wall(r,t);
- the flux at the pool edge turns into a crown sheet;
- a Taylor–Culick rim;
- Rayleigh–Plateau breakup into Lagrangian droplets.

It is pure Python, already prototyped (scripts/spatter_rom.py), and runs in seconds. Required checks before use: mass conservation, the Bernoulli limit and the Taylor–Culick limit.

**B. Instrumented replay of the target model, guaranteed:**
- the exact T(r,z,t) and liquid-fraction fields of it15;
- the replay must reproduce the archived target_source.npz exactly, which proves the physics is unchanged.

**C. VOF free-surface CFD, the main high-fidelity attempt, with a gate:**
- **Basilisk.** All three panellists rank it best for the long term. Its Windows obstacle (no WSL) can be avoided: `qcc -source` turns the case into plain C99, which the workstation's existing MinGW gcc compiles. *(This is my addition; neither panellist proposed it.)* It needs the user's approval to download the Basilisk source. The case is drafted (spatter/crown.c).
- **Fluent or COMSOL level-set, if licensed:** the alternative that needs no download.
- **Gate:** if by Tuesday 14:00 Beijing there is no mass-conserving early VOF solution, VOF drops off the Wednesday critical path and the deliverables use A + B only.

**Not adopted for Wednesday:**
- OpenFOAM (needs an install);
- SPH (thin-sheet artefacts);
- turning PLUTO into a liquid solver (weeks of work).

## 3. Coupling mechanisms (ruling)

| Rank | Mechanism | Ruling |
|---|---|---|
| 1 | **Plume pressure → melt** (one-way) | Foundation for Wednesday |
| 2 | **Computed liquid occlusion in the camera**, replacing the measured rim mask. Three branches: C0 no mask; C1 the old measured mask, reference only; C2 computed geometry. An opaque liquid only stops the line of sight behind it; it must not erase gas emission in front of it | **Do by Wednesday.** It does not change the shock. It changes the image bottom, centroid and brightness, mainly at ≥150 ns |
| 3 | **Moving, outward-flaring, connected melt surface plus a vapour source that follows the surface** (astra #2, Carbon #1; replaces the current growing-crater wall, not added on top of it) | **The main lever after Wednesday** (supervisor's point 2). PREREG and astra review first. It must not repeat the rigid-crown mistake: computed geometry, finite height, breakup, moving walls |
| 4 | Droplet parcels exchanging mass and energy with computed sizes and launch histories, replacing the non-causal DROP_M/DROP_VD | Week 2. It may affect the late decay (L730/L300): if fine fragments exist, evaporation absorbs latent heat |
| 5 | Droplet momentum drag | Register an omission criterion: integrated momentum exchange < 1% of both the global and the near-wall control-volume momentum. Not neglected without that check |
| 6 | Droplet thermal emission and scattering in band b | Negligible (blackbody upper bound 0.0065%–0.12%, both reviewers). Not implemented |

**A coupled PLUTO trial by Wednesday (Carbon's plan): not on the critical path.**
- Stretch goal only, if the crown geometry is ready by Tuesday 14:00 and astra passes the code.
- One overnight run, labelled "exploratory, not adoptable".

## 4. Wednesday deliverables (2026-12-16 14:00 Beijing)

Each figure carries a label:
- **P**: forward prediction;
- **C**: conditional on the it15 forcing;
- **M**: uses measured input;
- **I**: illustration.

| Figure | Content | Source | Label |
|---|---|---|---|
| F1 Spatter morphology | r–z sections of the crown, rim and droplets at 50/80/100/130/150/200/300/500/730 ns; scenarios x and F(x) | ROM (plus VOF if it passes the gate) | C |
| F2 Spatter fields | Melt-pool T(r,z,t) and liquid fraction (target replay); sheet speed, thickness, rim mass, droplet size; VOF u, p, α if available | B + A (+ C) | C |
| F3 Validation | Predicted h(t) for both scenarios, with Fig. 4e1 (±5 µm, ±10 ns); plateau residual | A (+ C) | C (the measured data are only the comparison) |
| F4 Spatter + plasma | it15 gas T, ρ, Y_Cu with the spatter outline overlaid (one-way, same time) | export_plume + A/C | C |
| F5 Spatter + images | band-b C0/C1/C2 against S4; a composite in the style of paper Fig. 4 | camera re-imaging | C (C1 is M) |

**Cannot be promised by Wednesday:**
- a validated two-way coupled result;
- 3D crown fingers;
- the physical cause of the plateau;
- a guaranteed improvement of the near-wall plume shape.

## 5. After Wednesday (1–3 weeks)

**Week 1: liquid physics.**
- Basilisk axisymmetric VOF:
  - checks: Laplace pressure, capillary oscillation, impulse response, Stefan melting;
  - with melting and solidification;
  - grids of 100/50/25 nm.
- Compare the ROM against VOF.
- Target time-step and first-cell convergence (the PE burst is partly numerical).
- Optional: a 3D wedge to check the finger count and droplet size.

**Week 2: two-way coupling** (partitioned, in time windows):
- PLUTO supplies the interface pressure, gas state and transmission.
- The liquid model returns:
  - the moving, flaring connected surface with its normal velocity;
  - the vapour source on that surface;
  - droplets after breakup, conservatively handed over.
- Use time windows (restart is exactly equivalent, T087) instead of full-history Picard (gain 4–9). The camera uses C2.

**Week 3: matrix B0/B1/L0–L4.** This separates camera effects from gas-dynamic effects. Then:
- a blind low-fluence test (0.32 mJ, 190 m/s);
- PLUTO G0wr against G0wrr.

**PREREG adoption criteria** (combining astra and Carbon; frozen before any run):

| Group | Criterion |
|---|---|
| Integrity | Cu ledger < 1%; momentum reciprocity < 1%; energy < 5%; < 10% change with grid and coupling step; causality (identical prefixes give identical outputs) |
| Spatter validation | High-fluence speed within ±20% of 344; low-fluence speed within ±25% of 190; h(t) RMSE ≤ 25 µm; 480–640 ns plateau slope < 50 m/s; physical and detectable heights reported separately |
| Plume adoption | Shock ≤ 0.10; 80–250 ns light log-RMSE ≤ 0.28; mean \|Δσz\| ≤ 32 µm (it15 40.0); mean aspect-ratio error ≤ 0.264; σx within ±10%; L730/L300 no worse than 0.201 |

A spatter model that is physically right but does not improve S4 is still a valid result. It must not be changed to make the plume taller.

## 6. Bottom line

The supervisor's direction is sound. it15's own wall pressure carries enough impulse to drive the crown at the measured speed scale. That turns the spatter-top curve into an independent prediction test.

**By Wednesday:**
- a one-way spatter package: ROM plus target-replay fields, plus VOF if it passes the gate;
- composites with the it15 plume;
- predicted-occlusion camera branches.

**After Wednesday:** the "flaring connected melt surface plus a vapour source that follows the surface" is the real lever for improving the near-wall plume shape.

**Two expectations to set:**
1. The 80 ns height has an instrumental ceiling (R1): about 116 µm against 148 µm.
2. The earlier rigid-crown "improvement" mostly disappeared once the walls were made conservative.
