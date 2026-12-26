# Brief 1216: spatter–plasma coupling toward a Fig. 4e2-like composite (fact pack for the three-way review)

This is a neutral fact pack. Reviewers should read the referenced files directly; numbers are given as recorded.

## 1. The supervisor's goal (2026-12-16, after the S-v0 deliverable)
The S-v0 one-way work was judged very good. The final step is to put spatter and plasma together, with their mutual interaction. The user named examples:
- recoil pressure from the plasma on the spatter;
- melting/evaporation of the spatter inside the plasma;
- "things I have not thought of".

**Final target:** a simulated image like main-text **Fig. 4e2** of Chen et al., LPR 2025, 19, 2400388.

**Milestones (Beijing time):**
- **2026-12-18 12:00:** a good intermediate result.
- **2026-12-21 12:00:** the best result approaching final.

## 2. What Fig. 4e2 is (data/exp/paper/droplets_notes.md, verbatim-located passages)
- High fluence: 105 J/cm², 0.4 mJ.
- **Panel content:** a merged composite of a pump–probe image (spatter + shock wave; background-subtracted shadowgraphy) and an ultrashort-exposure plume emission image. All composites are in SI Fig. S14, at **150, 210 and 330 ns**.
- **Paper's reading:**
  - The bright, high-temperature area near the plume centre coincides with the top of the molten copper.
  - The spatter top and the plume bottom (binarisation threshold 80, high fluence) rise together at about 344 m/s.
  - The spatter height is stable after about 500 ns. The authors interpret this as molten Cu evaporating ("explosive evaporation") when it enters the hot plume centre (luminance > 100), generating NPs that are redeposited by recoil pressure.
- **Fig. 4e1 points:** data/exp/paper/spatter_top_fig4e1.csv. The spatter top is 5–7 µm until 90 ns, 22 µm at 130 ns, 52 µm at 180 ns, 82 µm at 300 ns, 110 µm at 440 ns, and about 160 µm from 480 ns.

## 3. Current assets
**Plume (PLUTO 4.4-p4 + lipsim modules, axisymmetric):**
- **Reference:** T078 r3 it15. Setup in results/T078/it15_setup: 16 ranks, about 5 h; grid 0.5 µm (r) by 0.25 µm (z) near the wall.
- **Target-side coupling:**
  - Knight/PE evaporation source on floor rings;
  - growing-crater ring wall of height D (v1x3b), on a flat floor;
  - legacy droplet scalars DROP_M/DROP_VD (non-causal);
  - P2-SR target–plume pressure coupling, not converged.
- **Imaging:** a camera forward model (C0 / C1 / C2) for S4 frames, band b.
- **Shock:** the shock log-RMSE is a tracked metric.

**Spatter (Basilisk VOF, spatter/crown.c, axisymmetric, incompressible, no phase change):**
- Driven one-way by the it15 face pressure p_wall(r, t), applied below H_A = 2 µm (mode A). Mode B (gas pressure on the whole interface) is not implemented.
- **Deliverable:** results/T094/DELIVERABLE_1216.md (v3.5), with results/T095/bv/NOTES.md.
- **Robust:** M_above about 10 ng; crater about 11 µm.
- **Not robust:**
  - H_any rise/plateau depend on H_A, non-monotonically (X: 166/91/110 m/s; F: 564/396/466 m/s for H_A 1/2/4 µm);
  - drop yield is not grid-converged;
  - X M_above is 9.53 (Windows) against about 10.1 ng (Linux).
- **Against Fig. 4e1:**
  - X: rise about 90 m/s, plateau residual about −100 µm;
  - F: rise about 400 m/s, no plateau (+51 µm).
  - The experiment lies between them after 180 ns.
- **Already rendered:** a composite of spatter + plume frames (F5) in results/T094/final/*/F5_spatter_on_frames.png, one-way.

**S-v1a, registered today (docs/PREREG_v0.md "S-v1a", amendment A; docs/S-v1a_impl_plan.md):**
- The VOF above-face liquid is imposed as a moving wall in PLUTO.
- Geometry export runs X_L12_pc and F_L12_pc are running on bvrop8c.
- The PLUTO moving-wall code is not written yet. astra 1216-C listed four blockers: source replay, geometry export, the moving-wall reconstruction, and the verification gates.

## 4. Constraints
- **Supervisor rule:** no tuning to experimental data. Every new mechanism is pre-registered (PREREG) before implementation or results. Low-fluence data are reference only.
- **Compute:**
  - main workstation: 76 cores, WSL 64 vCPU;
  - bvrop8c: 48 cores / 96 threads, WSL;
  - cloud: 4 cores, light tests only.
- **Throughput:**
  - Basilisk OpenMP is best at 8 threads per run;
  - a VOF 0.125 µm run to 800 ns takes about 4–15 h;
  - a PLUTO it15-class run takes about 5 h on 16 ranks.
- The workstations are normally off from Friday evening to Sunday evening (user rule). Whether that applies this weekend is to be confirmed.
- astra reviews every key change, plus a 6-hourly code review. Claude writes code; Codex runs workstation cards.

## 5. Questions for the reviewers
Answer each with order-of-magnitude numbers where possible.

1. **Which interactions matter, and which can be neglected?** Candidates, not exhaustive:
   - (a) plasma/gas pressure and recoil on the rising liquid (mode B), including vapour recoil from evaporating liquid surfaces;
   - (b) plasma → liquid heat flux, and evaporation/ablation of the sheet and drops in the hot core (a possible plateau mechanism);
   - (c) liquid → plasma: the moving geometry (S-v1a), the Cu vapour mass source from spatter evaporation, momentum/energy exchange (drag, cooling), and radiation absorption/scattering by drops;
   - (d) anything else: shielding, shock–liquid interaction, NP formation, Marangoni, cavitation.
2. **What is the minimal coupled model that can produce a physically defensible Fig. 4e2-like composite by 12-18 12:00, and the best by 12-21 12:00?** Give it as a staged plan with kill criteria.
3. **How should the synthetic Fig. 4e2 be formed?**
   - the synthetic shadowgraph of the liquid (and the shock: density gradient), with the pump–probe background subtraction;
   - the plume emission (existing camera model);
   - the overlay, the thresholds 80/100, and the S14 times 150/210/330 ns.
   What can be compared quantitatively, beyond visual similarity?
4. **What must be PREREG'd now?** Which parameters are physical (from the literature) and which are numerical? Which results would falsify each mechanism?
5. **Main risks** for the two deadlines, and fallbacks.
