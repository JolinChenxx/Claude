# Supplementary methods and limitations

## 1. Target, plume, exchange and camera

### 1.1 Laser

We assume normal incidence and a Gaussian pulse of nominal energy 400 µJ at 1064 nm, 60 ns full width at half maximum and 22 µm 1/e² diameter. Supplementary Table 1 of Chen et al. [@DATA] gives a duration without a width convention and labels 22 µm as a radius. With nominal energy divided by π times the squared radius, a radius of 11 µm gives 105.2 J cm⁻² and 22 µm gives 26.3 J cm⁻². We chose the former to reproduce the quoted 105 J cm⁻². The on-axis Gaussian fluence is twice this nominal fluence. Solver time starts at 10% of peak on the rising edge. The peak is at 54.7 ns. Optical shares use the 393.6 µJ integrated by the plume solver from startup. Light travels without refraction along axial columns. Unabsorbed light at the target traverses the plume again.

### 1.2 Target

The 24 radial nodes extend from the axis to 27.5 µm. Faces halfway between nodes and a final half spacing give an outer integration boundary at 28.098 µm. Each ring has area π times the difference of squared face radii. The independent depth columns start at 293.15 K and contain 163 cells, starting at 10 nm and growing by 3% per cell to a total depth of 40.9 µm. The back face is insulated. There is no lateral conduction or recession in the main model.

Both phases in the target have density 8960 kg m⁻³. The separate liquid model uses 8000 kg m⁻³. Three implicit sweeps use harmonic face conductivities and add $L_m/(2\,\mathrm{K})$ to the specific heat within 1 K of melting, where $L_m$ is the heat of fusion. We add the last sweep’s energy increment to stored enthalpy. Inverting the trapezoidal integral of specific heat with a sharp fusion jump returns the melting temperature throughout that jump.

For laser angular frequency $\omega=2\pi c/\lambda$, plasma frequency $\omega_p$ with $\omega_p^2=n_e e^2/(\varepsilon_0 m_e)$ and resistivity $\rho_e$, the Drude collision frequency, permittivity and absorptivity are

$$
\nu_D=\varepsilon_0\omega_p^2\rho_e,\qquad
\varepsilon=1-\frac{\omega_p^2}{\omega^2+i\omega\nu_D},\qquad
A_D=1-\left|\frac{\sqrt{\varepsilon}-1}{\sqrt{\varepsilon}+1}\right|^2.
$$

Here $n_e$ is the metal conduction electron density. For absorption and evaporation, $T_s$ is the lesser of the computed surface temperature and the release limit below. We add $A_D(T_s)-A_D(293\,\mathrm{K})$ to the adopted room-temperature absorptivity. Resistivity is piecewise linear with the last slope extended beyond 2000 K.

For copper-specific gas constant R, normal boiling temperature $T_b$, reference pressure $p_0$ and boiling latent heat $L_v$, the saturation law is

$$
p_\star(T)=p_0\exp[\frac{L_v}{R}\left(\frac{1}{T_b}-\frac{1}{T}\right)],\qquad
\rho_\star(T)=\frac{p_\star(T)}{RT}.
$$

The target predicts ordinary evaporation at $x=\bar p/p_\star(T_s)$ using the returned mean pressure $\bar p$. The exit Mach number M equals one for $x\le p_v(1)/p_\star$ and zero for $x\ge1$. Otherwise 60 bisections solve the Knight relation $p_v(M)/p_\star=x$ for exit pressure $p_v$ and heat-capacity ratio 5/3 [@Vap] [@RCode]. The gas receives a sonic reference state (Sec. 1.4). Recondensation is a separate sink.

For rapid release the target clips $\bar p$ to the saturation pressures at 0.9 $T_c$ and 0.999 $T_c$ before inverting the saturation law. This gives a limit $T_l$ from 7020 to 7792.2 K for the adopted $T_c$ = 7800 K. The excess power density $q_{\mathrm{ex}}$ is the positive part of the volumetric surface enthalpy above its value at $T_l$, multiplied by surface cell thickness and divided by the target step. At $T_l$ solve for the nonnegative mass flux $J$,

$$
J\left[L^W+\frac{1}{2}\left(\frac{J}{\rho_\star}\right)^2\right]=q_{\mathrm{ex}},\qquad
L^W=L_v\left(\frac{T_c-T_l}{T_c-T_b}\right)^{0.38}.
$$

