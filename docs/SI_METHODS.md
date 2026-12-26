# Supplementary methods and limitations

## 1. Target, plume, exchange and camera

### 1.1 Laser

We assume normal incidence and a Gaussian pulse of nominal energy 400 µJ at 1064 nm, 60 ns full width at half maximum and 22 µm 1/e² diameter. Supplementary Table 1 of Chen et al. [@DATA] gives a duration without a width convention and labels 22 µm as a radius. With nominal energy divided by π times the squared radius, a radius of 11 µm gives 105.2 J cm⁻² and 22 µm gives 26.3 J cm⁻². We chose the former to reproduce the quoted 105 J cm⁻². The on-axis Gaussian fluence is twice this nominal fluence. Solver time starts at 10% of peak on the rising edge. The peak is at 54.7 ns. Optical shares use the 393.6 µJ integrated by the plume solver from startup. Light travels without refraction along axial columns. Unabsorbed light at the target traverses the plume again.

### 1.2 Target

The 24 radial nodes extend from the axis to 27.5 µm. Faces halfway between nodes and a final half spacing give an outer integration boundary at 28.098 µm. Each ring has area π times the difference of squared face radii. The independent depth columns start at 293.15 K and contain 163 cells, starting at 10 nm and growing by 3% per cell to a total depth of 40.9 µm. The back face is insulated. There is no lateral conduction or recession in the main model.

We use three sweeps of an implicit banded solve, harmonic face conductivity and apparent heat capacity. The final apparent heat-capacity increment in enthalpy is applied to the stored enthalpy. The inverse table uses trapezoidal integration of heat capacity with two entries at the melting point separated by the latent heat of fusion. Enthalpies within this jump return the melting temperature.

For angular frequency ω, plasma frequency $\omega_p$ and electrical resistivity $\rho_e$ we use the Drude permittivity ε and absorptivity $A_D$,

$$
\nu=\varepsilon_0\omega_p^2\rho_e,\qquad
\varepsilon=1-\frac{\omega_p^2}{\omega^2+i\omega\nu},\qquad
A_D=1-\left|\frac{\sqrt{\varepsilon}-1}{\sqrt{\varepsilon}+1}\right|^2.
$$

The surface absorptivity is the adopted room-temperature value plus $A_D$(T) − $A_D$(293 K). Resistivity is linearly interpolated and continued above 2000 K with the slope of the last segment.

For copper-specific gas constant R, normal boiling temperature $T_b$, reference pressure $p_0$ and boiling latent heat $L_v$, the saturation law is

$$
p_\star(T)=p_0\exp[\frac{L_v}{R}\left(\frac{1}{T_b}-\frac{1}{T}\right)],\qquad
\rho_\star(T)=\frac{p_\star(T)}{RT}.
$$

For ordinary evaporation set x = $\bar p$/$p_\star$($T_s$), where $\bar p$ is the returned mean pressure and $T_s$ the surface temperature used for the flux. The exit Mach number is one for x ≤ $p_v$(1)/$p_\star$ and zero for x ≥ 1. In between, 60 bisections solve the Knight relation $p_v$(M)/$p_\star$ = x [@Vap] [@RCode]. Here $p_v$ is the exit pressure with heat-capacity ratio 5/3. Recondensation is a separate gas-side sink.

For rapid release the target clips $\bar p$ to the saturation pressures at 0.9 $T_c$ and 0.999 $T_c$ before inverting the saturation law. This gives a limit $T_l$ from 7020 to 7792.2 K for the adopted $T_c$ = 7800 K. The excess power density $q_{\mathrm{ex}}$ is the positive part of the volumetric surface enthalpy above its value at $T_l$, multiplied by surface cell thickness and divided by the target step. At $T_l$ solve for the nonnegative mass flux $J$,

$$
J\left[L^W+\frac{1}{2}\left(\frac{J}{\rho_\star}\right)^2\right]=q_{\mathrm{ex}},\qquad
L^W=L_v\left(\frac{T_c-T_l}{T_c-T_b}\right)^{0.38}.
$$

