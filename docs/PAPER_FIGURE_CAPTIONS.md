# Paper figure captions — draft 1 (2026-12-22)

Drafted from the figure scripts, their `.notes.md` files and the astra 1221-N/O reviews. Times are on the experiment clock (solver time − 28 ns) unless stated. Every number below is taken from the archived outputs cited in docs/PAPER_FIGURE_PLAN.md; none has been re-derived for this text.

---

**Figure 1. Problem, computational chain and coupling channels (schematic, not to scale).**
(a) A 1064 nm, 60 ns pump pulse (modelled as a Gaussian of 60 ns FWHM) irradiates a Cu target, forming a melt pool and crater, a Cu plasma plume, a shock wave and molten-Cu spatter. In the axisymmetric model, off-axis detached pieces are rings; the marks are schematic sections through them. The experiment records side-view plume emission with a 10 ns gate and, separately, pump–probe shadowgraphy with a 515 nm probe.
(b) The target model (temperature-dependent absorptance, 1D conduction per ring, Knight-layer evaporation and phase explosion, melt and crater history) is iterated with PLUTO 2D r–z radiation hydrodynamics (LTE Cu–air EOS). The iteration exchanges the wall pressure and the laser transmission. The high-fluence reference used here is Picard iterate it15, for which the pressure and energy convergence criteria are not met. Two branches follow from it15:
- synthetic imaging (band-b emission over a 10 ns gate; an Abel-projected Gladstone–Dale shadow proxy);
- Basilisk VOF spatter simulations at three grid levels, forced in mode C.

In mode C, X uses the it15 input wall pressure and F its projected feedback; both use the X melt history. The selected face drive is applied below the original face, and the shifted, masked gas pressure above it. The VOF surface evolves without returning mass, energy or geometry to it15.

The comparisons with ref. [Chen 2025] are: Fig. S4 tests the synthetic emission, Fig. 3d the gas shock track, Fig. 4e1 the VOF spatter top and Fig. 4e2 the composite images.
(c) Exchange with the resolved VOF liquid:
- pressure is the only channel applied from plume to liquid (one-way, mode C);
- heating (W2) and the Cu evaporation capacity are diagnostics;
- moving liquid geometry is not included, and no VOF mass, energy or geometry feeds back to it15.

---

**Figure 2. High-fluence plume and shock wave: model fields and validation.**
(a) it15 fields at 79.5, 149.5, 299.5, 499.5 and 759.5 ns, mirrored about the axis.
- Left half: log₁₀T, with the colour saturating below 2.4 and above 4.6, and Cu mass-fraction contours at 0.1, 0.5 and 0.9.
- Right half: per-frame normalised numerical schlieren.
- Dashed curve on both halves: outermost p ≥ 1.3 p_amb along each ray, a 2D proxy for the shock.

(b) Experimental Fig. S4 frames (8-bit levels recovered by inverting the published jet colour map) compared with synthetic it15 frames: band b, self-absorbed, unmasked camera, a defocus disk of radius 218 µm (500 µm defocus, set from the 0, 20 and 30 ns frames) and a single series gain fixed at 300 ns. The target surface is placed at the bottom of the frame because the crop origin of S4 is not stated. The number of model pixels at ≥250/255 is given for each shown time.
(c) Axial shock radius (near-axis p > 1.2 p_out) compared with digitised Fig. 3d (high fluence). log-RMSE = 0.096 over the 21 of 23 points that fall within the simulated 772 ns; the 840 and 937 ns points lie after the end of the run.
(d) Image-moment widths σx and σz and the masked 8-bit summed signal L normalised at 300 ns. Lines: model it15; symbols: measurements on the S4 frames.
The it15 run uses an EOS table with a temperature floor near 200 K, which issued repeated threshold warnings (Methods).

---

**Figure 3. Liquid fields from the VOF simulations (r–z sections).**
(a) Case X at the finest grid (L13) at 202, 302 and 502 ns, all in the same view. Opacity encodes the volume fraction f; colour encodes the liquid speed |u|. The outline is the f = 0.5 contour, arrows mark f > 0.9 and grey is solid.
- The background is the illustrative absolute it15 pressure. The liquid frames at 202, 302 and 502 ns use the gas pressure at 199.5, 299.5 and 499.5 ns, sampled at z_P = z_V + D_P with D_P = 4.83, 5.25 and 5.61 µm; the 302 ns pairing applies to both X and F. The gas does not see the liquid. White indicates no gas sample, including the it15 ring-wall stencils.
- "+N outside view" counts connected f > 0.5 regions that lie wholly outside the view within each export window. At 502 ns the highest visible liquid is at 39.6 µm, while the full-sample top (91.2 µm, r ≈ 123 µm) lies off the panel.