Limit $J$ to $\rho_\star\sqrt{\frac{5RT_l}{3}}$ and set $J$ to zero at or above $p_\star$(0.999 $T_c$) within a relative tolerance of 10⁻¹². The exit speed is $J/\rho_\star$. Only latent and exit kinetic energy used by this flux are removed. Any unused enthalpy stays in the surface cell. The receiving gas accepts this source and records local pressure exceedances for diagnosis.

### 1.3 Plume
Table S1 describes the plume grid and sources. We assume local thermodynamic equilibrium for copper and air. We solve the inviscid equations with an HLLC solver, linear reconstruction, the van Leer limiter, second-order Runge–Kutta integration and a Courant number of 0.3 (Table S20).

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

A program defect supplied inversion status codes (0–3) as temperatures, suppressing bulk conduction in the earlier prescribed-source calculation. Wall heat exchange remained active. Compiler and runtime also changed (Table S20). Their effect is unquantified.

For first-cell temperature $T_g$, half thickness δ and total gas conductivity κ, the no-jump wall conductance is κ/δ. With accommodation coefficient α the molecular conductance $h_{\mathrm{mol}}$ and total conductance G are

$$
h_{\mathrm{mol}}=\frac{2\alpha}{2-\alpha}\sum_s {3k_B n_s\sqrt{\frac{k_BT_g}{2\pi m_s}}},\qquad
G=\frac{1}{\delta/\kappa_m+1/h_{\mathrm{mol}}}+\frac{\kappa-\kappa_m}{\delta}.
$$

The sum uses the number densities $n_s$ and masses $m_s$ of N₂, O₂ and NO before the wall update. Only N₂ and O₂ contribute to $\kappa_m$ (see below). The implicit update multiplies G by the updated gas-to-surface temperature difference and limits the energy transfer. We took the measurements of Klett and Irey [@KlettIrey] from Dayton [@Dayton]. For air on commercial copper, α was 0.698 at 243 K and 0.823 at 77.4 K. We use these values only to test sensitivity in the hot mixture.

**Transport in the gas.** The electron contribution to conductivity uses the electron density $n_e$ and the collision frequencies with ions and neutrals, $\nu_{ei}$ and $\nu_{en}$. Heavy species of mass $m_s$ and collision diameter $d_s$ contribute in proportion to their mole fractions $x_s$,

$$
\kappa_e=\frac{3.16 n_e k_B^2 T}{m_e(\nu_{ei}+\nu_{en})},\qquad
\kappa_h=\sum_s {x_s\frac{75 k_B}{64 d_s^2}\sqrt{\frac{k_B T}{\pi m_s}}}.
$$

The Coulomb logarithm is at least 2. For copper species $i$ and air species $j$, $x_i$ and $x_j$ are normalized within each group. With heavy-particle density $n$, mean collision diameter $d_{ij}$ and reduced mass $\mu_{ij}$, the mixture and neutral-pair coefficients are

$$
\frac{1}{D}=\sum_{i,j}{\frac{x_i x_j}{D_{ij}}},\qquad
D_{ij}^{\mathrm{hs}}=\frac{3}{8n d_{ij}^2}\sqrt{\frac{k_B T}{2\pi\mu_{ij}}}.
$$

For ion–neutral pairs we use the smaller of the neutral value and $k_BT/(1.105\mu_{ij}n k_L)$ with Langevin rate $k_L$. Ion pairs use Coulomb collisions. At zero copper mass fraction Y we tabulate D at $Y=10^{-6}$. At each face we evaluate $\rho D$ at the arithmetic mean of the adjacent primitive states. The mass fraction difference is taken over center spacing $\Delta n$ along the face normal. The donor cell $u$ has the larger Y, bounded between zero and one for the limit. The physical normal flux is

$$
J_F=-(\rho D)_{\mathrm{face}}\frac{\Delta Y}{\Delta n},\qquad J_{\max}=\frac{\rho_u Y_u}{4}\sqrt{\frac{8k_BT_u}{\pi m_{\mathrm{Cu}}}},\qquad J_n=\frac{J_F}{1+|J_F|/J_{\max}}.
$$

If the donor contains no copper, the flux is zero. The associated energy flux is $(h_{\mathrm{Cu}}-h_{\mathrm{air}})J_n$, using the specific enthalpy difference.