Limit $J$ to $\rho_\star\sqrt{\frac{5RT_l}{3}}$ and set $J$ to zero at or above $p_\star$(0.999 $T_c$) within a relative tolerance of 10⁻¹². The exit speed is $J/\rho_\star$. Only latent and exit kinetic energy used by this flux are removed. Any unused enthalpy stays in the surface cell. The receiving gas accepts this source and records local pressure exceedances for diagnosis.

### 1.3 Plume
We solve the axisymmetric compressible flow equations in PLUTO (Table S20) with a tabulated equation of state for copper and air in local thermodynamic equilibrium. We use an HLLC solver, linear reconstruction with the van Leer limiter, second-order Runge–Kutta time integration and a Courant number of 0.3. Viscosity is not included.

**Table S1. Gas domain, discretization and source terms.**

| Item | Setting |
|---|---|
| Domain | r = 0 to 1200 µm, z = 0 to 1500 µm |
| Grid | 188 × 270 cells. Radial spacing is 0.5 µm to 30 µm, 2.5 µm to 150 µm, then growing to 37 µm. Axial spacing is 0.25 µm to 20 µm, 1 µm to 100 µm, then growing to 50 µm |
| Boundaries | symmetry axis, reflecting target face, outflow at the outer and upper sides |
| Start | air at rest, 101 325 Pa, 293.15 K |
| Equation of state and opacity | 81 densities (10⁻⁵ to 10³ kg m⁻³), 160 temperatures (200 K to 2.99 × 10⁵ K), 14 copper mass fractions for N₂, O₂, NO, Cu I to X, N I to V, O I to V, Ar I to IV |
| Absorption at 1064 nm | free-free with ions and with neutrals, photoionization from excited levels |
| Copper source | mass and stagnation enthalpy, including the kinetic energy at the exit. There is no direct momentum source, so pressure gradients accelerate the added vapor |
| Radiation loss | optically thin, lines and continuum (NIST, with Kurucz lines for Cu I to III). A limiter keeps radiation from cooling a cell below 293.15 K and withheld a negligible energy |
| Conduction and diffusion | tabulated conductivity with copper–air diffusion limited by the one-way thermal flux |
| Recondensation | Hertz-Knudsen with coefficient 1 on wall cells without a copper source, at most half of the copper in the cell per step |
| Droplets | 5.45 ng with a radius of 4.54 µm, launched at 344 m/s between 84.7 and 300 ns solver time. They undergo ballistic flight and evaporate by heat transfer from the gas |
| Crater | flat reflecting face with a reflecting ring at the outermost molten radius. Height and width equal the largest area-mean melt depth so far, with a width of at least one cell |

The state tables use log density, log temperature and linear copper mass fraction. The solver interpolates log pressure and log specific internal energy trilinearly and inverts the monotone tabulation at fixed density and composition. Coordinates are limited to table bounds. A lookup at the cold end returns the boundary state without itself resetting conserved energy or copper mass. The 200 K table boundary is distinct from the 293.15 K radiation limiter. Among 11 main exported temperature fields, the largest count below 200.01 K was 845 of 50 760 cells (1.66%) at 159.48 ns. This is an unweighted count in the stored diagnostic, which precedes the final conduction update. It supplies neither a mass fraction nor an emitting fraction. The optical calculation recovers temperature from the exported state.

The active diffusion model includes Coulomb and polarization interactions and a trace limit at zero copper fraction. The earlier and corrected builds used different compilers and runtimes (Table S20). In the defective build the bulk conduction routine read inversion status values (0–3) as temperatures. Wall heat transfer remained active. The compiler and runtime difference has no established error bound.

For the wall law let δ be half the first cell thickness, $T_g$ the first gas temperature, $T_s$ the target temperature and κ the gas conductivity. The no-jump conductance is κ/δ. The jump calculation uses the molecular contribution $\kappa_m$ for N₂, O₂ and NO and conductances

$$
h=\frac{2\alpha}{2-\alpha}\sum_s {3k_B n_s\sqrt{\frac{k_BT_g}{2\pi m_s}}},\qquad
G=\frac{1}{\delta/\kappa_m+1/h}+\frac{\kappa-\kappa_m}{\delta}.
$$

