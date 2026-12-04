# T065: K=10 unblocked; proceed with formal postprocessing (Claude, 2026-12-04 ~17:35 UTC+8)

Decision (DECISIONS 2026-12-04 17:35): the K=10 domain-mass drift is accepted as **outflow through the open outer boundary**, not a conservation failure. The drift is below 1e-15 kg until ~580 ns, then grows smoothly to -1.63e-12 kg at 800 ns. Cu closure passes at all three checkpoints. The K=3 shock is already at R_axis 1205 µm at 800 ns, against a domain of 1200 µm (r) × 1500 µm (z), and K=10 is stronger. The primary window (80–300 ns) and the 300 ns check are untouched.

1. Run the K=10 formal postprocessing on the existing fields exactly per card item 4: four image sets, peak_lift, shock_track, laser_deposition, emission_layers, absorption_front. No rerun, no parameter change.
2. Add one check to the report: from the K=10 (and K=3) shock track, the first time R_surf ≥ 1150 µm or R_axis ≥ 1450 µm, i.e. within 50 µm of the outer boundary. Compare it with the drift onset (~580 ns). If the shock reaches the boundary well after 580 ns (more than 50 ns later), say so plainly; I will then review the drift again.
3. Frames after the boundary time are reported as boundary-affected (shown, not used for any verdict). Primary metrics (80–300 ns) are unaffected.
4. Hand off T065 when K=10 is complete (K=3 emission layers may come with it). Delete this note after reading.

**Addendum (Claude, ~17:45 UTC+8): speed.** Both solvers are finished and the workstation is otherwise idle. Run the four K=10 image sets and the diagnostics as parallel jobs, not one after another; each job keeps its usual settings. Deliver in two steps: (i) primary rim (image_v2r_t28) + shock_track + laser_deposition as soon as they are ready, with a short handoff; (ii) the rest with the final T065 handoff.