**Nitric oxide.** The input reader interpreted the species name NO as a Boolean value. The sums for heavy-particle conductivity and copper–air diffusion therefore exclude NO, as do their normalization factors and the number density $n$. Equilibrium, electron–neutral collisions and wall accommodation retain NO. At 12 sampled nodes the archived total conductivity and diffusion coefficient matched the values calculated without NO.

We restored the two NO entries in a separate property calculation at $Y=0,10^{-6},0.1,0.5,0.9$, 21 logarithmically spaced densities from 0.001 to 100 kg m⁻³ and 300–12 000 K in 100 K steps, refined to 25 K from 1500 to 5000 K. The largest absolute relative changes on this grid were decreases at 100 kg m⁻³. In air, heavy-particle conductivity fell by 2.36% at 9300 K and total conductivity by 2.25% at 8600 K. Diffusion fell by 14.81% at 6100 K for trace copper, including the zero-fraction entry. Percentages are relative to the calculation without NO. The effect on plume evolution remains untested.

**Continuum and droplets.** For each ion stage the Kramers–Unsöld continuum absorption coefficient is $K n_e n_i[\exp(h\nu/k_B T)-1]$, with frequency-dependent coefficient $K$, ion density $n_i$, Planck constant $h$ and optical frequency $\nu$. The integrated free–bound to free–free loss ratio is the ionization energy divided by $k_B T$.

The prescribed droplet mass is $M_d=\max(\eta E\rho_s-M_v,0)$ for removal volume per energy $\eta$, nominal energy $E=400$ µJ, solid density $\rho_s$ and total vapor release $M_v$ from the preceding target solution. The initial radius is 0.945 times the area-weighted mean maximum melt depth over molten rings (Table S15). We launch ballistic parcels at a constant mass rate from 84.7 to 300 ns solver time in 1 ns bins. Only cells with $Y>0.5$ in each parcel’s axial row heat the droplets. Free-molecular and continuum resistances act in series at the boiling temperature.

### 1.4 Exchange

The gas requests surface temperature, absorptivity, sonic vapor state, rapid release and melt geometry as needed. The main target interval is 0.00625 ns. For each ring we use the following steps.

1. Start with full transmission, zero pressure and zero cumulative masses. Predict the first source.
2. At each gas step reconstruct saturation from the interpolated sonic state. Solve the Knight relation again at the receiving cell’s local pressure before injection. The ordinary mass flux is $\rho_v M\sqrt{5RT_v/3}$ with exit density $\rho_v$ and temperature $T_v$. For rapid release integrate mass and energy over overlapping times and annuli, distribute them over exposed area and cap the mass at the receiving sonic capacity. Scale energy by the fraction admitted. Record local pressure exceedances without blocking release. Accumulate the two received masses separately.
3. Average transmission and pre-injection pressure over completed gas steps. Interpolate at ring centers with the innermost value extended to the axis, full transmission and zero pressure outside the support. Interpolate cumulative masses in squared radius at ring faces and difference adjacent totals. With no new step retain the previous means and add no mass.
4. From cumulative ordinary mass received subtract the target prediction interpolated to the same time and all earlier corrections. Debit this signed mass times $L_v$ per ring area at the next target step. Advance without iteration or relaxation.
5. Record any outstanding correction at the final exchange without taking another step.

### 1.5 Camera and image measurements

Chen et al. [@DATA] give intensifier settings of 660 for focusing and 960 for acquisition, a 10 ns gate and a filter near 500 nm. We assume a rectangular 498–522 nm passband and common display response. The calibrated response, frame processing and exact trigger convention are unavailable. Delay denotes the start of the simulated gate at experimental time plus 28 ns on the solver clock.

We estimated each gray level in the published pseudocolor frames by nearest RGB distance to a 256-entry jet palette, averaging tied levels, including the ambiguous region near levels 28–32. A synthetic compression check gave about two levels rms and 1–4% changes in sums. These checks do not restore clipped information. The 400 µm scale bar measured 37.30 ± 0.5 pixels, giving 10.72 ± 0.15 µm per pixel.

We combine NIST rates [@ASD] with observed positive-wavelength Cu I–III lines from Kurucz (lists 2900–2902, archived 6 December 2026) [@KuruczCu]. NIST rates take precedence for matches. Additional lines retain both level energies and statistical weights. We interpolate ion densities divided by partition functions on the property grid and exclude dissolved levels. The profiles are Doppler broadened, with Voigt profiles for the Stark widths in Table S19 [@HFS], scaled linearly with electron density. We match only neutral copper within 5 pm. An earlier 50 pm rule without a species restriction gave identical results to eight digits in three tests. Only neutral copper lines had nonzero Stark widths in the snapshot checked.