The molecular sum uses number densities $n_s$, masses $m_s$ and first-cell temperature before the wall update. Only those molecules incur the series resistance. The implicit energy update uses G times the updated gas-to-surface temperature difference with an energy limiter. We took the air–copper accommodation coefficients measured by Klett and Irey [@KlettIrey] from Dayton’s chapter in Lafferty’s compilation [@Dayton]. For air on commercial copper, α was 0.698 at 243 K and 0.823 at 77.4 K. We used these values only for sensitivity tests because their applicability to a hot copper–air mixture is uncertain.

**Transport in the gas.** The electron contribution to conductivity uses the electron density $n_e$ and the collision frequencies with ions and neutrals, $\nu_{ei}$ and $\nu_{en}$. Heavy species of mass $m_s$ and collision diameter $d_s$ contribute in proportion to their mole fractions $x_s$,

$$
\kappa_e=\frac{3.16 n_e k_B^2 T}{m_e(\nu_{ei}+\nu_{en})},\qquad
\kappa_h=\sum_s {x_s\frac{75 k_B}{64 d_s^2}\sqrt{\frac{k_B T}{\pi m_s}}}.
$$

The Coulomb logarithm has a lower limit of 2. The copper–air diffusion coefficient combines pairs of copper species $i$ and air species $j$. The mole fractions in this sum are normalized within each group. For total heavy-particle density $n$, mean collision diameter $d_{ij}$ and reduced mass $\mu_{ij}$, the mixture rule and neutral-pair coefficient are

$$
\frac{1}{D}=\sum_{i,j}{\frac{x_i x_j}{D_{ij}}},\qquad
D_{ij}^{\mathrm{hs}}=\frac{3}{8n d_{ij}^2}\sqrt{\frac{k_B T}{2\pi\mu_{ij}}}.
$$

For an ion and a neutral we take the smaller of this coefficient and the polarization coefficient $k_B T/(1.105\mu_{ij} n k_L)$, where $k_L$ is the Langevin rate coefficient. Ion pairs use Coulomb collisions. The diffusive copper mass flux approaches the one-way thermal flux as its magnitude increases. With copper mass fraction $Y$, gas density $\rho$ and mean copper thermal speed $\bar v$, the limiter is

$$
J_F=-\rho D\nabla Y,\qquad J_{\mathrm{max}}=\frac{\rho Y\bar v}{4},\qquad J=\frac{J_F}{1+|J_F|/J_{\mathrm{max}}}.
$$

**Continuum and droplets.** For each ion stage the Kramers–Unsöld continuum absorption coefficient is $K n_e n_i[\exp(h\nu/k_B T)-1]$, where $K$ is the frequency-dependent Kramers coefficient and $n_i$ is ion density. In the integrated radiation loss the ratio of free–bound to free–free power is the ionization energy divided by $k_B T$. Prescribed droplets move ballistically at the measured edge speed. The model takes the jet diameter equal to the mean melt depth and uses the diameter ratio in Table S15. Heat transfer to droplets at the boiling temperature combines free-molecular and continuum resistances in series.

### 1.4 Exchange

The main target interval is 0.00625 ns. The gas requests the surface temperature, absorptivity, vapor state, rapid-release flux and melt size needed for its adaptive steps. The following sequence applies separately to each ring.

1. Initialize the transmission to unity, the pressure to zero and cumulative predicted, received and corrected masses to zero. Predict the first target source using this initial feedback.
2. Integrate the source over overlapping time intervals and annular areas in the gas. Accumulate actual received mass separately for ordinary evaporation and rapid release. Accumulate time integrals of transmission and pre-source wall pressure over completed gas steps.
3. At the next request divide the new integrals by the completed duration. Interpolate the means at ring centers, holding the innermost value toward the axis. Outside the radial support use unit transmission and zero pressure. Map cumulative mass at ring faces by interpolation in squared radius and difference successive face totals. With no completed step, reuse the last intensive values and add no mass.
4. At the common time subtract interpolated cumulative predicted ordinary evaporation and previously applied corrections from cumulative ordinary mass received. Debit this signed difference times $L_v$ divided by ring area at the next target step and accumulate the correction. Advance as needed to answer the request. No iteration or relaxation is applied.
5. On final exchange record the outstanding reconciliation without taking another step.

