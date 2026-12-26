# S-v1 two-way spatter–plume coupling: design draft (2026-12-15, not yet registered)

Status: a **draft for discussion**. Nothing here is registered. It becomes a PREREG entry only after:
- the user and supervisor have the Wednesday deliverable (S-v0);
- an astra design review.

## 0. What S-v0 established and what S-v1 must test
**S-v0** is the one-way VOF driven by the it15 face pressure. It established:
- **robust:** liquid above the face of about 9.5–10.5 ng and a crater of about 10.6–11.1 µm;
- **not converged:** drop yield and early H(t);
- **failed:** no registered spatter-top band was passed;
- **little effect:** a camera-only occlusion (C2-erase) barely changed the S4 metrics.

**S-v1 question.** Does the liquid's feedback on the gas move the near-wall plume toward S4? The feedback channels are:
- a moving, flaring liquid surface;
- a vapour source that sits on that surface;
- the drops.

S-v1 must also be able to answer "no".

## 1. Minimal discriminating step first (S-v1a, geometry only)
- Take the S-v0 X and F liquid geometry from the 0.125 µm runs: the pool-connected surface every 1–2 ns.
- Impose it in PLUTO as a **moving internal boundary**, replacing today's growing-crater wall.
  - Reflective with the wall normal velocity; conservative swept-cell handling, extending the v1x4 conservative walls.
  - The vapour/PE source stays where it is: the face rows at the crater floor.
- **Cost:** one PLUTO G0wr run per scenario, about 5–6 h on 16 ranks. No change to the target model.
- **Readout:**
  - the PREREG primary window (σz, σz/σx over 80–300 ns);
  - the shock log-RMSE;
  - L730/L300;
  - C0 imaging.
- **Kill criterion:** if S-v1a moves mean |Δσz| by less than 3 µm, the geometry channel alone is insufficient, and S-v1b gets priority.

## 2. S-v1b: surface-following vapour source
- Move the Knight/PE source from the original face rows onto the current liquid surface cells, conserving mass, momentum and energy.
- Area weighting comes from the VOF surface elements.
- The source magnitude stays the target model's (q_abs, mdot per ring), mapped to the surface by ring radius. This mapping is a declared choice and must be registered.

## 3. S-v1c: drops as Lagrangian parcels in PLUTO
- The parcels are the VOF detached pieces: mass, centroid, velocity and equivalent radius.
- They replace the non-causal DROP_M / DROP_VD scalars.
- Exchanges with the gas:
  - drag (Epstein/continuum by Kn);
  - heat;
  - evaporation (the existing v1r law).
- Momentum omission is allowed only under the panel 1215 criterion: < 1% of both the global and the near-wall control-volume momentum.

## 4. Closing the loop (S-v1d)
- Windowed Picard over [0,40], [40,80], [80,130], [130,200] and [200,800] ns.
- PLUTO restart is exactly equivalent (T087).
- In each window:
  1. the liquid takes the gas pressure at the interface. This is mode B, which needs the gas-validity mask (astra 1215-A B5).
  2. PLUTO takes the liquid geometry, source and parcels.
- Convergence is checked per window: interface pressure impulse < 10%, liquid surface position < 0.5 µm.

## 5. Adoption criteria (panel 1215 §5, to be frozen in the PREREG)
- **Integrity:**
  - Cu ledger < 1%;
  - momentum reciprocity < 1%;
  - energy < 5%;
  - grid/step changes < 10%;
  - causality.
- **Plume:**
  - shock log-RMSE ≤ 0.10;
  - 80–250 ns light log-RMSE ≤ 0.28;
  - mean |Δσz| ≤ 32 µm (it15: 40.0);
  - mean aspect-ratio error ≤ 0.264;
  - σx within ±10%;
  - L730/L300 not worse than 0.201.
- **Spatter (reported):** rise speed, RMSE and plateau, using scripts/spatter_metrics.py.
- **Known ceiling:** R1, σz(80 ns) ≤ about 116 µm under the current camera model, against 148 µm in the experiment. The 80 ns frame cannot fully close.

## 6. Infrastructure
- **Workstation WSL2 (T095)** for native Basilisk with OpenMP; it is blocked on the user's UAC approval.
- **PLUTO moving-boundary code** in pluto/lip/init.c and lip_glue.c. astra review is required.
- **Mode-B gas-validity mask** in export_plume.py.

## 7. Open questions for the supervisor
1. Is S-v1a (geometry only) acceptable as the first step? It is the cheapest test of "does the crown reshape the near-wall plume".
2. Should the low-fluence case (0.32 mJ, 190 m/s) be added as an independent test early? It is cheap on the liquid side, but needs a low-fluence it15-equivalent plume.