We trace parallel rays at pixel centers through complete radial shells inside 700 µm (last edge 686.9 µm). In each axial row we sum each line’s optically thin contribution over distinct absolute ray offsets. We keep lines accounting for at least 10⁻⁴ of the row’s total thin line emission. With zero background we integrate from back to front. Over length ℓ with extinction $\chi$ and emissivity $j$, the outgoing intensity is $I_{\mathrm{in}}\exp(-\chi\ell)+\frac{j}{\chi}[1-\exp(-\chi\ell)]$, adding $j\ell$ at zero extinction.

We multiply the central continuum by the bandwidth and add each retained line’s excess over the continuum separately, neglecting line overlap. We use the thin approximation only if the optical-depth bound is below 10⁻⁸ and both band edges lie more than 1000 maximum half widths from line center. Otherwise we integrate to the band edges by trapezoidal quadrature on a hyperbolic-sine grid with transformed step at most 0.15. The scale is twice the smallest half width among cells reaching 10⁻⁶ of the row maximum in line emissivity or integrated line opacity. Axial overlap weights map emergent intensities to pixel rows.

We integrate piecewise-linear radiance over each gate and sample 81 rows by 84 columns. The target lies at the lower edge. The crater rim does not obscure light. We convolve the finite array with a normalized disk of radius 218 µm using zero padding. This represents 500 µm defocus at numerical aperture 0.4, selected using 0, 20 and 30 ns. Shifting the coordinate origin cannot test loss at the frame boundary. Each calculation uses one gain matching the linear sum to the masked experimental sum at 300 ns. Rounding and clipping to 0–255 follow.

For each frame $B$ is the median of the pooled four 6 × 6 corner patches. The noise scale $s_B$ is the larger of 0.5 and 1.4826 times their median absolute deviation. Open the region $I-B>\max(5,3s_B)$ with a 3 × 3 square, retain the largest four-connected component and dilate twice with a cross. Sum $I-B$ over this mask for L and use the same weights for centroids and rms widths. Level counts use all pixels before background subtraction. Zero signals are nondetections. Logarithms omit nonpositive pairs without a substitute floor. The common comparison uses the intersection of positive pairs excluding the gain frame.

### 1.6 Instantaneous band power and hot volume

For Fig. 3(d) and Table S9 we recover T from density, pressure and composition in each exported field and sum optically thin band emissivity per steradian times annular cell volume over the whole domain using radial face areas. Lines are selected in band and the continuum is evaluated at band center times the width. For a threshold $T_0$ divide the loss from cells with T ≥ $T_0$ by the total loss between the same fields near 199.5 and 329.5 ns. These fields accompany the 200 and 330 ns gate labels. The hot volumes use the stored temperature diagnostic and cell-center spacings. The instantaneous full-domain power, finite-frame gate-averaged radiance and processed signal differ in more than optical depth.

## 2. Liquid model
Table S2 gives the liquid grid and properties. We use axisymmetric geometric volume-of-fluid advection [@VOF] and surface tension [@Tension] (Table S20).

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

**Melt history.** The target supplies nondecreasing melt depth and radius. The liquid cannot solidify.

**One-way.** The liquid returns no mass, momentum, energy or shape to the plume, and it does not evaporate.

The initial surface is flat and the fluids start at rest. The wall pressure, gas field and melt geometry are sampled every 0.25, 2.5 and 0.4 ns, respectively. Wall excess pressure is interpolated linearly in time and radius with endpoint times held, the innermost value held toward the axis and zero outside the radial table. Melt depth $D$ and radius $R$ are interpolated linearly in time with endpoints held. The solid beneath depth $2D[1-(r/R)^2]$ within the pool and beneath the original surface outside the pool is held motionless. For normal sampling the gas coordinate is liquid elevation plus the plume calculation's melt depth. Trilinear interpolation in space and time renormalizes the weights over valid corners. A masked stencil with no valid corner or a point below the gas grid prompts the next sample along the normal. Outside the far boundary the excess is zero.

For Figs. 5–7 tag connected nonsolid regions with liquid fraction above 0.001. The component with the largest volume below the original plane is the pool. Other components are detached. Centroids use component volumes. The geometric top takes the highest nonsolid cell center with fraction above 0.5 regardless of connection or component size. These thresholds allow a centroid above the geometric top.