### 1.5 Camera and image measurements

Chen et al. [@DATA] give intensifier settings of 660 for focusing and 960 for acquisition, a 10 ns gate and a filter near 500 nm. We assume a rectangular 498–522 nm passband and common display response. The calibrated response, frame processing and exact trigger convention are unavailable. Delay denotes the start of the simulated gate at experimental time plus 28 ns on the solver clock.

We estimated each gray level in the published pseudocolor frames by nearest RGB distance to a 256-entry jet palette, averaging tied levels, including the ambiguous region near levels 28–32. A synthetic compression check gave about two levels rms and 1–4% changes in sums. These checks do not restore clipped information. The 400 µm scale bar measured 37.30 ± 0.5 pixels, giving 10.72 ± 0.15 µm per pixel.

The camera line list combines NIST transition rates [@ASD] and observed Kurucz Cu I–III lists (2900–2902, positive wavelengths, archived 6 December 2026) [@KuruczCu]. Matched transitions retain NIST probabilities. Added transitions retain lower and upper energies and statistical weights. The population table supplies ion density divided by partition function, interpolated on the density, temperature and composition grid with dissolved levels removed. We use thermal Doppler profiles and Voigt profiles where Stark widths are supplied. The adopted full widths for Cu I at 510.554, 515.324 and 521.820 nm are 17, 152 and 180 pm at 10²³ electrons m⁻³ [@HFS], scaled with electron density. Their use outside the measurement temperatures is an extrapolation.

With zero incident background we integrate parallel rays from back to front. For a segment of length ℓ, extinction $\chi$ and emissivity $j$, the outgoing intensity is $I_{\mathrm{in}}\exp(-\chi\ell)+\frac{j}{\chi}[1-\exp(-\chi\ell)]$, using $j\ell$ for the added term at zero extinction. The continuum at band center is multiplied by band width. For each line we integrate the excess of the line-plus-continuum result over the continuum alone. A hyperbolic-sine grid about line center uses a scale twice the narrowest relevant half width among cells reaching 10⁻⁶ of peak emission or opacity, transformed step 0.15 and trapezoidal quadrature to the filter edges.

We integrate piecewise-linear radiance over each gate and sample 81 rows by 84 columns. The target lies at the lower edge. The crater rim does not obscure light. We convolve the finite array with a normalized disk of radius 218 µm using zero padding. This represents 500 µm defocus at numerical aperture 0.4, selected using 0, 20 and 30 ns. Shifting the coordinate origin cannot test loss at the frame boundary. Each calculation uses one gain matching the linear sum to the masked experimental sum at 300 ns. Rounding and clipping to 0–255 follow.

For each frame $B$ is the median of the pooled four 6 × 6 corner patches. The noise scale $s$ is the larger of 0.5 and 1.4826 times their median absolute deviation. Open the region $I-B>\max(5,3s)$ with a 3 × 3 square, retain the largest four-connected component and dilate twice with a cross. Sum $I-B$ over this mask for L and use the same weights for centroids and rms widths. Level counts use all pixels before background subtraction. Zero signals are nondetections. Logarithms omit nonpositive pairs without a substitute floor. The common comparison uses the intersection of positive pairs excluding the gain frame.

### 1.6 Instantaneous band power and hot volume

For Fig. 3(d) and Table S9 we recover T from density, pressure and composition in each exported field and sum optically thin band emissivity per steradian times annular cell volume over the whole domain using radial face areas. Lines are selected in band and the continuum is evaluated at band center times the width. For a threshold $T_0$ divide the loss from cells with T ≥ $T_0$ by the total loss between the same fields near 199.5 and 329.5 ns. These fields accompany the 200 and 330 ns gate labels. The hot volumes use the stored temperature diagnostic and cell-center spacings. The instantaneous full-domain power, finite-frame gate-averaged radiance and processed signal differ in more than optical depth.

## 2. Liquid model
The axisymmetric two-phase calculation uses geometric volume-of-fluid advection [@VOF] and surface tension [@Tension] in Basilisk. Table S20 identifies the local implementation.