(b) Crown-rim magnification at 202 and 302 ns.
(c) Case F at 302 ns, shown in a taller view. Above z = 112 µm only 0.5 µm far-field samples exist: the raster top at f > 0.5 is 111.8 µm, whereas the native H_any is 123.5 µm.

The panels use Basilisk full-field snapshots with 0.125 µm near-field sampling, displayed on a 0.0625 µm nearest-cell raster. X and F share the X melt pool. Off-axis detached pieces are axisymmetric rings shown in true section.

---

**Figure 4. Spatter top compared with the experiment.**
(a) Spatter top H_any versus digitised Fig. 4e1 for the X and F cases at grid levels L11, L12 and L13 (dotted, dashed and solid lines).
- F L12 became unstable at 234 ns, and the archived F L13 log ends at 344 ns.
- H_any is the unsmoothed maximum height of liquid cells with f > 0.5, including detached pieces. In X L11 it switches intermittently between height branches; the height trace alone cannot establish physical breakup or disappearance.

(b) Registered metrics:
- rise speed, from an OLS fit over 130–440 ns;
- RMSE, against the Fig. 4e1 heights over 90–640 ns;
- plateau slope over 480–640 ns;
- plateau residual, the mean H_any over 480–640 ns minus 160 µm.

n/a marks a registered window that the run does not cover. The vertical references apply only to the rise speed: the digitised OLS value of 293.3 m/s and the published value of 344 m/s. The late X heights remain sensitive to the grid.

---

**Figure 5. Coupling diagnostics.**
The leading set comprises the valid facet midpoints above 0.5 µm and within 10.72 µm of H_any. Gas times run from 79.5 ns (VOF 82 ns); the common comparison time is gas 499.5 ns / VOF 502 ns.
(a) Area-mean signed (p − p_amb) over the leading set (W2), shown as dots on the left axis, and its running time integral, shown as pale lines on the right axis. The integral reaches 0.0544 Pa·s for X L13 and 0.2169 Pa·s for F L11 at the comparison time. This is not the clipped load that mode C applies.
(b) Equivalent removal depth, obtained by integrating the leading set's area-mean heat flux for the K_up, S_lo, S_up and S_up(no radiation) branches (enthalpy 4.73 MJ/kg). It is compared with the instantaneous minimum leading-set V/A proxy. The minimum can differ from the top piece and includes an assigned 0.125 µm attached-edge proxy. Heating before 80 ns and the removal of individual fragments are not resolved.
(c) Cu evaporation capacity, obtained by integrating S_lo over the whole sampled interface above 0.5 µm and assuming that all of that energy evaporates Cu at 4.73 MJ/kg. It is compared with the it15 gas Cu inventory: 0.507 ng (33%) for X L13 and 1.744 ng (114%) for F L11 at the comparison time. These are upper bounds, not transferred masses.
(d) Detached pieces of X L13 (pool = 0): volume-equivalent radius against the magnitude of the piece-mean velocity, one point per piece. Labels are not tracked between frames.

---

**Figure S-low (proposed). Low fluence (42 J/cm², 0.32 mJ): L-1 diagnostic Picard sequence.**
(a) Axial shock radius for it0, it1 (α = 1/2) and it2 (α = 1/4) compared with digitised Fig. 3d (low); log-RMSE is 0.575, 0.637 and 0.630.
(b) L12 spatter top, with the model OLS rise over 130–440 ns (L-1) in the legend. The digitised Fig. 4d1 points (post hoc OLS 174 m/s) were added after the model results; they are a descriptive overlay only, with no registered score. The gas parcel model retains the high-fluence 344 m/s input. The published ≈190 m/s edge speed has an unspecified fit window and was used only for comparison.
"Accepted" means that a trial satisfied the diagnostic step rule; it does not mean the sequence has converged. For it2, the energy mismatch is +5.87% and the relative wall-pressure residual is 0.436. Details: results/T120/LOW_FLUENCE_SUMMARY_1222.md.