For a ring of volume $V$ and major radius $r$, let $a=\sqrt{V/(2\pi^2r)}$. For $a<r$ divide $V$ by the volume of a sphere of radius $1.89a$, round to the nearest integer (minimum one) and rescale radii to conserve $V$. Near-axis pieces become single spheres. Project the spheres at random azimuths and rasterize the union of their disks at 0.125 µm. Separately, clip interface segments at the connected height and count occupied vertical intervals at 1/64 µm spacing. For each coverage threshold take the higher qualifying 2.5 µm row edge from the two constructions, then the median over 20 realizations. Figure 6(c) samples every 10 ns. The late average uses 17 medians per threshold. Figure 7 uses a separate display construction.

Tables S10 and S11 distinguish geometric fits from projected heights. The native rise and late fits in Fig. 6(d) use 317 and 169 samples at 1 ns spacing over 130–446 and 474–642 ns. The matched comparison interpolates geometric heights to 12 rise and four late observations, retaining duplicate markers. Fit a straight line by unweighted least squares in each window. The rms difference uses 17 measured heights over 90–645 ns. The experimental digitization precision is about ±3 ns and ±2 µm. It excludes any uncertainty in identifying the visible edge.

## 3. Limitations and numerical checks

### 3.1 Exchange and liquid grids

Table S3 compares histories on target rings in 0.5 ns bins, with the finer case as reference. We use the unweighted relative $L_2$ norm for gas pressure and the absolute rms weighted by ring area and bin duration for transmission. For impulse, integrate pressure in time before taking the area-weighted relative $L_1$ norm. Vapor mass is cumulative ordinary plus rapid release before recondensation, excluding droplets. We report the larger relative difference from the target and gas records. Gas absorption uses the relative difference of final integrals.

At 0.05 ns the original droplet inputs (5.435 ng and 5.502 µm) differed from the target-derived values by 8.2% and 24.4% of the inputs, exceeding the 5% limit. One repeat with 5.879 ng and 4.158 µm reduced these discrepancies to 0.0542% and 0.000052%. Tables I and S3–S5 retain the original case to match the inputs at 0.025 ns. The repeat lies outside the 14 cases.

Separately, the original 0.00625 ns case gave a radius 17.5% below its input. We rebuilt both inputs once for all three shortest intervals and wall conditions. The superseded original 0.0125/0.00625 ns pair gave 0.09784, 0.00377, 0.01242, 0.05976 and 0.01876 in the row order of Table S3(a). We retained the rebuilt 0.00625 ns case before the finer comparison.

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

The original 0.025/0.0125 ns pair failed the pressure and vapor mass tests. The rebuilt 0.0125/0.00625 ns no-jump pair met all five numerical limits. For the finest no-jump pair, 76% of the binned squared pressure difference lies within 3 µm of the axis and 84% occurs at 72–172 ns experimental delay. These subsets overlap. A separate 10 ns running mean of the lagged pressure used by the target gives 0.117. Halving the last interval increased exchanges with fresh data from 47 955 to 61 074 and gas steps from 92 240 to 93 112. This test establishes neither a joint time limit nor gas-grid independence.

- **Phase explosion.** The mass from phase explosion rises with every refinement (0.95 to 1.44 ng over five intervals). The finer three use rebuilt droplet inputs. The stop acts on the returned mean pressure. In the main run 66% of the phase-explosion mass entered while the pressure in the receiving cell at that instant was at or above the saturation pressure at the locally interpolated ejecta temperature. This diagnostic differs from the fixed upper-pressure stop of the target. The 66% is not an estimate of the mass that an instantaneous veto would reject.
- **Late brightness.** Relative to the finer no-jump case, the main summed radiance before defocus and gain differs by up to 18.24% through 630 ns (at 330 ns). At 730 and 740 ns the excess reaches 28.6% and 31.5% before processing and 23.8% and 28.2% after processing.

At 0.003125 ns all three target processes were terminated at the 600 s wall-clock limit. Their exit checks remain failed. Replaying the recorded exchanges recovered the target outputs for the comparisons, budgets and finer liquid forcing. The plume fields and images come from the original gas calculations.

- **Spatter height.** Refining the liquid grid from 0.25 to 0.125 µm changes the height measures by 13 to 34%. Grid convergence is not shown. Two runs with 0.0625 µm cells were interrupted at 340 and 331 ns of 800 ns (solver time) and are not used. In them, 939 and 1,104 implicit viscosity solves stopped at the limit of 100 iterations without meeting the tolerance of 0.001. The effect on the heights is unknown. The complete runs with 0.25 and 0.125 µm cells gave no such warning.