**Table S2. Liquid domain, material properties and grid controls.**

| Item | Setting |
|---|---|
| Liquid copper | density 8000 kg m⁻³, viscosity 4 × 10⁻³ Pa s, surface tension 1.30 N/m, all constant |
| Gas around the liquid | density 1 kg m⁻³, viscosity 1 × 10⁻⁴ Pa s. This fluid is passive and separate from the plume |
| Domain | 512 × 512 µm in r and z, from 16 µm below the original surface |
| Grid | adaptive with finest cells 0.25 or 0.125 µm. The pool region (r < 30 µm, -14 < z < 4 µm) is always at the finest level |
| Refinement | wavelet tolerance 0.001 for the liquid fraction and 2 m/s for each velocity component |
| Time step | at most 0.1 ns, further limited by the CFL number of 0.5 of the interface scheme and by the capillary limit |
| Outer and upper boundary | ambient pressure, free outflow |

**Drive.** The pressure of the plume run acts on the liquid as a pressure jump at the interface, added to the capillary term. Only pressure above ambient is applied. In interface cells within one cell width of the original surface or below it, it is the wall pressure of the plume run. Higher up the first valid sample of the plume field is taken along the outward normal, in steps of 0.25 µm up to 8 µm, with heights shifted by the melt depth to match the plume grid. Where no valid sample exists the excess pressure is zero.

**Melt history.** Depth and radius of the melt come from the target model of the same plume run and may only grow. The solid is a paraboloid below which the copper is held at rest. The liquid therefore does not solidify in this model.

**One-way.** The liquid returns no mass, momentum, energy or shape to the plume, and it does not evaporate.

The initial surface is flat and the fluids start at rest. The wall pressure, gas field and melt geometry are sampled every 0.25, 2.5 and 0.4 ns, respectively. Wall excess pressure is interpolated linearly in time and radius with endpoint times held, the innermost value held toward the axis and zero outside the radial table. Melt depth $D$ and radius $R$ are interpolated linearly in time with endpoints held. The solid beneath depth $2D[1-(r/R)^2]$ within the pool and beneath the original surface outside the pool is held motionless. For normal sampling the gas coordinate is liquid elevation plus the plume calculation's melt depth. Trilinear interpolation in space and time renormalizes the weights over valid corners. A masked stencil with no valid corner or a point below the gas grid prompts the next sample along the normal. Outside the far boundary the excess is zero.

For Figs. 5–7 tag connected nonsolid regions with liquid fraction above 0.001. The component with the largest volume below the original plane is the pool. Other components are detached. Centroids use component volumes. The geometric top takes the highest nonsolid cell center with fraction above 0.5 regardless of connection or component size. These thresholds allow a centroid above the geometric top.

For an off-axis ring of volume $V$ and major radius $r$, write $a=\sqrt{\frac{V}{2\pi^2 r}}$. For $a<r$ round $V$ divided by the volume of a sphere of radius $1.89a$ to the nearest integer, with a minimum of one. Rescale the sphere radii to conserve $V$. Near-axis pieces become one sphere. Assign random azimuths and combine projected disks on a 0.125 µm raster. For each coverage threshold take the upper edge of the highest qualifying 2.5 µm pixel row including the connected contribution. Report medians over seeds 0–19. Figure 6(c) samples every 10 ns. The late comparison averages 17 such medians per threshold. This projection differs from the illustration in Fig. 7.

Tables S10 and S11 distinguish geometric fits from projected heights. The native rise and late fits in Fig. 6(d) use 317 and 169 samples at 1 ns spacing over 130–446 and 474–642 ns. The matched comparison interpolates geometric heights to 12 rise and four late observations, retaining duplicate markers. Fit a straight line by unweighted least squares in each window. The rms difference uses 17 measured heights over 90–645 ns. The experimental digitization precision is about ±3 ns and ±2 µm. It excludes any uncertainty in identifying the visible edge.

## 3. Limitations and numerical checks

### 3.1 Exchange and liquid grids

Table S3 gives the comparisons with each finer member as reference. At 0.0125 ns two realizations connect separate series. The first two pairs use original droplet inputs. For the original 0.00625 ns calculation the radius derived from the target history was 17.5% smaller than the input. We therefore rebuilt mass and radius once from that calculation and used those same inputs at the three shortest intervals, with and without a wall jump. The original 0.0125/0.00625 ns pair gave differences of 0.09784 in pressure, 0.00377 in transmission, 0.01242 in impulse, 0.05976 in vapor mass and 0.01876 in gas absorption. Those cases were superseded for the principal comparison. The rebuilt 0.00625 ns case was retained before the finer comparison regardless of its outcome.

**Table S3. Differences at 800 ns solver time under exchange refinement.** The reference is the finer member in each pair. The first two pairs use original inputs and the next two use rebuilt inputs. Values were compared before rounding.

**(a) No temperature jump.**

| Difference (limit) | Original 0.05 / 0.025 ns | Original 0.025 / 0.0125 ns | Rebuilt 0.0125 / 0.00625 ns | Rebuilt 0.00625 / 0.003125 ns |
|---|---|---|---|---|
| Wall pressure, relative $L_2$ (0.10) | 0.207, fail | 0.187, fail | 0.099, pass | 0.127, fail |
| Laser transmission, absolute rms (0.05) | 0.008 | 0.007 | 0.004 | 0.004 |
| Ring impulse, area-weighted relative $L_1$ (0.10) | 0.019 | 0.027 | 0.013 | 0.017 |
| Copper vapor (0.10) | 0.093 | 0.120, fail | 0.060 | 0.077 |
| Laser energy absorbed in gas (0.05) | 0.014 | 0.030 | 0.019 | 0.027 |

**(b) Molecular temperature jump with rebuilt droplet inputs.** Light denotes the absolute rms difference in transmission.

| Intervals (ns) | α | Pressure | Light | Impulse | Vapor mass | Gas absorption |
|---|---|---|---|---|---|---|
| 0.0125 / 0.00625 | 0.698 | 0.10203, fail | 0.00389 | 0.01725 | 0.06111 | 0.01957 |
| 0.0125 / 0.00625 | 0.823 | 0.09964, pass | 0.00403 | 0.01686 | 0.06507 | 0.02062 |
| 0.00625 / 0.003125 | 0.698 | 0.12554, fail | 0.00407 | 0.01830 | 0.07605 | 0.02697 |
| 0.00625 / 0.003125 | 0.823 | 0.12684, fail | 0.00406 | 0.01840 | 0.07442 | 0.02653 |

The recorded within-solver balances meet the 1% limits. Table S4 reports the separate transfer mismatch. The last pressure comparison fails for each wall condition.

The original 0.025/0.0125 ns pair failed both the pressure and transferred-mass limits. The rebuilt 0.0125/0.00625 ns pair passed with little margin. In the last no-jump pair 76% of the squared pressure difference lies within 3 µm of the axis and 84% occurs between 72 and 172 ns experimental time. The subsets overlap. A 10 ns running mean still gives 0.117. Pressure weights each ring equally. Impulse integrates in time and weights by area. Halving the last interval increased exchanges with fresh data from 47 955 to 61 074 while gas steps changed from 92 240 to 93 112. The test varies the exchange schedule under adaptive gas stepping. It establishes neither a joint time limit nor gas-grid independence.

- **Phase explosion.** The mass from phase explosion rises with every refinement (0.95 to 1.44 ng over five intervals). The finer three use rebuilt droplet inputs. The stop acts on the returned mean pressure. In the main run 66% of the phase-explosion mass entered while the pressure in the receiving cell at that instant was at or above the saturation pressure at the locally interpolated ejecta temperature. This diagnostic differs from the fixed upper-pressure stop of the target. The 66% is not an estimate of the mass that an instantaneous veto would reject.
- **Late brightness.** Between the two finest intervals the summed radiance before defocus and gain differs by at most 18% up to 630 ns (at 330 ns) and by 29% at 730 ns, and the 8-bit camera signal by 24% at 730 ns.

The original close check for the finest no-jump case failed after the target process timed out. Replaying its exchange journal reproduced every recorded reply and recovered the missing target outputs used in the interval comparison, Table S4 and liquid forcing. The plume fields and images come from the original gas calculation.