<!-- Status to be updated on 28 December, 10:00. -->

### 3.2 Physical approximations and energy audit

Each solver balances its recorded terms on its own reference. The final residuals below 0.002% concern the laser, gas energy and gas copper ledgers in the 14 conducting cases. They cannot test the cost of transferring copper between solvers.

With solid copper at the initial temperature as reference, the energy for transferred mass M is $E^{\mathrm{g}}-s_E M$, where $E^{\mathrm{g}}$ is the native gas energy. Each case uses its own liquid enthalpy at boiling in $s_E=5RT_b/2-L_v-H_l(T_b)$. The shift is −5.24018 MJ kg⁻¹ for tabulated copper and −5.18976 MJ kg⁻¹ for the other cases in Table S4. In the main case $H_l(T_b)$ is 1.38710 MJ kg⁻¹. For rapid release the gas receives 12.412 µJ on this reference and the target loses 2.166 µJ, including 0.940 µJ of exit kinetic energy on each side. The difference comprises 5.022 µJ of liquid enthalpy left on the fixed mesh and 5.224 µJ from incompatible vaporization costs. Ordinary evaporation adds 0.994 µJ. The total surplus of 11.240 µJ equals 36.7% of the target laser integral and 2.86% of incident energy. In the finest case 11.2 µJ is the rapid-release contribution alone.

Of 64.938 µJ conducted to the wall, 40.812 µJ crosses the represented rings and 24.126 µJ falls outside. Condensation heat is the positive native energy removed minus condensed mass times $5RT_b/2-L_v$, relative to boiling liquid. Neither heat is returned. The target integral of laser absorption is 30.631 µJ, about 0.150 µJ above the gas-side quadrature used in Fig. 4. The net gas energy carried by copper on the native reference is 3.011 µJ. These terms differ from the common-reference surplus.

**Short interface trial.** A separate scheme returned heat, removed enthalpy with receding material and changed the energy cost of vapor transfer. It was tested to 60 ns solver time. At 0.05 ns the lag residual was 0.0132 of absorbed energy against a limit of 0.01. The 0.05/0.025 ns pair failed pressure, target absorption and recession with differences of 0.109, 0.061 and 0.260. The 0.025/0.0125 ns pair gave 0.109, 0.060, 0.079 and 0.160 for pressure, gas absorption, target absorption and recession against 0.10, 0.05, 0.05 and 0.10. At 0.0125 ns the failed scheme increased gas absorption by 25%, decreased target absorption by 7% and increased radius from 135 to 147 µm relative to the original scheme. These changes cannot isolate heat return or predict the late shock.

- **Target geometry.** The target omits lateral conduction and surface recession. The gas sees a flat face with a raised ring.
- **Radiation** leaves the gas without reabsorption, while the camera images include self-absorption.
- **Gas conductivity.** Reactive transport contributes to equilibrium air conductivity [@Air]. Its magnitude and effect on fading in this transient mixture are unknown.
- **Local thermodynamic equilibrium** is assumed in the gas. The property table ends at 200 K. Expanding copper-rich gas reaches this limit, so the lowest temperatures are uncertain. The model excludes condensation in the gas.
- **Material data.** Both alternative copper data sets preserve the late shock criterion and the three specified budget inequalities. Most energy measures change by more than 5%. The largest copper change is 28.4% in final gas copper in the low-absorption repeat. The critical temperature is uncertain (published estimates from 5100 to 8900 K [@Scale], 7800 K used). It sets both bounds of the surface temperature limit and enters the latent heat. Its effect was not tested. The electron-atom cross-sections are order-of-magnitude values.
- **Prescribed droplets.** The main gas calculation uses 5.45 ng with an initial radius of 4.54 µm, launched at 344 m/s, a speed taken from the experiment [@DATA]. The liquid model gives 10.3 and 10.9 ng of detached liquid for the two plume runs, about twice as much. In the main run 0.13% of the prescribed mass evaporates by 800 ns solver time, which costs 0.032 µJ in latent heat alone. The vapor also carries energy into the gas. With twice the mass, the same radius and unchanged gas this would be about 0.065 µJ, which suggests a small part in the overall energy budget. The effect on local gas conditions was not tested. The real droplet size is unknown. Drag and light scattering are not included.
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