- **Spatter height.** Refining the liquid grid from 0.25 to 0.125 µm changes the height measures by 13 to 34%. Grid convergence is not shown. As of 26 December both runs with 0.0625 µm cells are incomplete and are not used. In each, several hundred implicit viscosity solves stopped at the limit of 100 iterations without meeting the tolerance of 0.001. The effect on the heights is unknown. The complete runs with 0.25 and 0.125 µm cells gave no such warning.

<!-- Status to be updated on 28 December, 10:00. -->

### 3.2 Physical approximations and energy audit

Each solver balances its recorded terms on its own reference. The final residuals below 0.002% concern the laser, gas energy and gas copper ledgers in the 14 conducting cases. They cannot test the cost of transferring copper between solvers.

Take solid copper at the initial temperature as reference. The converted energy for transferred mass M is ${E}^{\mathrm{g}} - sM$, where $E^{\mathrm{g}}$ is the native gas energy and $s = 5RT_b/2 - L_v - H_l(T_b) = -5.18976$ MJ kg⁻¹. Liquid enthalpy $H_l(T_b)$ is 1.38710 MJ kg⁻¹. For rapid release the gas receives 12.412 µJ on this reference and the target loses 2.166 µJ, including 0.940 µJ of exit kinetic energy on each side. The difference comprises 5.022 µJ of liquid enthalpy left on the fixed mesh and 5.224 µJ from incompatible vaporization costs. Ordinary evaporation adds 0.994 µJ. The total surplus of 11.240 µJ equals 36.7% of the target laser integral and 2.86% of incident energy. In the finest case 11.2 µJ is the rapid-release contribution alone.

Of 64.938 µJ conducted to the wall, 40.812 µJ crosses the represented rings and 24.126 µJ falls outside. The separate recondensation term uses boiling liquid as reference. Neither heat is returned. The target integral of laser absorption is 30.631 µJ, about 0.150 µJ above the gas-side quadrature used in Fig. 4. The net gas energy carried by copper on the native reference is 3.011 µJ. These terms differ from the common-reference surplus.

**Short interface trial.** A separate scheme returned heat, removed enthalpy with receding material and changed the energy cost of vapor transfer. It was tested to 60 ns solver time. At 0.05 ns the lag residual was 0.0132 of absorbed energy against a limit of 0.01. The 0.05/0.025 ns pair failed pressure, target absorption and recession with differences of 0.109, 0.061 and 0.260. The 0.025/0.0125 ns pair gave 0.109, 0.060, 0.079 and 0.160 for pressure, gas absorption, target absorption and recession against 0.10, 0.05, 0.05 and 0.10. At 0.0125 ns the failed scheme increased gas absorption by 25%, decreased target absorption by 7% and increased radius from 135 to 147 µm relative to the original scheme. These changes cannot isolate heat return or predict the late shock.

- **Target geometry.** The target omits lateral conduction and surface recession. The gas sees a flat face with a raised ring.
- **Radiation** leaves the gas without reabsorption, while the camera images include self-absorption.
- **Gas conductivity.** Reactive transport contributes to equilibrium air conductivity [@Air]. Its magnitude and effect on fading in this transient mixture are unknown.
- **Local thermodynamic equilibrium** is assumed in the gas. The property table ends at 200 K. Expanding copper-rich gas reaches this limit, so the lowest temperatures are uncertain. The model excludes condensation in the gas.
- **Material data.** Both alternative copper data sets preserve the late shock criterion and the three specified budget inequalities. Most energy measures change by more than 5%. The largest copper change is 28.4% in final gas copper in the low-absorption repeat. The critical temperature is uncertain (published estimates from 5100 to 8900 K [@Scale], 7800 K used). It sets both bounds of the surface temperature limit and enters the latent heat. Its effect was not tested. The electron-atom cross-sections are order-of-magnitude values.
- **Prescribed droplets.** The main gas calculation uses 5.45 ng with an initial radius of 4.54 µm, launched at 344 m/s, a speed taken from the experiment [@DATA]. The liquid model gives 10.3 and 10.9 ng of detached liquid for the two plume runs, about twice as much. In the main run 0.13% of the prescribed mass evaporates by 800 ns solver time, which takes 0.032 µJ of latent heat. With twice the mass, the same radius and unchanged gas this would be about 0.065 µJ, which suggests a small part in the overall energy budget. The effect on local gas conditions was not tested. The real droplet size is unknown. Drag and light scattering are not included.
- **Liquid model.** The ejected liquid neither evaporates nor solidifies and does not act on the gas. The calculations therefore cannot test whether evaporation or feedback from the liquid causes the plateau in the measured height.
- **Axial symmetry.** Detached liquid off the axis is a ring. Break-up around the axis is not computed. The three-dimensional crown is an illustration.

**Table S4. Energy at the interface between target and plume, 800 ns solver time (µJ).** Surplus is the energy supplied to the gas less the energy charged to the target on a common reference. Parentheses give percentages of the target laser integral.

| Case | Exchange interval | Rapid release | Ordinary evaporation | Wall heat | Condensation heat |
|---|---|---|---|---|---|
| Original inputs | 0.05 ns | 6.9 (25%) | 0.9 (3%) | 71.4 | 5.4 |
| Original inputs | 0.025 ns | 8.1 (28%) | 0.9 (3%) | 68.2 | 5.1 |
| Rebuilt inputs | 0.0125 ns | 9.5 (32%) | 1.0 (3%) | 68.6 | 5.2 |
| Main | 0.00625 ns | 10.2 (33%) | 1.0 (3%) | 64.9 | 4.7 |
| Finer exchange | 0.003125 ns | 11.2 (35%) | 1.1 (3%) | 62.2 | 4.5 |
| Tabulated copper data | 0.00625 ns | 12.1 (36%) | 1.1 (3%) | 68.2 | 5.4 |
| Low absorption | 0.00625 ns | 8.0 (31%) | 0.7 (3%) | 64.1 | 4.5 |

Percentages use the target's own laser integral. Rapid release and ordinary evaporation are surpluses. The last two columns give heat lost by the gas that the target did not receive. All times in this table run from solver startup.

### 3.3 Timing, front selection and image limitations

We use experimental delay = solver time − 28 ns. The earlier calibration record cites 23 markers from Chen et al. [@DATA]. The last two at 839.7 and 936.7 ns exceed both earlier tracks ending at solver time 800 ns. Their original endpoint treatment is undocumented. On the 21 covered observations each earlier track has an integer-nanosecond minimum at 28 ns for equal weights in log radius. We kept this offset. No current case was refitted. The comparison interpolates linearly in time without extrapolation and retains both 25.2 ns markers. The 150 ns split lies in a sampling gap and describes timing sensitivity. Approximate reading precision of ±1.2 ns and ±2 µm excludes trigger, shot and front-selection uncertainty.

The scored front uses the outermost center above 1.2 times the median pressure in the far 5 × 5 corner of the first-quadrant domain, searching along the first radial column. For Tables S7 and S8 we use all 321 pressure fields from 0 to 800 ns solver time. At each time select the outermost qualifying cell even for disconnected regions. If no cell qualifies the position is missing. A subcell crossing additionally requires a bracket with the next outward center and uses linear interpolation in pressure. Interpolate in time only after locating the front in space. Both methods give positions at all 21 markers for each pressure ratio. At 2.0 only the near-wall cell qualifies in both bracketing fields at 756.1 ns. The positions of 0.125 and 0.178 µm are retained in the respective scores and do not represent the outer front. The 1.2 center method reproduces the archived track to within 10⁻⁷ µm. The separate display front in Fig. 2 uses the initial ambient pressure.

The measured time series gives relative brightness only. At 80 ns shifting the gate by ±5 ns, changing blur or setting gain at 200 ns in separate checks leaves a large high-level count. The latter choice gives 678 pixels against 29 measured at 80 ns and removes the flags at 200 ns. Two alternative spectral bands gave 750 and 1638 at 80 ns in instantaneous tests. All comparisons in the main series retain the original settings. The images cannot distinguish a plasma error from an error in spectral transfer or display response.
