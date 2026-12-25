# PREREG_v0 — pre-registration of the v0 quick baseline (non-frozen, PLAN v3 §1.8)

Status: **committed before any model–experiment comparison of the v0 batch (T011).** Git timestamp is the evidence.
v0 is a *non-frozen quick baseline*; its results are all reported, and the v1 upgrade list below is fixed now.

## 1. Model (as implemented at the commit of this file)
- Gas: PLUTO 4.4-patch4 core unmodified (HLLC, linear reconstruction, van Leer limiter, RK2, CFL 0.3), 2D axisymmetric r–z,
  Euler + Cu mass-fraction tracer. Replaced upstream files: only those in `pluto/overrides/` (with diffs).
- EOS: LTE Cu–air tables (`src/lipsim/eos/mixture.py`): Cu I–V, N/O I–IV, Ar I–III levels from NIST (T007), N2/O2/NO RRHO,
  Debye–Hückel IP lowering with the screening length bounded below by the ion-sphere radius. Tables `configs/tables/v0.yaml`.
- Laser: Gaussian pulse (FWHM 60 ns, t0 at 10% of peak), Gaussian beam, 1/e² diameter 22 / 31 µm, energy 0.4 / 0.32 mJ,
  collimated column marching with inverse bremsstrahlung (e–i Kramers–Unsöld ff+bf, e–n Drude) + specular return of
  the part not absorbed by the target (1 − A(T_s)).
- Target: 1D conduction per ring with enthalpy correction, A(T) from RT optical constants + Drude/Matula resistivity,
  Clausius–Clapeyron + Knight sonic layer, T_s ≤ 0.9 T_c. One-way coupling with Picard iterations it0–it2 (relaxation 0.5).
- Radiation: Q = 4π NEC, two parameter-free limits run side by side: `thin` (all NIST lines with A + continuum) and `trap`
  (resonance lines removed). Neither is the baseline.
- Imaging: NIST in-band lines (Boltzmann from the tables) with Doppler self-absorption and Kramers–Unsöld continuum;
  rectangular filters a 515±5 / b 510±12 / c 500±20 nm; gate [t, t+10 ns]; defocus disk 0 / 250 / 500 µm; one gain scalar per
  series × scenario at t_ref = 300 ns (secondary metrics only).

## 2. Declared batch (T011, `configs/batches/T011.yaml`)
G0 Picard chains it0→it2: {high, low} × {thin, trap}; G1 it0: high × {thin, trap}. All 14 PLUTO runs are reported.
Branch B (semi-empirical fallback): **not run** — the cloud smoke run (G=smoke, high fluence) already ignites
self-consistently (gas absorption 135 µJ by 60 ns). If the T011 high-fluence G0 runs do *not* meet ignition gate G1
(§4.3: gas absorption ≥ 5% of the pulse by 150 ns and T_max ≥ 1.5×10⁴ K), branch B is added as a labelled variant.

## 3. Metrics and pass criteria
As PLAN v3 §8 with DECISIONS 2026-11-15 (trend first): P1 τ_L (300–630 ns), P2 Δt10, P3 growth→shrink turning time,
P4 shock trajectory, P5 centroid rise, P6 fluence ordering. Frames before 60 ns: reported, not judged.
Experimental values: `data/exp/meta.yaml` (P1: high 182 ns, low 218 ns; P2: 433 / 542 ns).

## 4. Expectations stated in advance
- v0 has no molecular transport and no wall heat loss → late emission may still decay **too slowly** (τ_L too long).
- `thin` NEC cools faster than `trap`; the experimental τ_L is expected between or near them if radiation dominates.
- P5 (centroid rise) likely fails (no spatter in the model).
- NIST Cu I has only 37 A-values → `thin` NEC is a lower bound on Cu line cooling.

## 5. v1 upgrade list (fixed now; added in D1–D4 regardless of v0 agreement)
Molecular transport (conduction incl. reactive, viscosity); wall heat exchange; two-way target coupling with back pressure
and recondensation; Kurucz line list for Cu I/II NEC; Voigt line shapes with Stark widths; V3/V5/V8b/V13 verification cases.

## v1 extension declared 2026-11-19 13:30 (UTC+8), before any hydro result: energy-limited phase explosion
- Motivation: (i) v0 discarded the over-cap enthalpy flux (23 µJ at high fluence, it0), so the target model did not conserve energy; (ii) the core-energy diagnostic (STATE 08:35) and Gojani 2008 crater depths point to an under-predicted vapour mass.
- Model (registry phase_explosion_model): m_pe = q_over/L_v at T_cap, injected with the Knight state at T_cap. This is an upper bound on the vapour, because droplets are not modelled. The v1e results (pe off) are the lower bound, and both bracket the vapour fraction.
- Target-model effect, unshielded: high fluence 3.2 → 8.1 ng, low fluence 1.0 → 1.6 ng; the energy budget closes exactly.
- Expectation, declared now: a lower specific energy of the emitting core at t_ref and a faster late decay at high fluence. This is reported whatever the outcome.

### Outcome of the 2026-11-19 v1 extension (recorded 2026-11-20 03:00, after the results)
As specified, the extension injects up to 21× the choked Knight-layer flux ρ_v u_v(T_cap), which is inconsistent with its own sonic boundary condition (STATE 2026-11-20 03:00). Read consistently, with vapour capped at the choked flux and the excess as droplets, it reduces to PE off for the gas. Its declared expectations are therefore untestable, and its results are withdrawn. No replacement model is fitted to the data.

## Diagnostic declared 2026-11-20 06:50 (UTC+8), before the data: is LTE ionisation balance valid in the emitting core?
- Question: the model's Cu I line emission stays flat at high fluence because LTE Saha balance turns Cu II into Cu I as the core cools (STATE 2026-11-20 06:00). In an expanding plasma, recombination can lag (frozen ionisation), which would leave fewer Cu I atoms and a faster line decay.
- Test (T020): emission-weighted n_e and T of the band emission per frame (scripts/diag_emission.py, existing). Three-body recombination time τ_3br = 1/(α_3 n_e²), α_3 = 8.75e-39 T_e[eV]^-4.5 m⁶ s⁻¹ (NRL Plasma Formulary). Flow time t_fl = t (time since the pulse). McWhirter bound n_e ≥ 1.6e18 √T[K] ΔE[eV]³ m⁻³, with ΔE = 3.82 eV (Cu I 510.6 nm upper level).
- Declared reading: if τ_3br > 0.1 t_fl at the high-fluence frames ≥ 400 ns, LTE ionisation balance is not justified there, and the next step is a separately pre-registered time-dependent ionisation post-processing. If τ_3br ≪ 0.1 t_fl at all frames, LTE stands and the plume cooling and dilution in the hydro is the remaining suspect. No emissivity change and no parameter choice follow from this card.

## v1j extension declared 2026-11-24 08:20 (UTC+8), before any hydro result: droplet evaporation bounds (user choice "1", 2026-11-24)
- Motivation: the high-fluence emitting core stays 16–25 kK (T020), because its specific energy is high (≈ 44 MJ/kg, ≈ 1 ng of Cu). Explosive boiling ejects mostly condensed droplets (STATE 2026-11-20 03:00), which the model has none of. If the droplets evaporate in the plume, they take latent heat from the gas and add Cu atoms.
- Bracket, no free parameter fitted:
  - **Lower bound:** no droplets (the existing v1i/v1e results).
  - **Upper bound (v1j, case v1dr_*):** droplet mass m_d = removal − vapour. Removal = cu_removal_efficiency × E_pulse × ρ_solid, with 2000 µm³/mJ from Semerok 2001 (grade C, order of magnitude; other λ/τ/spot). Vapour = this iteration's target-model vaporised mass. This gives m_d ≈ 6.4 ng (high) and 5.2 ng (low). All of m_d evaporates instantly inside the Cu core (Y > 0.5), in proportion to ρY, uniformly in time from the end of the pulse (t_peak + FWHM/2 = 85 ns) to t_ref = 300 ns. **Window revised before any production run:** the first draft used the pulse FWHM (25–85 ns). A cloud smoke test (smoke grid, 0–300 ns, no comparison with experiment) showed that dumping ~6 ng into the ~0.05 ng early vapour during the pulse suppresses breakdown (gas absorption at 60 ns 0.07 µJ vs 156 µJ) and floor-clamps the cold cells. That confounds ignition with the late-cooling question this test asks. Explosive-boiling droplets are slow (10–100 m/s) and reach the plume after the pulse anyway. The droplets arrive at rest with e_vap(ρ, T_cap, Y=1) − L_v(T_b), so the gas pays L_v. L_v at T_b overstates the latent heat near T_cap, which keeps this an upper bound on the cooling.
- Runs: high G0 Picard it0–it2 (thin) and low G0 it0–it1 (thin), v1j build, tables v1c, image_v2, core_energy, shock_track, diag_emission. Picard as before.
- **Declared expectations, read whatever the outcome:**
  - (a) Lower specific energy and T_emw of the core at t_ref = 300 ns than the lower bound, at both fluences.
  - (b) A faster late decay: L(700)/L(300) at high fluence below the lower bound's 0.66 (experiment 0.13).
  - (c) Shock radius at 500–700 ns within 10% of the lower bound, because the energy sink is ≲ 30 µJ of ~260 µJ absorbed.
- Reading: if (b) brings high fluence within a factor 2 of the experiment, condensed-phase loading is a sufficient mechanism within the bracket. If not, even the upper bound cannot explain the slow decay, and the remaining explanation is outside this 2-D LTE model (mixing/turbulence). That would be reported as a model limitation. No intermediate droplet fraction is fitted.

## v1k extension declared 2026-11-24 (UTC+8), before any v1k hydro result: Knight evaporation with back pressure; plume lift metric
- **Model change (pre-declared v1 item, §5 above and PLAN v3 §3.2):** the Knudsen-layer jump uses Knight's relations at the exit Mach number M set by the gas pressure of the wall cell, p_w: sonic (M = 1) for p_w ≤ 0.206 p_sat(T_s), subsonic for 0.206 p_sat < p_w < p_sat, and ṁ = 0 for p_w ≥ p_sat. No new parameter (kinetic theory, γ = 5/3). The solver applies it with the current p_w each step; the target model uses p_w(t, r) of the previous Picard iteration for the latent cooling (it0: sonic, as before). Recondensation is not modelled: this keeps the vapour an upper bound. Build v1k, user parameter BACKP; BACKP = 0 must be bit-identical to v1j (droplets off). Cases v1bp_high / v1bp_low.
- **Why now:** a model-internal pathology, found in the T018c 62 ns field extract (high, it2; thin and trap): the wall cell on the beam (r < 10 µm) holds 6–7×10³ kg/m³ of Cu at 7–11 kK, under 72–89 kK gas at ~14 kbar, and > 90% of the absorbed laser power is deposited within 2 µm of the face. A sonic Knight source feeding a cell whose pressure is 10–100× p_sat is inconsistent with the Knight relation itself. The prompt for looking was the shape comparison with S4 (user, 2026-11-24); the fix is the pre-declared model item, not chosen to match the frames.
- **Surface row of the S4 crops, from the frames alone (scripts/exp_surface_rows.py, results/surface/):** the lower emission edge stays fixed while the plume grows upward (high: 10% edge at row 71.0 ± 1.2 over 150–740 ns; low: 50.8 ± 3.1), so it is the occluding face. Bracket for the face row: [lower50, lower10] (blurred step; intensity at the face ≤ peak). Paper Fig. 2 to be checked on the workstation (network policy blocks the publisher here); if it gives a surface position outside the bracket, that is reported and the metric below is recomputed with it.
- **New shape metric S1 (descriptive, gain-free), declared now:** emission-peak lift above the face. Experiment per frame: lift_min = (lower50 − peak)·px, lift_max = (lower10 − peak)·px. Model: band-b image, thin and sa, baseline defocus, face at the bottom edge (scripts/peak_lift.py). Pass if the model lift ≥ lift_min in ≥ 70% of the frames 150–630 ns. Current v1j-equivalent baseline (T016e): 0/20 (high, median 91 vs 178 µm), 0/11 (low, 60 vs 101 µm).
- **Declared expectations, read whatever the outcome:**
  - (a) Model-internal: the wall-cell density on the beam at 40–80 ns stays below 500 kg/m³, and the absorbed laser power in z < 5 µm at the pulse peak falls below 50% of the column total (T018c: > 90%).
  - (b) S1 lift rises above the baseline at both fluences (direction only; no size promised).
  - (c) Report as before: L(700)/L(300) (high), shock radius vs Fig. 3d, core specific energy and T_emw at t_ref, ConsToPrim count.
- **Reading:** if (a) holds but S1 stays < 50% of lift_min, the face-pinned emission is not caused by the source layer alone; the next pre-declared candidates are the converging beam ("会聚射线管", PLAN §3.2 sensitivity) and the 3-D end-face effect (PLAN §3.3), each declared separately before it is run. If (a) fails, the near-wall resolution is the suspect (G1 member in T023). Nothing is tuned to S1.

## v1m extension declared 2026-11-24 ~15:40 (UTC+8), before any v1m hydro result: two-temperature avalanche breakdown (user choice)
- **Why:** STATE 2026-11-24 15:00. The model diverges during the pulse: it ignites late (~30 ns) and at the face, while the experiment shows an early, elevated emitting core and an early shock about 20 ns ahead. The 0-D prototype (fresh Knight vapour, 68 kg/m³, 4.7 kK, 1.7 GW/cm²) does not ignite in 30 ns under single-T LTE (α = 2.8 m⁻¹), but ignites in about 3 ns by Cu electron avalanche (T_e ≈ 1.2 eV). The user chose this upgrade (2026-11-24) over radiative transfer. It is outside PLAN v3 §3.4, which is recorded as a scope change by the user.
- **Model (build v1m, BD_ON, cases v1bd_*):** while the pulse is on (t < t_peak + 1.5 FWHM), the Cu cells (Y > 1e-3) carry non-equilibrium electrons n_e,neq ≥ n_e,LTE (tracer 2).
  - Quasi-steady T_e: inverse-bremsstrahlung power per electron = elastic loss 3(m_e/M)ν_m·(3/2)k(T_e − T_h) + ionisation power k_i n_0 χ.
  - Electron–neutral momentum-transfer cross-section σ_en_Cu = 1e-19 m², registry grade C.
  - Lotz electron-impact ionisation of Cu I: registry lotz_a_cu, grade B.
  - Three-body recombination by detailed balance with Saha(T_e). Cu I partition function from the 2S + 2D levels; Cu II ground state only.
  - The 1064 nm absorption is max(α_LTE, α(n_e,neq, T_e)).
  - Ionisation above LTE holds χ per electron outside the LTE EOS; the transfer is energy-conserving and booked as E_bd_store.
  - After the pulse the store relaxes to LTE.
  - Declared simplifications: only Cu avalanches (air ionisation at 12–15 eV is slower and ignored); electron thermal energy above T_h is neglected in the EOS; a quasi-steady T_e; the local intensity is lagged one step.
- **Sensitivity, not tuning:** σ_en_Cu at the registry bounds (3e-20, 3e-19) for high it0 only, reported whatever the outcome.
- **Declared expectations, read whatever the outcome:**
  - (a) Gas-absorption onset earlier than v1k. Onset = E_gas_abs reaching 1 µJ; prototype estimate 5–10 ns earlier, bounded by the vapour appearing at about 20 ns.
  - (b) Shock radius at 25–70 ns closer to Fig. 3d than v1k. Direction only.
  - (c) S1 lift and the second-moment height σ_z at 150–630 ns: report the change from v1k. No pass expected from (a) alone.
  - (d) Report L(700)/L(300) (high), T_emw and core specific energy at t_ref, and the late shock.
- **Reading:**
  - If (a) and (b) hold but S1 and σ_z do not move, ignition timing is not what sets the morphology, and radiative transfer (the user's alternative) is next.
  - If (a) fails (no earlier onset), the 2-D ignition is limited by vapour supply, not by electron kinetics.

### Outcome readings recorded 2026-11-24 ~16:10 (after the results)
- **v1j droplet upper bound (T021):**
  - High it2: T_emw at 300/500/700 ns is 8.7/7.6/7.1 kK against 25.3/19.9/16.9 kK, and the core specific energy is 4.5 against ≈ 44 MJ/kg. (a) holds.
  - L(730)/L(300) (sa) is 0.155 against 0.636; the experiment is 0.107. (b) holds: within a factor 2, a sufficient mechanism inside the bracket.
  - Axial shock at 500–700 ns: ±0.0% against the lower bound. (c) holds.
  - S1 (sa): median 177 µm. High: 7/20 frames (fails the 70% rule). Low it1: 8/11 frames (passes).
  - Low it1 L(1035)/L(300) is 0.193 against 0.113 for the lower bound (experiment 0.027). The late decay at low fluence gets slower; see the low-it1 energy-floor note.
  - σ_z at 300 ns: 79 µm (high), 65 µm (low), against 151 / 94 µm in the experiment. Still small.
- **v1m two-temperature breakdown (T024 high it0, early fields):**
  - Onset (1 µJ) at 27.5 ns against 29.0 ns: (a) holds, but small.
  - From 35 ns on, E_gas_abs, E_kin, E_wall and the near-wall fields match v1k within 2%. (b) is not met; the early shock is unchanged.
  - Reading: ignition timing does not set the morphology. T024 is stopped as uninformative; the data is kept.

## Combination declared 2026-11-24 ~16:10 (UTC+8), before any result: v1k back pressure + v1j droplet upper bound (cases v1bpdr_*)
- Both components were pre-declared separately. This is their joint run; no new parameter.
- Expectations, read whatever the outcome:
  - (a) High L(730)/L(300) within a factor 2 of the experiment, as T021.
  - (b) S1: report the frame fractions, high and low.
  - (c) σ_z: report it; no pass expected.
  - (d) Shock at 500–700 ns within 10% of T023 v1k.
- Low-fluence decay: report it against T021 low. If the low-it1 energy-floor clamp recurs, report it; no fix mid-test.

## v1n correction declared 2026-11-24 ~17:15 (UTC+8), before any v1n result: energy-limited droplet release
- **Why:** the v1j release is time-uniform, so it does not check whether the gas can pay L_v. At low fluence the core is too cold, and the floor clamp adds energy: T021 low it1 +1.74 µJ, T025 low it0 +1.14 µJ, both inside the window. The bound then holds more cooling than the energy allows, and it is not energy-consistent.
- **Model (DROP_TB > 0, cases v1bpde_*):** in each cell, the droplet mass released in a step evaporates only as far as the mixture stays at or above T_boil (registry cu_T_boil, 2835 K, grade C). It arrives at rest with e_vap(T_cap) − L_v, as in v1j. The rest stays condensed: it is removed from the bound and booked as M_drop_condensed. No new parameter. With DROP_TB = 0 the results are bit-identical to v1j/v1k.
- **Declared expectations, read whatever the outcome:**
  - (a) The droplet-window energy residual at low fluence is < 0.2 µJ, against 1.1–1.7 µJ.
  - (b) Low fluence: report L(1035)/L(300) and M_drop_condensed. The direction is not predicted. Less cooling could slow the decay, while the absence of the spurious floor energy could speed it up.
  - (c) High fluence: L(730)/L(300) within a factor 2 of the experiment is expected to survive, because the high core can pay.
  - (d) S1 and σ_z: report them.
- This is a consistency correction of the v1j bound. It is not chosen from the comparison: the trigger was the closure residual.

## v1p correction declared 2026-11-24 ~20:25 (UTC+8), before any v1p result: vapour exit momentum (user choice "先做第1个", with the instruction: no tuning, physics only)
- **Physics:** the vapour leaves the Knudsen layer with the Knight exit velocity u_v = M·c_v, normal to the face. M is set by the back pressure (v1k), and c_v = √(γkT_v/m) with γ = 5/3. Its momentum flux ṁu_v has been left out since the 11-17 engineering correction, which injected only mass and stagnation enthalpy. That correction was made under the sonic, uncapped source; the ConsToPrim repairs then arose with the PE source at 21× the choked flux. With back pressure the flux is choked or subsonic. v1p restores the dm·u_v momentum in the wall cell. The energy is unchanged, since h_v already contains u_v²/2. No new parameter. VMOM = 0 is bit-identical to v1n. Cases v1bpdem_* = v1bpde_* + vapour_momentum.
- **Motivation (descriptive, from the comparison):** the experimental emission aspect ratio σ_z/σ_x is ≈ 1.07, against ≈ 0.63 in the model. Blur cannot explain both widths. This motivated looking at the missing forward momentum, which is a known omission and not a fitted quantity.
- **Declared expectations, read whatever the outcome:**
  - (a) Momentum injected (P_vap_mom) is reported. ConsToPrim count and closure no worse than v1n (T026).
  - (b) σ_z/σ_x at 300 ns: report the change from T026. The direction is expected up, but the size is not predicted and may be negligible, because ṁu_v ~ p_v is small against the plume pressure.
  - (c) S1, L(730)/L(300) (high), L(715)/L(300) (low), shock at 500–700 ns: report them.
- **Reading:** if (b) changes by < 5%, vapour momentum is not the missing elongation mechanism. The next candidate is then droplet kinematics, with the measured 344 m/s as an independent input (declared separately), then radiative transfer.

### Reading recorded 2026-11-24 23:40 (after the results): T026 v1n high it1
- L(730)/L(300) (sa) is 0.146 against 0.107 in the experiment; T021 gave 0.155. The energy-consistent bound keeps the high-fluence decay within a factor 2. PREREG v1n (c) holds.
- S1 median 166 µm, 1/20 frames. σ_z/σ_x at 300 ns: 77/117 µm.

## v1q extension declared 2026-11-24 ~23:45 (UTC+8), before any v1q result: droplets evaporate at the measured spatter top
- **Source (an independent measurement, not the S4 comparison data):** the paper's pump-probe shadowgraphy gives the rise speed of the molten-copper spatter top as 344 m/s (high) and ≈190 m/s (low). At high fluence the height is stable after 500 ns. The authors find the bright high-temperature plume centre coincides with the spatter top and interpret it as evaporation on entry. Verbatim quotes are in data/exp/paper/droplets_notes.md; registry cu_spatter_speed_high/low and cu_spatter_plateau_high, grade B.
- **Model (DROP_VD, DROP_TPL; cases v1bpdk_* = v1bpde_* + spatter kinematics):** the v1n droplet mass and window are unchanged: launch at t_peak + FWHM/2 from the face, release until t_ref, energy-limited. The release is restricted to the grid row that holds the spatter top z_d = v_s (t − t_launch), which stops at the plateau time where one is measured. Within that row the mass is spread over Cu-core cells (Y > 0.5) in proportion to ρY. No free parameter. The cell-row placement is the spatial discretisation. The window is kept so that only the location changes against v1n.
- **Caveat, declared:** the spatter-top speed is an edge speed, not a droplet speed distribution. Placing all droplets at the front is the extreme of "evaporation on entry to the hot core". The opposite extreme is v1n, release throughout the core. The two bracket the location.
- **Plan change, recorded:** the overnight rule ran v1q only after T027 (b) failed. It runs now in parallel because 16 cores are idle. It is an independent mechanism, and its reading does not depend on T027.
- **Declared expectations, read whatever the outcome:**
  - (a) Closure and the droplet-window residual as in v1n (< 0.2 µJ).
  - (b) σ_z/σ_x and S1 against T026: the direction is expected up, the size is not predicted.
  - (c) L ratios and shock: report them.
- **Reading:** if σ_z/σ_x moves by < 5%, the location of the droplet sink does not set the elongation either. The remaining candidate is then radiative transfer (absorption front up the beam), which is declared separately and decided by the user.

## v1r extension declared 2026-11-25 ~09:25 (UTC+8), before any v1r hydro result: droplet location from flight time and evaporation time (user decision 2026-11-25 "先做液滴空间分布的折中，按飞行时间和蒸发时间定")
- **Model (DROP_A0, DROP_RL; cases v1r_* and the scan v1r{10,30,100}n_*):** the v1n droplet mass, launch window and energetics are unchanged (launch from the face at a constant rate from t_peak + FWHM/2 to t_ref; vapour enters with e_vap(T_cap) − L_v; mixture energy-limited at T_boil). Each 1-ns launch bin is one parcel of equal droplets of radius a0. It flies drag-free at the measured spatter speed (Stokes time ≫ 1 µs). In the grid row it is in, the droplets are spread over the Cu-core cells (Y > 0.5) in proportion to ρY, as in v1n/v1q. Each droplet is held at T_boil and loses mass at Q/L_v. Q = 4πa²q, with 1/q = 1/q_FM + a/K. q_FM = ¼ ρ v̄_heavy [ε(T) − ε(T_b)], with ε = e + p/(2ρ) and accommodation 1 (an upper bound). K = ∫_{T_b}^{T} κ dT (continuum, Nu = 2, opt.bin κ). Mass the gas cannot pay for (the T_boil limit) stays on the droplets. Droplets leaving the domain or surviving to the end are booked airborne (budget M_drop_airborne; droplets.csv). Registry: droplet_heat_model, droplet_size_model, rp_drop_over_jet.
- **Droplet size, the one physical input that is not measured:** a0 = 0.945 × h_melt. This is Rayleigh–Plateau breakup of a crown rim whose diameter equals the area-mean maximum melt depth of the target model of the same Picard iteration. No size is taken from the plume images. Unshielded high-fluence target model: h_melt = 4.4 µm (axis 6.9 µm), so a0 ≈ 4 µm. The shielded value is computed per run.
- **Sensitivity scan, declared now and reported whatever the outcome:** fixed radii of 10, 30 and 100 nm. These are not fits. The reported v1r member is v1r_* (melt_rp). No scan member will be adopted because it matches the experiment better. A scan member that matches better would only show which droplet size the observed decay needs; that size is a prediction to test against the deposited-NP sizes (to be extracted from the paper by Codex).
- **A-priori estimate (scripts/droplet_evap_estimate.py, results/droplets/evap_estimate.csv; core states of T023/T026):**
  - Full evaporation takes 0.1–1 µs for a = 10 nm (high, 100–200 ns), about 10–500 µs for a = 1 µm, and longer for a = 4 µm.
  - The integral ∫q dt over 100–500 ns gives an evaporated fraction of ≈ 3×10⁻⁸ m / a.
- **Expectations, declared:**
  - (a) Mass closure: M_launched = M_evaporated + M_airborne to 1e-6. Energy closure as in v1n.
  - (b) For the melt_rp member: evaporated droplet mass ≲ 2% of the launched mass, so L(t)/L(300) close to T023 (v1k, no droplets), not to T026. If this holds, the v1n fast decay is physical only if the ejecta are ≲ 30 nm fragments. Report that plainly; do not adopt v1n as the physical model on the decay alone.
  - (c) Scan: the evaporated fraction falls with a. For 10 nm the decay is expected between T026 and T029. Report σz/σx, S1 and L ratios for every member.
  - (d) Independent check against the measured spatter top: the model's highest parcel that still holds more than half its mass, against the measured rise (344 m/s) and the high-fluence plateau after 500 ns. A plateau that the model does not produce is reported as a mismatch, not adjusted.
- **Runs:** one Picard iteration seeded with the T026 shielding of the same fluence (high: T026 it1 → v1r it2; low: T026 it0 → v1r it1), so that each v1r member and T026 at that iteration differ only in the droplet location rule.
- **Limitation, declared:** the parcel state is not in the restart files. A v1r run that stops is restarted from t = 0.

## v1s extension declared 2026-11-25 ~14:40 (UTC+8), before any v1s hydro result: recondensation of Cu vapour on the target
- **Why (diagnosis, not a fit):**
  - In every model the emitting core sits on the face as a half-dome.
  - A uniform emitting hemisphere on a wall projects to σz/σx = √(19/64) ≈ 0.55, about 0.6 after the 250 µm blur. That is the model value: 0.60–0.69 across all 18 imaging scenarios of T026 high it2, so the imaging choices are not the cause.
  - The experiment's core is detached from the face, with aspect 1.07.
  - The models have evaporation but no return flux. After the pulse the face cools to about T_m, p_sat(T_s) collapses, and kinetic theory then requires the dense near-wall Cu vapour to condense.
  - Estimate: at 5 kK the effusive speed is √(kT/2πm) ≈ 320 m/s, so a 100 µm layer empties in ~0.3 µs.
- **Model (COND_SIG, COND_TB; registry recondensation_model, cu_condensation_coeff = 1):**
  - Net Hertz–Knudsen Cu mass flux from the first gas cell into the face: j = σ[ρY √(kT/2πm_Cu) − p_sat(T_s) √(m_Cu/2πkT_s)], applied when j > 0.
  - p_sat uses the same Clausius–Clapeyron as the target model.
  - It is applied only in steps where the Knight source does not evaporate, so the two are not double-counted.
  - Each kg removed takes e_Cu + p_Cu/(2ρ_Cu) plus its kinetic energy out of the gas, booked as a negative source.
  - The latent heat released into the target is not fed back: the estimated surface rise is < 10 K for 300 ns at 1.5e8 W/m².
  - σ = 1 is the measured value for clean liquid metals and the kinetic upper bound. No value of σ will be chosen from the results.
- **Runs (T031):**
  - v1s = v1n + recondensation (cases v1s_*).
  - v1rs = v1r with melt-depth droplets + recondensation (cases v1rs_*); this one is physically consistent with T030.
  - Both are seeded with the T026 shielding as in T030: high it1 → it2, low it0 → it1.
- **Expectations, declared, read whatever the outcome:**
  - (a) Mass and energy closure as before. M_recondensed is booked in budget.csv.
  - (b) σz/σx rises against the same-iteration base (T026 for v1s, T030 rp for v1rs), and S1 lift rises. A rise < 5% means recondensation does not detach the core.
  - (c) L ratios: direction not predicted. Removing Cu lowers late emission, but the near-wall gas was dim anyway.
  - (d) Report the recondensed mass against the evaporated mass.

## T033 OAT declared 2026-11-25 ~18:30 (UTC+8), before any result: sensitivity of the reported model v1n over declared registry uncertainties
- **Purpose:** an uncertainty band for the reported model, and a test of whether any input within its declared range can change the morphology (σz/σx). This is not a fit. No value from these runs will be adopted or reported as "best".
- **Members, one input moved at a time.** Cases v1bpde_high and v1bpde_low, one Picard iteration seeded as in T030. Ranges are the registry's, except where stated:
  - cu_removal_efficiency (droplet mass): ×1/3 and ×3. The registry says "order of magnitude"; half an order is declared.
  - cu_A1064_RT: 0.015 and 0.05.
  - f_Tcap: 0.85 and 0.95 (registry: scenario).
  - sigma_en_Cu: 3e-20 and 3e-19 (variant tables).
  - gaunt_ff: 1.5 (variant tables).
- **Mechanism:** `overrides:` in the batch spec. The values are recorded in overrides.json next to pluto.ini, and the run's registry hash changes.
- **Reading, declared:**
  - For each member report the change against T026 at the same iteration in L500/L300, L730/L300 (high) or L715/L300, L1035/L300 (low), σz/σx at 300 ns, and S1.
  - If no member moves σz/σx by more than 10%, the half-dome morphology is insensitive to the model's uncertain inputs, which points to missing physics (radiative transfer is declared next).

## 2026-11-25 ~21:30 — Radiative-transfer candidate deprioritised (a-priori estimate); T034/T035 v1rs OAT declared before any result
- **Estimate (scripts/vuv_estimate.py).**
  - Below 175 nm the cold O2 absorbs (Schumann–Runge continuum), so emission there can preheat the ambient gas.
  - In the thin limit this VUV band carries 13–24% of the emission at 20–30 kK and 3% at 12 kK. It is mostly resonance lines, which the plume largely traps itself.
  - With the T026 core P_rad of 30–240 W, 0.2 × P_rad × 50 ns deposited in the air within 0.2 mm heats it by only tens of K.
  - Radiative preheating therefore cannot move the absorption front, and radiative transfer is not pursued as the morphology mechanism now.
- **Remaining candidates for size and morphology:** laser absorption in the vapour and the energy coupling into the gas. The model plume is about half the experimental size, and half of the incident energy escapes. T033 (v1n) and T034/T035 (v1rs) test whether the declared ranges of the absorption inputs move them: sigma_en_Cu, gaunt_ff, cu_A1064_RT, f_Tcap, and for v1rs also cu_condensation_coeff = 0.3.
- **T034:** workstation, high fluence, v1rs, seeded from T026 it1 → compare with T031 high_v1rs.
- **T035:** desk node, low fluence, v1rs, Picard it0 unseeded, with its own baseline on the same node, so compiler differences cancel.
- **Reading as T033:** sensitivity only, no value adopted. For each input report Δ(L ratios), Δ(σz/σx), Δ(S1), Δ(plume size σx). If no member changes σx by more than 20% or σz/σx by more than 10%, size and shape are structural, and the next step is to audit the energy coupling (laser absorption model and t0 alignment), not to add a new sink.

## t0 alignment declared 2026-11-26 ~00:15 (UTC+8), before any shifted image is made
- **Evidence that the experimental t = 0 is not the 10%-of-peak point:**
  - High fluence: the experimental t = 0 frame already emits, and at 20 ns the threshold radius is 236 µm (data/exp/metrics_high.csv). The model has no gas absorption before 25 ns.
  - Low fluence: the 10 ns frame is saturated, with a radius of 65 µm.
  - The paper gives no optical definition of t = 0; its delays are set by delay generators and checked on an oscilloscope (data/exp/paper/timing_laser_notes.md, T036).
  - The registry's t0_convention already declares ±30 ns.
- **Determination of the offset:**
  - It comes from an observable independent of the plume images, the high-fluence pump–probe shock radius (main-text Fig. 3d).
  - Log least squares over all 23 points against the model shock gives Δ = 28 ns, the same for v1n and v1rs (registry t0_offset_shock).
  - High fluence is used because its ignition is the most robust. Low fluence then tests the same Δ.
- **Use:** image_v2_t28 renders the experimental frame at t from the model over [t + 28, t + 38] ns (`lipsim.image --t-offset-ns 28`). Δ = 0 is kept as the bracket, and both are reported.
- **Declared readings:**
  - Early frames (≤ 150 ns) and the L(t)/L(150) trend against the experiment, for both Δ.
  - At low fluence the same Δ leaves the shock about 25% small (pre-computed), which is a real deficit in ignition and coupling.
  - No Δ other than 28 ns will be tried on the images.

## T038 low-fluence ignition sensitivity declared 2026-11-26 ~00:55 (UTC+8), before any result
- **Problem:** v1rs ignites the low-fluence plume at about 55 ns and couples about 3× too little energy into the gas (shock about 25% small at any t0 offset). The experiment emits by its 10 ns frame.
- **Members (desk node, Picard it0; baseline T035 low_base on the same node):**
  - (1) v1m two-temperature avalanche breakdown during the pulse, added to v1rs (case v1rsbd_low). It was declared on 2026-11-24 and judged ineffective on v1k; this is a retest on the reported model.
  - (2) Pulse-duration reading: "60 ns" in SI Table 1 is not defined as FWHM (T036 found no convention). The alternative reading, a 1/e² full width, gives FWHM = 60 × √(ln2/2) = 35 ns.
  - (3) Both together.
- **Readings, declared:**
  - ignition time, meaning the first time E_gas_abs exceeds 1 µJ;
  - E_gas_abs at 150 ns;
  - the shock radius against Fig. 3d with Δ = 28 ns;
  - σx and the L(t)/L(140) trend.
- **Use of the results:** no member is adopted for being closer. An interpretation of 60 ns would be adopted only on documentary evidence, such as the laser datasheet's definition of pulse width.

## Waveform scenario declared 2026-11-26 ~02:20 (UTC+8), before any waveform result
- **Source:** T036 (data/exp/laser/waveform_ipg_ylp_hp_T3_fig6.csv/.json) is a measured oscilloscope trace of an IPG YLP-HP fiber laser (61.7 ns scope width, 22.5 ns rise), digitised point by point without fitting. It is a comparable device of the same family, not the paper's YLPN-1-30×240-100-R; no trace of that laser was found.
- **Shape:** relative to a Gaussian of 60 ns FWHM (10%-point convention), 10% of the energy arrives at 13 ns instead of 22 ns, and 50% at 42 ns instead of 55 ns. The peak is at 40.5 ns instead of 54.7 ns.
- **Use:** a scenario under PLAN's pulse-shape row ("MOPA waveform"). Because it is a comparable device, it is reported as a bracket and does not replace the Gaussian baseline.
- **Implementation:** Laser(waveform=…) in the target model, plus PULSE_TAB with lip_tables/pulse.txt in the solver. The table is shifted so that t = 0 is the 10%-of-peak leading-edge crossing and is normalised to the pulse energy.
- **Runs (T039, workstation):** v1rswf_high/low, seeded as T031, against T031 v1rs.
- **Readings, declared:**
  - the ignition time, meaning the first time E_gas_abs exceeds 1 µJ;
  - E_gas_abs at 150 ns;
  - the shock against Fig. 3d (Δ = 28 ns, and Δ refitted for this scenario reported separately);
  - σx, σz/σx and the L(t)/L(150) trend.
- **Expected:** ignition about 10 ns earlier. The low-fluence coupling deficit (about 3×) is not expected to close fully.

## S4 defocus calibration (high fluence), recorded 2026-11-26 ~10:30 (UTC+8)
- **What:** the imaging defocus D is an instrument property, not a model parameter. It is fixed from the earliest high-fluence frames (0 / 20 / 30 ns, σx = 108 / 113 / 117 µm), where the emitting region is far smaller than the blur disc and the frame is PSF-dominated.
- **Method:** re-blur the unblurred model frames for D = 250…600 µm and match σx of those three frames only. Result: D ≈ 475–500 µm for both T031 (v1rs, Δ = 28 ns) and T039 (waveform). That equals the declared `high` scenario (500 µm), so the declared value is used; no new value is introduced.
- **Low fluence:** its 10 ns frame (σ = 33 µm) is consistent with the declared `low` scenario (0 µm). The two series use different settings, consistent with the two series being recorded separately.
- **Transparency:** the d500 images and later-time metrics of T031/T039 had already been computed as part of the declared scenario bracket before this calibration. The calibration uses only the three earliest frames, and the later-time agreement is not used to choose D.
- **Experimental saturation:** high-fluence frames at 50–160 ns are saturated (n_sat 17–139, peak 255); 180 ns onward is unsaturated. The experimental L at 50–160 ns is therefore a lower bound, and brightness-trend comparisons are normalised at 300 ns (L(t)/L(300)), not at 150 ns.

## T042 high-fluence vertical extent declared 2026-11-26 ~11:40 (UTC+8), before any result
- **Observation that motivates it (experiment only):** at high fluence the experimental emission grows vertically while it is still PSF-limited sideways. At 0 / 20 / 30 ns, σz = 78 / 92 / 146 µm and σx = 108 / 113 / 117 µm, and the frames are unsaturated. A narrow, tall luminous column forms along the beam during the pulse.
- **Model fact (T041):** ≥ 99% of the laser energy is deposited within 3.5–6 µm of the face, and the gas above is transparent. With D = 500 µm, the model σz (100–111 µm) is close to the occluded PSF alone, so its intrinsic vertical extent is small.
- **Members (workstation, seeded and with Picard iteration as in T039):**
  - (1) v1m two-temperature avalanche on v1rs (v1rsbd_high). Non-equilibrium ionization is the declared candidate for absorption in the plume above the dense layer.
  - (2) The same on the waveform scenario (v1rsbdwf_high).
  - (3) The alternative pulse-width reading, FWHM 35 ns (as T038), at high fluence.
- **Readings, declared:**
  - the absorbed-power height z90_abs and the Cu fraction (scripts/laser_deposition.py);
  - σx and σz at D = 500 µm;
  - L(t)/L(300) from 300 to 730 ns;
  - the shock against Fig. 3d with Δ = 28 ns, plus a refitted Δ reported separately.
- **Use:** v1m is adopted into the reported model only if it is physically active (it raises z90_abs above 20 µm during the half-peak window), not because σz moves closer. Member (3) is adopted only on documentary evidence about the pulse-width convention. Otherwise all three are reported as sensitivity.
- **Ruled out before running (estimate, not implemented):**
  - Thermal emission from droplets: the v1r droplets stay below z ≈ 225 µm, which is below the emission centroid, so they cannot raise the plume.
  - A missing wall conduction sink: it is already in the model and removes about 35% of the absorbed energy.

## Occlusion geometry of the synthetic image declared 2026-11-26 ~19:45 (UTC+8), before computing it
- **Motivation (experiment only):** in every high-fluence frame from 0 to 160 ns the experimental emission reaches 40–60 µm *below* the transferred face row (thr_bottom 97–107 µm above the crop bottom; face row 68, bracket 60.4–69.3). The imaging pipeline instead zero-pads below the face before blurring: no light at all can appear below the face (option O1, a hard cut). O1 is a convention and was never calibrated.
- **Options:**
  - O1, hard cut at the face (current).
  - O2, no cut: light blurred below the face reaches the sensor, as when the target's extent along the line of sight is too short to vignette the cone.
  - Partial vignetting lies between the two.
- **Calibration:** use only the earliest frames (0 / 20 / 30 ns, unsaturated, PSF-dominated) with D = 500 µm and Δ = 28 ns, for the T031 and T039 unblurred frames. Readings: σz/σx, and the fraction of light below the face row, compared with the experiment. The option (or the O1–O2 interval) consistent with those frames is used for all later frames.
- **Use:** later-time σz is reported under the selected convention and under both bracket ends. Later-time agreement is not used to choose.

## T043 emission-height decomposition declared 2026-11-26 ~20:20 (UTC+8), diagnostic only, before any result
- **Question:** why the model's band-b emission sits in the first ~10 µm above the face until about 50 ns, while the experiment's lifts about 100 µm within 30 ns. Is the near-wall dense layer too bright, or the lifted plume too dim?
- **Tool:** scripts/emission_layers.py, which uses the imaging's native-cell transfer with self-absorption. Outputs, per snapshot ≤ 200 ns:
  - emission height percentiles;
  - the fractions from z < 10, 10–50 and > 50 µm;
  - the line/continuum split in the near-wall layer;
  - axial T, ρ, Y, n_e profiles.
- **Runs:** T031 high_v1rs/it2, T039 high_wf/it2, T026 high_thin_G0/it2.
- **Use:** the result only identifies the layer and the emission channel. Any physics change it suggests is declared separately, before implementation.

## Continuum charge states in the imaging (v2.1 imaging fix) declared 2026-11-26 ~22:50 (UTC+8), before any re-imaged result
- **Defect:** forward.band_image builds the continuum (Kramers ff+bf, ∝ z² n_e n_z) from the ions with z = 1–3 only, through the pop-table fields nion_z1..3. The EOS carries Cu up to z = 5 and N/O up to z = 4. The laser absorption (props.alpha_at) and the radiative loss (NEC) already sum over every charge.
- **Size, from the EOS (Y = 1):** the continuum is understated by ×17 000 at (0.02 kg/m³, 140 kK), ×56 at (0.2, 100 kK) and ×4.9 at (1.5, 90 kK); the error is ≤ 1.1 below 60 kK. T043 shows the plume above the face at 50–135 kK during and just after the pulse, so the lifted hot plume has been rendered too dark.
- **Fix:** pop.bin carries nion_z1..5 (props.pop_fields), and band_image sums every nion_z it finds; old tables give the old result. The solver inputs (eos.bin, opt.bin) are unchanged, so no simulation is repeated, only re-imaged.
- **Use:** this is a correctness fix, adopted whatever the outcome. All high-fluence production runs are re-imaged (image_v2c) and reported against the old images.
- **Known companion defect, declared separately (v1u):** the Cu charge ladder stops at a bare Cu⁵⁺ (Q = 1), and the table ceiling is 150 kK. At 100–140 kK in the low-density plume, 15–69% of the Cu sits in that top stage, and the NIST IPs of Cu VI–IX (103–198 eV) are missing energy sinks. The plume temperature is therefore probably overestimated. v1u extends Cu to Cu IX (bare Cu X), with NIST levels where available and the ground level otherwise, and raises the table ceiling to 3×10⁵ K. It requires new tables and new simulations. It is declared now and run after the imaging fix.
- **v1u implementation (2026-11-26 ~01:50 UTC+8 on 11-27, before any v1u run):**
  - Table config configs/tables/v1d.yaml: numerics.eos_stages {Cu: 9}, with the log10 T spacing of v0 extended to 2.99×10⁵ K.
  - mixture.species uses the NIST levels file of a stage when it exists, otherwise the ground level only (nist_io.read_ground_level, g = 2J+1), which is a lower bound on Q.
  - scripts/fetch_nist.py now requests the Cu VI–IX levels.
  - EOS check, Y = 1: e(0.02 kg/m³, 140 kK) goes from 4.3 to 8.0×10⁸ J/kg (Z̄ 4.69 → 6.58); e(0.2, 100 kK) rises 7%; at 1.5 kg/m³, 90 kK, and everywhere below 60 kK, it is unchanged. The change is therefore confined to the hot low-density plume.
  - Runs (T045): v1rs high and the waveform scenario, seeded as T039, on tables v1d, imaged with v1d.
  - Use: a completeness fix, adopted whatever the outcome.

## Supervisor feedback 2026-11-27 and T046 near-wall resolution test, declared 2026-11-28 (UTC+8), before any result
- **Feedback:** the morphology after 150 ns is good. The remaining problem is the early (0–150 ns) plume, which hugs the wall and is too low. The supervisor's hypothesis is that the splashed molten Cu is not coupled to the plume (paper Fig. 4: the spatter top coincides with the plume bottom).
- **Pre-computed checks (no run):**
  - Fig. 4e1, high fluence: the spatter top is ≤ 5 µm until 100 ns and 20 µm at 150 ns. The plume bottom is already 25–35 µm at 50–80 ns. The coincidence holds from about 150 ns to 450 ns.
  - With the model melt mass (≈ 12 ng; ≈ 100 ng if the crown is wide), the kinetic energy at 344 m/s is 0.7–6 µJ, against ≈ 190 µJ absorbed in the gas, and the melt moves at 344 m/s while the plume moves at km/s. The melt cannot lift the plume.
  - Treating everything below the measured spatter top as opaque, in object space before the blur, on T045 v1rs+v1u: no change at 0–80 ns (the spatter top is < 1 px). At 150–500 ns the centroid rises by 5–42 µm and σz by 2–4 µm, and L falls by 11–49%.
  - So the spatter can shape the plume bottom after 150 ns (a candidate improvement there), but it cannot produce the early lifted emission. This conclusion is shared by an independent analysis (desk assistant).
- **T046 (desk; the workstation is off over the weekend):**
  - The model's brightest early emitter is a 60–100 kK dense layer within about 10 µm of the face, which receives ≥ 99% of the laser energy within 3.5–6 µm, i.e. 3–6 cells of G0 (1 µm).
  - Test: a paired run of v1rs+v1u at Picard it0, G0 against G0w (0.25 µm cells in the first 20 µm, otherwise G0), to 320 ns.
  - Readings:
    - z50, f_lt10 and the near-wall T_5 and Tmax (emission_layers);
    - z90_abs (laser_deposition);
    - band-b L(t)/L(300) at 0–80 ns, σz and zc at 0–150 ns (D = 500 µm, Δ = 28 ns);
    - E_gas_abs(150 ns).
  - Decision rule:
    - If G0w moves the 0–80 ns readings by more than 20% (z50, f_lt10, L(t)/L(300)), the early discrepancy is at least partly numerical. Production then moves to near-wall-refined grids.
    - Otherwise the near-wall layer is resolved and physics must be added. The first candidate is the melt-surface-coupled vapour source (the vapour source rides on the deforming/rising melt, using the measured spatter-height curve as the only input), declared separately.

## Rim occlusion (crater + melt crown line-of-sight shield, imaging v2r) declared 2026-11-28 (UTC+8), before any production result
- **Physics:** the recoil pressure depresses the melt in the irradiated spot (a crater, as in the paper's "milk crown") and pushes a liquid crown up at its circumference. Seen from the side, the dense hot vapour layer inside the crater, below the crown top, is hidden by the liquid ring. The model starts its gas at a flat face (z = 0) and therefore shows that layer.
- **Inputs, none fitted to plume images:**
  - Shield height = crater depth + crown height. The crater depth is the model melt depth (source_meta melt_depth_mean_m, an upper bound on the depth of liquid that can be displaced). The crown height is the measured spatter-top height of paper Fig. 4e1 (shadowgraphy; data/exp/paper/spatter_top_fig4e1.csv, read visually, ±5 µm), on the plume-image clock.
  - Shield half-width: bracket between the model melt radius (configs/imaging/v2_rim.yaml) and 60 µm, a wide crown (v2_rimw.yaml).
- **Implementation:** native-grid transfer. Pixels with z < shield height and |x| < half-width are set to zero in object space, before the defocus blur.
- **Pre-computed bracket (T045 pixel frames, hiding the bottom 10.7 µm row over the full width):** L(t)/L(300) at 0–50 ns falls by 2.0–3.5× (at 30 ns: 4.61 → 1.93, exp 1.00), and the centroid rises by 5–17 µm.
- **Use:** a geometric completeness fix bracketed by its two ends; reported at both ends. It is not tuned. If adopted, v2r applies to all frames.
- **Also noted:** the independent analysis (desk assistant) ranks absorption-front detachment (laser-supported detonation) and delayed recombination (non-LTE, over-ionization during the pulse) as the leading physical candidates for the early height and brightness. T042 found no detachment with the avalanche model; T046 tests whether the 1 µm grid anchors the absorption front.

## Absorption-front diagnostic (T049) declared 2026-11-29 (UTC+8), diagnostic only
- **Question:** why the laser stays at the wall. The experiment's emission core is at 150–220 µm by exp 20–30 ns; in the model ≥ 99% of the laser is absorbed within 6 µm of the face.
- **Tool:** scripts/absorption_front.py, which reads the solver's own opt table alpha1064 (LTE). Per snapshot ≤ 120 ns, on the columns r = 0, 5, 10 µm, it gives:
  - the optical depth from the top, and the τ = 1 height;
  - the optical depth above 20 µm, split into Cu and air;
  - the state of the upper plume (T, ρ, n_e, Y);
  - the coefficient it would need for τ ≈ 1 over its own length (α_need = 1/L).
- **Smoke result (low-res cloud run, before any production result):**
  - In the upper plume T ≈ 50 kK, ρ ≈ 0.01–0.04 kg/m³, n_e ≈ 4×10²³–1×10²⁴ m⁻³, so α ≈ 1–10 m⁻¹, against α_need ≈ 6–9×10³ m⁻¹.
  - τ above 20 µm is 0.003–0.008.
  - So in LTE the upper plume is about 10³ times too transparent for a detached front. Inverse bremsstrahlung scales roughly as n_e n_i T^-3/2, so a detached front at 100–200 µm needs either about 30–100× more mass aloft (n_e ~ 10²⁵) or a much colder, denser upper plume.
- **Runs (workstation):** T045 high_v1rs_u it2 and high_wf_u it2; the T048 G0w runs when they are ready.
- **Use:** this decides which physics is examined next. Candidates, each to be declared separately before implementation:
  - (a) more mass aloft early: ejecta fragments or explosive evaporation of the melt feeding the plume, using measured masses only;
  - (b) non-LTE effects that raise the absorption at a given density (frozen ionization) or that delay recombination;
  - (c) neither — the experiment's lifted core is not laser-driven, and the gap lies in the emission or the hydrodynamics instead.

## T049 result and T050 emitter budget, declared 2026-11-29 (UTC+8)
- **T049 (T045 production, r = 0):**
  - During the pulse the τ = 1 height is 0.5–1.5 µm. τ above 20 µm is 0.002–0.008, of which Cu 0.001–0.004 and air 0.001–0.003.
  - Upper plume: T 30–60 kK, ρ 0.008–0.06 kg/m³, n_e 1.6×10²³–1.7×10²⁴ m⁻³, α 0.3–20 m⁻¹, against α_need 5×10³–3×10⁴ m⁻¹.
  - Conclusion: in LTE, with the model's mass distribution, a detached absorption front is impossible by 3–4 orders of magnitude.
  - The earlier VUV estimate (2026-11-25) bounds radiative pre-ionization at a few µJ (model E_rad ≤ 6 µJ by 80 ns). That is too little to raise n_e aloft by about 30×.
  - So the experiment's lifted early core is either not laser-driven at all, or needs a different emitter budget aloft.
- **T050 (diagnostic):** scripts/emission_species.py gives the thin band-b power by emitter (Cu I, Cu II, N I/II, O I/II, Ar, continuum) and by layer (z < 10, 10–50, > 50 µm) on the T045 production runs to 150 ns.
  - Smoke result: at 50–70 ns the near-wall layer gives 5–20× the band-b power of the region above 50 µm. Every layer is a mixture of Cu II lines (~30–55%), Cu I lines (~20–35%) and continuum (~15–50%), with N II ≤ 9% aloft.
- **Use:** this identifies what the lifted core would have to emit. It is followed by a pre-registered sensitivity test of non-LTE ionization (ionizing-plasma lag, which raises the Cu I/II line emission of a hot, under-ionized upper plume), declared separately.

## Ionization lag (imaging bracket v2n, T051) declared 2026-11-29 (UTC+8), before any production result
- **Basis (Lotz rates, registry lotz_a_cu with NIST IPs):**
  - Upper plume (30–60 kK, n_e 2×10²³–1.5×10²⁴ m⁻³, from T049): the collisional ionization times are Cu II→III 0.25–120 ns, Cu III→IV 21 ns–260 µs and Cu IV→V ≥ 3 µs, against a dynamic time of about 30 ns.
  - Near-wall layer (90 kK, 5×10²⁵ m⁻³): Cu III→IV takes about 0.04 ns, so LTE holds there.
  - LTE puts the upper-plume Cu at Z̄ ≈ 3–4.7, which it cannot reach in time.
- **Bracket:**
  - Cells where n_e(LTE)·S_III→IV(T)·t_dyn < 1 take their populations from charge-capped imaging tables v1d_cap2: Cu ladder stopped at Cu III, Cu III partition function set to its ground level.
  - Other cells keep LTE.
  - t_dyn ∈ {10, 30, 100} ns (configs/imaging/v2n_t*.yaml).
  - Effect at fixed state: Cu II rises ×5 at 35 kK, ×30 at 45 kK and ×750 at 60 kK (Y = 1, plume densities).
  - Imaging only: the solver EOS and energy are unchanged, so this is an emission-side bracket. If it matters, a kinetic ionization model in the solver follows, declared separately.
  - The Lotz a for the Cu III 3d shell is taken equal to the registered 4.5×10⁻¹⁴ cm² eV² (Lotz's value for most subshells; factor ~1.5 uncertainty).
- **Smoke test (9×21×3 tables, too coarse to judge):** total L changes by 1–2%.
- **Readings:**
  - Band-b L(t)/L(300), σz and zc at 0–150 ns, and from 300 to 730 ns (D = 500 µm, Δ = 28 ns, with and without the rim shield);
  - the emitter budget above 50 µm (emission_species with --cap-tables).
- **Use:** a physics bracket. It is not adopted unless a kinetic model in the solver reproduces it.

## S4 vs Fig. 3d time-base consistency (data only) declared 2026-11-29 (UTC+8), before computing it
- **Fact:** the plume images (S4; image intensifier with its own delay-generator chain) and the shock (Fig. 3d; fs pump–probe with another chain) need not share t = 0. Δ = 28 ns aligned the model to Fig. 3d only.
- **Test (experiment only, no model):**
  - The luminous source must lie inside the shock. Blur cannot move light further than the disc radius R = 0.436·D, so a lower bound on the source top is thr_top(above face) − R.
  - Find the clock offsets δ (S4 label + δ = Fig. 3d time) for which this bound stays ≤ the Fig. 3d shock radius, interpolated, at every S4 frame with t ≤ 150 ns.
  - D ∈ {475, 500} µm, from the calibration. Face row 68.
- **Use:** δ_min > 0 means the S4 frames are later on the physical clock than their labels relative to Fig. 3d. That would be reported to the user as a question for the authors, and model–S4 comparisons would be shown at Δ_S4 = 28 + δ as a declared bracket.

## Crater + crown collimation (v1x, T052) declared 2026-11-30 (UTC+8), before any result
- **Observation (robust to the face row):** at exp 20–80 ns the experimental plume is narrow and tall (σx 113–131, σz 92–148 µm). The model, v1rs+v1u on G0w with the shield, is wide and short (σx 127–154, σz 73–89 µm).
- **Mechanism:** the recoil-pressure crater and the melt crown around it (paper: "milk crown", Fig. 4e1 spatter top) form a cup that confines the early lateral expansion of the dense vapour and turns it upward.
- **Implementation (solver build v1x):**
  - The z = 0 face of the domain is the crater floor.
  - The solid region is (r ≥ R_c and z < D) or (R_c ≤ r < R_c + W and z < D + h(t)).
  - D = model melt depth (source_meta melt_depth_mean_m), R_c = model melt radius (melt_radius_m), W = D (declared, not tuned).
  - h(t) = the measured spatter-top height (data/exp/paper/spatter_top_fig4e1.csv) on the solver clock, t_model = t_exp + t0_offset_shock.
  - Solid cells mirror the nearest fluid cell across the nearest wall face with the normal velocity reversed (reflective wall; PLUTO internal boundary). They are transparent to the laser, which reaches the unchanged target-surface model. No new parameter.
  - Known limitations: static rim of depth D from t = 0 (an upper bound on the early confinement); mass and energy that enter wall cells are not booked.
- **Runs (T052, workstation):** v1rsx_high (= v1rs+v1u + walls) on G0w, seeded as T048. Compare with T048 high_u_G0w. Imaging v2r and v2rw (shield), Δ = 28 ns, D_defocus = 500 µm.
- **Readings:**
  - σx, σz and L/L300 at exp 0/20/30/50/80/150/300/500/730 ns;
  - the shock log-RMSE at Δ = 28 ns and at the best Δ;
  - emission_layers z50/z90.
- **Use:** adopted only if it moves the early σx down AND σz up toward the experiment without spoiling ≥ 150 ns (σx within ±10%, L730/L300 not worse by more than 0.05) or the shock (log-RMSE ≤ 0.10). Otherwise it is reported as a tested-and-rejected mechanism.

### 2026-11-30: T052b waveform member (declared before any T052 result)
- Same as T052 but with case v1rswfx_high (the waveform scenario of v1rswf plus crater/crown walls), as the T048 pair high_u/high_wf. Comparison reference: T048 high_wf_G0w. Same adoption rule. It is only a robustness check: it decides nothing alone, and if it disagrees with T052 the more conservative conclusion counts.

## Evaluation window amendment (user / paper author, 2026-11-30), declared before any T052/T052b result
- The author says the S4 frames before 80 ns may not be stable. The research target remains the plume's wall-hugging shape and its height.
- **Primary window for T052, T052b, T053 and later mechanisms:** S4 frames with 80 ≤ t ≤ 300 ns (plume clock, Δ = 28 ns).
  - Height: σz.
  - Wall-hugging: the aspect ratio σz/σx (face-row independent).
  - Secondary, with the face-row bracket 60.4–69.3: the height of the brightness-weighted centroid and of the row-sum peak.
- **Frames < 80 ns:** still reported, but they no longer enter any adoption decision. This replaces "early σx down AND σz up" in the T052 rule.
- **New T052 adoption rule:**
  - Over the primary-window frames, σz and σz/σx both move toward the experiment, on average and in at least 2/3 of the frames.
  - No spoiling: ≥ 150 ns σx within ±10% of the reference run; L730/L300 not worse by more than 0.05; shock log-RMSE ≤ 0.10.
  - The same rule holds for T052b (robustness member) and T053.

## T053 v1x bracket and convergence (declared 2026-11-30, before any T052 result)
- **high_xr_G0wr:** v1rsx_high on G0wr (0.5 µm radial cells to 30 µm; the wall is about 9 cells thick instead of 2). This is the radial convergence check of T052. If the primary-window σz or σz/σx differ from T052 by more than 10%, T052 is not converged and G0wr becomes the v1x grid.
- **high_xw_G0w:** v1rsxw_high, with the crown at the wide-rim radius (60 µm, the same single value as imaging v2_rimw) and the rest as T052. This is the wide end of the crown-radius bracket; T052 (crown at the melt radius) is the narrow end. Both ends are reported. If adopted, the bracket is reported, not a chosen radius.

## Long-time shock (T054) declared 2026-11-30 (UTC+8), before any far-field result. Diagnostic for the supervisor, not a fit
- **Request:** the paper author asked for the shock speed over a long time with the current best model: the initial speed, when it decays to the sound speed, and when it disappears.
- **Model:** T048 high_u_G0w (v1rs + v1u, G0w; the reported best model; the rim shield only affects imaging) for 0–800 ns as it stands.
- **Far-field continuation (solver build v1y = v1x + an optional remap start; identical without remap_in/):**
  - At the 800 ns snapshot the state is conservatively remapped by scripts/farfield_setup.py (mass, momentum, total energy, tracer mass) onto a piecewise-uniform grid of 30 mm × 30 mm. Cells are 10 µm up to 1.5 mm, 20 µm up to 4 mm and 40 µm beyond (FF). FFc doubles every cell, as a resolution check.
  - The run continues to 80 µs on the solver clock.
  - Switched off, because they are clocked from t = 0 or need the target model after 800 ns: the target source (SRC_ON), recondensation (COND_SIG), droplets (DROP_M), breakdown (BD_ON) and the crown. The face stays a reflecting wall. The laser has long ended. Hydro, EOS and the thin radiation loss are unchanged.
  - The 800 ns snapshot must still contain the whole disturbance; the script checks this.
- **Definitions** (scripts/shock_long.py), along the axis and along the face:
  - Front: the outermost cell with p > 1.002 p_amb. For continuity with Fig. 3d, also p > 1.2 p_amb.
  - Peak overpressure Δp/p0: over [0.7 R, R].
  - Speed: local linear fit over 5 snapshots.
  - c0: isentropic, from the EOS table at the ambient state.
  - Mach number: both M_v = v/c0 and M_RH from Δp/p0.
- **Answers:**
  - Initial speed: the maximum front speed (p > 1.2 p_amb) and the speed at fixed times.
  - "Decays to the sound speed": M = 1.05, primary, with 1.1 and 1.02 also reported. A shock only approaches c0 asymptotically.
  - "Disappears": Δp/p0 < 0.01, primary (weak acoustic wave), with 0.05 and 0.02 also reported.
  - Times are given on the solver clock and on the plume clock (−28 ns).
- **Reliability:** if FF and FFc differ by more than 20% in a reported time, that time is marked resolution-limited. Δp at the far end is the quantity most sensitive to numerical dissipation.

## T055 radial-resolution control (declared 2026-11-30, after the T053 G0wr shock and before its images)
- **Observation:** T053 high_xr_G0wr (walls, 0.5 µm radial cells to 30 µm) gives a much faster axial shock than T052 on G0w: R(800 ns) 925 against 812 µm, log-RMSE 0.265 against 0.136. G0wr refines the near-axis plume as well as the wall, so this conflates wall resolution with plume resolution. The radial resolution of the base model was never tested; T046 only refined z.
- **T055:** v1rs_high (no walls) on G0wr, otherwise as T048 high_u_G0w (build v1x with CROWN_ON 0, which equals v1w).
- **Reading:**
  - If T055 differs from T048 by more than 10% in R(800 ns), the primary σz or σz/σx, then the base model is not radially converged, and G0wr becomes the comparison grid for every mechanism.
  - Otherwise the T053 G0wr change is a wall-resolution effect, and v1x is judged on G0wr.
  - Either way, no parameter is tuned.

## Crown breakup and crater-only split (v1x2, T056), declared 2026-12-01 (UTC+8), before any result
- **Why:** T052/T053 show that a rigid, permanent crown over-collimates. The shock is too fast, and the plume is too wide and tall after 300 ns. It gets worse with resolution.
- **Mass check:**
  - The model melt volume is π R_c² D = 1.4e-15 m³ (1.1e-11 kg), with R_c 9.57 µm and D 4.79 µm.
  - Spread as a sheet of thickness δ = V / (2π R_c h(t)) over the measured spatter-top height h(t): δ is 3–4.6 µm while h is 5–7 µm (t ≤ 90 ns, plume clock), 1.0 µm at h = 22 µm (130 ns) and 0.3 µm at 82 µm (300 ns).
  - The capillary breakup time τ_c = sqrt(ρ_l δ³ / σ) (ρ_l = cu_rho_liquid; σ = cu_surface_tension_liquid, newly registered) falls from about 500–800 ns to 83 ns at 130 ns and 12 ns at 300 ns.
  - So the sheet cannot survive beyond the time at which its age t − t_0 exceeds τ_c(t), about 110–130 ns plume clock, at h ≈ 15–20 µm. Above that the "spatter top" is a droplet cloud.
  - The drag of that cloud is negligible: the projected area of all droplets is 1e-10 to 4e-9 m² (4 µm to 100 nm drops) against about 3e-8 m² of plume cross-section. So two-way droplet drag is not pursued.
- **v1x2:** v1x with the crown wall removed at t_b. t_b is the first time with (t − t_0) ≥ τ_c(t), with t_0 the first nonzero h of the measured curve, computed by lipsim.batch from the curve and the source melt dimensions (no free parameter). The wall cells become fluid with their last mirrored state; the crater stays.
- **Runs on G0wr (the v1x grid, T053):**
  - T056a high_xb_G0wr: crown with breakup at t_b.
  - T056b high_xc_G0wr: crater only, h ≡ 0. This separates the crater's effect on the shock from the crown's; T052 already accelerates the shock at 100 ns, while the crown is only 5–7 µm high.
  - Bracket for T056a: t_b with σ ± 5% and the criterion at age = 3 τ_c. This is reported if T056a passes; one run is used per declared variant.
- **Adoption:** the PREREG primary-window rule (σz and σz/σx closer in at least 2/3 of the 80–300 ns frames) plus the no-spoil checks. The references are T055 (G0wr, no walls) for σx and L730/L300, and shock log-RMSE ≤ 0.10.

## Growing crater (v1x3, T058), declared 2026-12-02 00:xx (UTC+8), before any result (review_1202 N2, user-approved)
- **Why:** T056 shows the lift and the extra shock are locked in before about 120 ns. v1x imposes the final melt depth from t = 0, an upper bound on early confinement. All three independent analyses rank a time-dependent crater first.
- **v1x3:**
  - The crater depth D(t) and radius R(t) follow the 1D target model's own melt history in the same Picard iteration (lipsim.target.build melt_history.csv).
  - D(t) is the area mean over the rings molten by t of each ring's running deepest contiguous liquid layer, kept non-decreasing. R(t) is the outermost molten ring by t. The crown wall thickness is D(t).
  - Example (target it0, v1rs_high): D = 0.8 / 1.95 / 2.8 / 3.5 / 4.3 µm at 30 / 60 / 100 / 150 / 300 ns solver time.
  - No free parameter.
- **Runs (G0wr, reference T055):**
  - T058a high_xg_G0wr: growing crater, no crown.
  - T058b high_xgb_G0wr: growing crater plus the crown (measured spatter-top height) on the growing rim, removed at the capillary breakup time (as T056a).
- **Adoption:** the current PREREG rule against T055 (primary window plus no-spoil checks, shock log-RMSE ≤ 0.10).
- **Reported but not deciding:**
  - The detachment metrics (z10/z50/z90, vertical skewness, row-sum peak height, with the face-row bracket) for the experiment and every run.
  - The best-offset shock RMSE and the signed residuals.
  - The axial and surface shock radii.
  - The cumulative injected mass and energy (budget.csv).

### 2026-12-02 00:xx: T058c/T058d robustness members (declared before any T058 result; user asked for full overnight use of the workstation)
- **T058c high_xg_G0wrr:** T058a on G0wrr (0.25 µm radial cells to 30 µm). This is a radial convergence check. If T058a passes the rule and T058c differs from it by more than 10% in primary-window σz or σz/σx, or by more than 5% in R(800 ns), then T058a is not converged and cannot be adopted on G0wr alone.
- **T058d high_wfxg_G0wr:** T058a with the measured comparable waveform (as T052b). Reference: T048 high_wf_G0w; the base model is converged between G0w and G0wr (T055). Robustness only: it decides nothing alone.

## B2 upper-bound radiative-loss bracket (v2u, T059), declared 2026-12-02 07:xx (UTC+8), before any result (user choice)
- **Question:** could radiative loss from the hot Cu plasma, at its maximum thermodynamically allowed level, move the 80–300 ns height and wall-hugging toward the experiment? This is a falsification bracket, never adopted as a model.
- **Background:** the existing thin NEC (Cu I–II lines plus hydrogenic continuum) gives 1–5% of the deposited laser power. Cu III+ line emission is missing from the data, so the true loss is unknown between thin-NEC and the blackbody bound.
- **Definition (solver mode NEC_LIMIT = 2 or 3; 0/1 unchanged):**
  - Per radial column, over the Cu-rich cells (Y > 0.5): the thin loss L_thin = Σ 4π nec_thin Δz, and the thin-weighted temperature T_col.
  - The blackbody bound is L_bb = 2σ(T_col⁴ − T_amb⁴), two faces.
  - If L_bb > L_thin, every Cu-rich cell's thin loss in that column is scaled by f = L_bb / L_thin. The column then radiates exactly the blackbody bound, distributed like its thin emissivity.
  - Air cells keep the thin NEC; the existing floor and limiter are kept.
- **Variants:**
  - **UB-a** (NEC_LIMIT = 2): all radiated energy leaves the gas (maximum cooling).
  - **UB-b** (NEC_LIMIT = 3): half of the extra loss (L_bb − L_thin)/2, the downward hemisphere, is deposited in the same column's dense cold layer. That is the Cu-rich cells below the column's emission-weighted height, in proportion to their mass. The rest escapes.
- **Runs:** base model v1rs_high on G0wr (as T055), 800 ns. Reference T055.
- **Reading (pre-declared):**
  - Radiation is a viable lever only if UB-a or UB-b moves the primary-window mean |Δσz| or |Δ(σz/σx)| toward the experiment by at least 25% of the T055 gap (|Δσz| ≤ 39 µm or |Δ(σz/σx)| ≤ 0.30).
  - Otherwise radiation is excluded as the main cause, and no full line-transport development follows.
  - The shock and late metrics are reported, not judged.

## v1x3b ring-wall fix and T060 confirmation (declared 2026-12-02 14:xx, before any v1x3b result)
- **Defect found:** v1x3 raised the whole outer surface (r ≥ R(t), z < D(t)) as D grows, deleting the gas of a layer up to 0.7 µm thick over the full 1.2 mm floor.
  - Domain mass drift: T058a −4.4e-12 kg, against T055 +4.7e-13 (equal to its net source) and T056b −1.5e-12.
  - Estimated swept air: π(1.2 mm)² × 0.7 µm × 1.2 kg/m³ ≈ 3.8e-12 kg, which matches.
- **v1x3b:** a growing ring wall only, R(t) ≤ r < R(t) + W(t) and z < D(t), with W = D, plus the crown on top for the breakup variant. The surface outside the rim stays flat at z = 0, so the swept volume is negligible (2πRWD ~ 1e3 µm³).
- **T060:** high_xgf_G0wr (crater only, v1x3b) on G0wr. If cores allow, also high_xgf_G0wrr for convergence.
- **Rule:**
  - T058 is not adopted on its own; T060 decides with the same PREREG rule against T055.
  - Additional requirement: domain-mass drift beyond the net source must be ≤ 2e-13 kg; T055 shows 0.
  - Agreement with T058a is reported.

## v1x4 conservative walls; T060 runs on v1x4 (declared 2026-12-02 15:xx, before any v1x4 production result)
- **Why:** the v1x mirror wall is not mass-conservative. In the cloud smoke runs at 44.5 ns, 24–43% of the evaporated Cu is lost (DECISIONS 2026-12-02 15:xx). v1x3b is superseded before it was dispatched.
- **v1x4 (numerical change only, no physics parameter):**
  - Solid cells are PLUTO internal-boundary cells (INTERNAL_BOUNDARY + INTERNAL_BOUNDARY_REFLECT). They get no hydro update. After reconstruction, every fluid/solid face gets the exact mirror state (pluto/lip/plm_states.c), so no mass, tracer or energy crosses a wall of any thickness. The upstream mirror fill corrupted walls thinner than NGHOST = 3 cells and is fixed in pluto/lip/fluid_interface_boundary.c.
  - Conduction and Cu–air diffusion fluxes are zero across wall faces (adiabatic, Cu-tight, as the mirror cells effectively were). No laser, radiation or evaporation source is applied in solid cells.
  - A cell that becomes solid while the wall grows hands its mass, Cu, momentum and energy to the first fluid cell above it. A released cell keeps cold ambient air, so no Cu is created.
  - The growing ring (v1x3b geometry) is at least one radial cell wide.
  - Fix: Init() now zeroes every primitive; vx3 (COMPONENTS 3) had been left unset, which only mattered for the v1x4 wall cells.
- **Geometry:** unchanged from v1x (static), v1x2 (breakup) and v1x3b (growing ring).
- **T060 members:** high_xgf_G0wr (growing crater only) on v1x4. If cores allow, also the static crater (T056b geometry) and the static crown on v1x4, to re-measure what the mirror leak did to T052–T058.
- **Rule:**
  - The same PREREG adoption rule against T055.
  - |M_Cu − M_src| ≤ 1% of M_src at 100/300/800 ns, and the domain-mass drift beyond the net source ≤ 2e-13 kg.
  - Agreement with the leaky v1x/v1x3 counterparts is reported, not judged.

## T061: v1x4 robustness members of the growing crater (declared 2026-12-02 23:xx, before any T060/T061 image)
- **Members (build_v1x4, same physics as T060):**
  - high_xg4_G0wrr: radial convergence of the T060 main member;
  - high_xgb4_G0wr: growing crater plus crown, removed at breakup;
  - high_wfxg4_G0wr: measured waveform with the growing crater.
- **Use:**
  - The adoption of the growing crater (T060 high_xg4_G0wr against T055, current rule) also requires that the G0wrr member gives the same verdict on the primary-window criterion. If the two disagree, the result is "not converged" and is not adopted.
  - xgb4 and wfxg4 are reported, not judged. Same Cu-closure checks as T060.

## R1 metric-consistency audit (declared 2026-12-03 07:5x, before computing it; diagnostic, does not change the adoption rule)
- **Finding that motivates it** (scripts/sigma_reach.py on T060 xg4, high defocus):
  - The model frame has every pixel row above the face (face = bottom row). The experimental S4 crops have the face at row 68 of 81, so 12 rows (~130 µm) lie below the face.
  - With the model's frame geometry, no source reaches σz = 148 µm: a uniform source 100–300 µm tall centred 250 µm up gives at most ~126 µm. A near-face dark gap up to 100 µm raises the model σz by only 2–6 µm.
- **Audit:** recompute the experimental σz, σx, σz/σx and L with the same frame_metrics, on the experimental frames cropped to the rows at and above the face row. Use the transferred row 68 and both bracket ends (60.4, 69.3), so the experiment and the model see the same vertical window.
- **Use:**
  - Reported next to the current values. The adoption rule and all earlier verdicts stay as declared.
  - If the cropped experimental σz falls by ≥ 15 µm, the comparison window is a first-order systematic. A matched-window metric would then be proposed for future pre-registrations; it would not be applied retroactively.

## 1203 review: secondary metrics, T063 and E1 (declared 2026-12-03 08:xx, before the pending images of T060 xc4/x4, T059 UB-b and T061)
- **Secondary metrics, reported for every image set and not judged:**
  - the σz increment σz(300) − σz(80) (experiment +3 µm);
  - the absolute σz error at 80 ns;
  - the near-face trough depth: the minimum of the column-integrated vertical brightness profile between the face and the peak, divided by the peak, on the unblurred and the blurred frame;
  - the band-b species split by height (Cu I / Cu II / continuum; z < 50 µm against above).
- **T063, sunk growing crater (v1x4 build, no code change other than the geometry switch):**
  - solid where r ≥ R(t) and z < D(t), with the T060 melt history, no crown; swept gas is handed up conservatively;
  - in imaging, the face knife edge is at z = D(t) outside the crater; the rim shield is as T060;
  - G0wr, 16 ranks, judged with the same rule against T055 and reported against T060.
  - If its mean σz is lower than T060's by more than 8 µm, T060's gain is declared partly a coordinate-lift artefact, and the sunk crater, if it still passes, becomes the reference geometry.
- **E1, S4 PSF calibration (instrument model):**
  - Only the experimental frames at 0, 20 and 30 ns are used, with Δ = 28 ns, against T060 xg4's unblurred frames.
  - Candidate PSFs:
    - uniform disk R = 218 µm (current);
    - Gaussian core + exponential halo with the same σx(730) = 110 µm constraint;
    - an elliptical disk (R_x, R_z).
  - The candidate that best matches the early σx, σz and below-face fraction (equal-weight relative error) is selected, then fixed. If no candidate is within 10% on all three, the instrument model is declared unresolved and the early-window results are reported as instrument-limited.
  - Every later verdict is reported under the current and the selected PSF. The adoption rule itself is unchanged.

## T063 withdrawn before any production run (2026-12-03 08:xx)
- **Cloud smoke** (sm_x4sg, 45 ns): Cu −0.27%, no NaN. But the sunk geometry raises the outer surface over the whole floor as D(t) grows. Each new solid row hands a full row of ambient air to the row above, which sets off a pressure pulse and adiabatic cooling of the air on the wall to 200–213 K, below the table floor.
  - The result is 1.85 million ConsToPrim repairs and a collapsed dt.
  - The domain mass bookkeeping also gains 8.5e-14 kg per row (solid placeholder air).
  - This is an artefact of representing a sinking floor as a rising surface.
- **Why it is withdrawn, not fixed:** the two effects it was meant to test are covered or negligible.
  - The knife-edge lift is ≤ D ≤ 4.8 µm (< 0.5 px), negligible for σz.
  - The "sunk step against flat face" contrast is covered by comparing T060 xc4 (conservative static crater, a sunk geometry) with xg4, as Carbon itself proposed.
  - A physically correct sunk crater (fixed outer surface at D_max, receding floor, source at the first fluid cell) would need source-placement code. It is listed as a possible later item.
- The switch (CROWN_W < 0, case v1rsxgs) stays in the code and is marked not for production.

## E1 amended before any computation (2026-12-03 08:xx)
- The declared E1 would calibrate the PSF on the 0–30 ns model frames. Those frames are where the model physics is least trusted, so that would turn a model error into an instrument parameter (a disguised fit). It is withdrawn in that form.
- **E1′:** the PSF is constrained only by experiment-internal or instrument information:
  1. the vertical edge response of the experimental frames at the face (the occluding target edge), using the 10/50/90% edge rows over 150–740 ns;
  2. σx at 730 ns;
  3. any instrument data the author can supply: the lens NA, the focus position, the raw bit depth, the face row and the ICCD–shadowgraph delay.
- A candidate PSF is admissible only if it reproduces (1) and (2) when applied to a source whose shape is free but confined inside the measured shock. If no admissible PSF reaches the 80 ns experimental σz with emission inside the shock, the early primary window is declared instrument-limited and reported as such.
- Until then every verdict uses the current PSF, as declared.

## Pre-ionisation bracket (v1y, T065) declared 2026-12-03 ~18:10 (UTC+8), before any v1y hydro result (the cloud smoke was at 28 ns, still identical to v1x4)
- **Why:** the E4 diagnostic (T064, reading rule declared in review_1203 §3.5 before it ran) gives a minimum ne_req/ne over 30–110 ns of 3.78 (T060, r < 10 µm), 6.91 (T060, r < 30 µm), 4.27 and 7.85 (T055). All are below the declared threshold of 10, so the rule calls for a pre-ionisation bracket.
  - The layer that reaches the minimum is the shocked air just above the Cu contact: it rises 50 → 150 µm over 37–75 ns, at T ≈ 2–3.5 eV and LTE ne ≈ 0.6–1.5e25 m⁻³.
  - In the model the plume stays optically thin to 1064 nm (τ_total ≤ 1.03, τ = 0.1 reached within 4.4 µm of the face), so the laser deposits at the face.
- **Model (build v1y; lip_tables/preion.txt; cases v1rsxgp{3,10}_high = v1rsxg + plasma.preion_k):**
  - While the pulse is on (t < t_peak + 1.5 FWHM, the v1m window), cells with Y < 0.5 and p > 1.2 p_amb ("shocked air") have n_e multiplied by K. The 1064 nm absorption is therefore α_LTE × K² (inverse bremsstrahlung, α ∝ n_e² at fixed T).
  - The absorbed energy is heat. The extra ionisation energy is not stored. This is a declared simplification: it overstates the heating by at most K·n_e·χ_N ≈ 10 × 1.5e25 × 14.5 eV ≈ 0.35 MJ/m³ per absorbing cell, below the shocked-air internal energy at 2–3 eV.
  - After the pulse, LTE as before. Nothing else changes.
- **K values:** K = 10, the declared threshold and the ceiling of "modest pre-ionisation"; and K = 3, the dose response. K is a bracket, never fitted. Neither member can be adopted as physics.
- **Declared readings:** base T060 high_xg4_G0wr, same imaging (image_v2r_t28, metrics_b_sa_high), the same adoption-rule metrics.
  - **(a) Absorption front:** for K = 10, the power-weighted absorption height of the laser (laser_deposition z_abs_um; T060: 2.9–3.3 µm) exceeds 100 µm at some time in 50–80 ns. If not, the bracket did not make a detached front. Then the route is **excluded** at this level whatever the images show.
  - **(b) Reach:** if (a) holds but σz(80 ns) rises by < +10 µm against T060, or |Δσz| over 80–300 ns does not improve, the route is **excluded as a cause of the σz gap**.
  - **(c) Reachable:** if (a) holds, |Δσz| and |Δ(σz/σx)| improve against T060, and the no-spoil checks pass (σx after 150 ns within ±10%, L730/L300 not worse by more than 0.05, shock log-RMSE ≤ 0.10), then a physical pre-ionisation model (VUV photo-ionisation of the shocked air by the Cu plume) is declared separately before it is run. That model is the candidate for adoption, not K.
  - Also reported, not judged: the secondary metrics (the 80–300 ns σz increment, the 80 ns absolute error, the trough depth), the Cu I / Cu II split, the coupled gas energy at 85 ns against T060, and the K = 3 dose response.
  - The Fig. 3d shock is a consistency constraint, as before. A K that wrecks the shock is reported as such.
- **Conservation:** the same Cu and domain-mass checks as T060 (≤ 1% and ≤ 2e-13 kg at 100/300/800 ns).

## E5: offline VUV photon and ionisation budget, declared 2026-12-04 ~23:10 (UTC+8), before any E5 code or computation
- **Why:** review_1204 §4.2 (unanimous). It is the parameter-free closure of the shock pre-ionisation hypothesis. The T065 bracket showed reachability, (a), but not the physical magnitude.
- **Input:** T060 high_xg4_G0wr it2 snapshots, solver 20–145 ns, every stored snapshot. Post-processing only, no hydro. The T065 K=3 snapshots are used only for part (iv).
- **Fixed physics inputs, frozen and committed as data files before the first run:**
  - N₂ and O₂ total photo-absorption and photo-ionisation cross sections on the Fennelly & Torr (1992) grid.
  - N and O atom photo-ionisation from Verner et al. (1996).
  - Cu emissivity: the same LTE Kramers free–free and free–bound expressions and NIST lines as `optics.props` (thin NEC), on the same EOS.
  - Rates:
    - three-body recombination α₃ = 8.75e-39 · T_e[eV]^-4.5 m⁶ s⁻¹;
    - dissociative recombination α_DR = 2e-13 · (300 K / T_e)^0.5 m³ s⁻¹ for N₂⁺ and O₂⁺;
    - three-body O₂ attachment k_att = 2e-42 m⁶ s⁻¹ (M = N₂, O₂), applied only below 1 eV.
  - No constant may change after the first result.
- **(i) Photon budget.** Two sources, photon energy grid 12.07–40 eV, resolved at the O₂ and N₂ thresholds and in the 12.07–13.62 eV O₂ window:
  - (UB) every cell with Y_Cu > 0.5 that faces air radiates as a blackbody surface B_ν(T) over its outward hemisphere. This is the absolute upper bound.
  - (LTE) j_ν = κ_ν B_ν from the Cu emissivity, with Cu self-absorption along each ray.
  - **Transport:** straight rays in the axisymmetric domain, attenuation exp(−∫ Σ n_i σ_i ds) through the local air composition, no scattering, no re-emission.
- **(ii) Electrons.** Per air cell (Y_Cu < 0.5):
  - The source is S_ph = absorbed photons × ionisation branching.
  - The excess Δn_e follows dΔn/dt = S_ph − Δn·(2α₃ n_e,LTE² + α_DR n_+ + ν_att), integrated in time over the snapshot sequence, starting from Δn = 0 at 20 ns.
  - Outputs:
    - K_eff = 1 + Δn/n_e,LTE;
    - the extra 1064 nm absorption coefficient α_IB(n_LTE + Δn) − α_IB(n_LTE), using the solver's own inverse-bremsstrahlung expression;
    - its column τ_extra along the beam (r ≤ beam 1/e² radius) in air cells above the Cu contact.
  - The static re-computed absorption height z_abs′ comes from the T060 deposition plus the extra α, power-weighted as in laser_deposition.py.
  - Also reported, not judged: a run with α₃ × 0.1, as a conservative case for Δn.
- **(iii) Heating.** The map of re-deposited VUV power per volume.
  - Report the energy re-deposited in air within 100 µm of the contact over 40–100 ns, against the energy needed to raise that air to the T at which Saha n_e reaches the E4 ne_req.
  - This is reported, not part of the gate.
- **(iv) Band-b source split** for T065 K=3 at solver 108 and 178 ns (plume 80/150): Cu lines, air lines (N II, O II, N I, O I) and continuum, with the Cu mass fraction overlaid.
- **Gate:** internal, no experiment data, evaluated on (UB) and (LTE) over solver 40–100 ns.
  - **Excluded at physical magnitude:** max τ_extra < 0.05 under (UB). The shock pre-ionisation hypothesis is closed.
  - **Open:** max τ_extra ≥ 0.2 under (UB) or (LTE), or z_abs′ − z_abs ≥ 20 µm. Then the coupled zero-parameter multigroup model T066 (analysis_1204_carbon §4.2) is declared and **shown to the user before it runs**.
  - **In between (0.05 ≤ τ < 0.2):** reported to the user as inconclusive. Nothing runs automatically.
- **Checks:** the photon-number closure (emitted = absorbed in air + escaped + absorbed by Cu) is within 1% per snapshot. Under (UB) the result is insensitive to the ray count (doubling it changes max τ_extra by < 10%).

## E6 Phase A: upper bound on non-LTE lower-level populations of the band-b Cu I lines, declared 2026-12-05 ~19:50 (UTC+8), before any E6 code or image
- **Why:** review_1204 §2.4 (Carbon). The model has no near-face dark gap at 150–300 ns, and the experiment's core is detached.
  - Cu I 510.555 nm has a metastable lower level, 3d⁹4s² ²D₅/₂ at 1.389 eV. It has no allowed radiative decay. In the cooling near-face vapour stem this level can stay overpopulated relative to LTE, which raises the line's self-absorption where the gas is coolest.
  - The other band-b Cu I lines, 515.324 and 521.820 nm, have the 4p ²P° lower levels (3.79/3.82 eV). These levels are radiatively trapped through the optically thick 324.7/327.4 nm resonance lines and may also be overpopulated.
  - Imaging so far uses LTE populations with self-absorption.
- **Model (imaging only, no hydro):** for every Cu I line in band b with E_l > 0, every cell gets the absolute upper bound n_l = g_l · n_Cu0/Q_Cu0. This is the T → ∞ statistical-weight limit relative to the LTE ground-state density.
  - The upper level stays LTE, n_u = g_u · n/Q · exp(−E_u/kT).
  - Opacity and source function follow from n_l and n_u: κ ∝ n_l (1 − n_u g_l/(n_l g_u)), and S = 2hc²/λ⁵ / (n_l g_u/(n_u g_l) − 1). The thin emissivity is unchanged.
  - These lines are always transferred exactly, not added thin.
  - Cu II and air lines stay LTE.
  - Free parameters: none. It is a bound, not a model, and cannot be adopted.
- **Run:** T060 high_xg4_G0wr it2, imaging v2r (rim, native transfer, Stark) at +28 ns, the same gain rule, PSF and metrics as the T060 primary rim.
- **Readings:** primary window 80–300 ns, against T060 under the current PSF.
  - **Primary:**
    - the dark-gap morphology at 150–300 ns: the self-absorbed peak lift (peak_lift.csv), against the experimental lower bound and against T060's 18/20;
    - the face/peak brightness ratio;
    - the centroid height zc.
  - **Secondary:** mean |Δσz| and |Δ(σz/σx)| over the 8 primary frames.
  - **No-spoil:** σx after 150 ns within ±10% of T060; L730/L300 not worse than T060 + 0.05. The shock is unchanged by construction.
- **Rule:**
  - **(A0) Excluded at physical magnitude:** under the bound, the peak lift changes by < 10 µm in median over 150–300 ns, AND the face/peak ratio changes by < 10% relative, AND mean |Δσz| changes by < 3 µm. The mechanism cannot shape the image, so Phase B is not done.
  - **(A1) Open:** any of the three changes by more than its threshold in the direction of the experiment. Then Phase B, a collisional-radiative Cu I model with cited electron-impact and quenching rates and time-dependent populations along the flow, is declared separately and **shown to the user before it runs**.
  - **A change only away from the experiment:** reported. The mechanism cannot help, and Phase B is not done.
- **Caveat** (review_1204 §3, R1): part of the early-window σz gap is instrumental. The reading therefore rests on 150–300 ns morphology. The 80 ns σz is reported only.

## E1′b: offline image and metric audit, declared 2026-12-05 ~22:50 (UTC+8), before any of it is computed (review_1205 §3)
- **Status:** a bound and audit only. The declared primary metric (8 frames, 80–300 ns, metrics_b_sa_high, R = 218 µm, current face row), the adoption rule and every past verdict are unchanged. Nothing here re-opens an adoption decision.
- **(a) Face registration:**
  - Find the face row in the high-fluence S4 frames from the t = 0 occluded step: the row where the vertical profile through the core column crosses 50% of the step (lower50), with the 10/90% rows. The result is a bracket. The transferred bracket of rows 60.4–69.3 is kept as an outer bound.
  - Report zc and peak lift of experiment and model re-referenced to the face, as ranges over the bracket.
- **(b) PSF / defocus range:**
  - Admissible disk radii R are those for which T060's σx at 0 and 730 ns, and the face edge 10–90% width, match the experiment within the noise-truncation uncertainty. The model metric is evaluated with the experiment's own noise threshold.
  - σz at 80–300 ns is not used to choose R.
  - Re-score mean |Δσz| and |Δ(σz/σx)| at the ends of the admissible range. Report it.
- **(c) Ghost lobe:**
  - **Declared criteria.** Light is an artefact (acausal) if it lies above the causal horizon z > R_shock(t) + R, with R_shock from Fig. 3d. It must also persist at a fixed position (±2 px) in ≥ 5 frames, at ≥ 5% of the frame peak, and be separated from the plume by a valley at ≤ 70% of the lobe level.
  - If confirmed, report experimental σz and σx with the acausal rows set to the background, next to the declared values (secondary).
- **(d) Matched metrics:**
  - T060 metrics recomputed with the experiment's per-frame noise and threshold (from metrics_high.csv). Secondary.
  - The unclipped L_radiance trend, next to the 8-bit L. Reported.
- **(e) T068 late-tail note:** E6 bound metrics at 450–740 ns, reported as "at most this much" and never as an improvement.
- **Output:** one audit table plus a figure in the final report. No verdict is changed. If (a) or (b) is unresolved (bracket too wide, PSF wings unresolvable in 8-bit JPEG), say so; that is an acceptable result.

## P1 polish: bug fixes and completeness, declared 2026-12-06 (UTC+8) before any rerun (review_1206)
- **Nature:** corrections, not mechanisms.
  - **Bug fixes (I1–I6, S1–S8, P1 in review_1206):** adopted regardless of the direction they move any metric. The legacy paths stay available (`spectral: v2`, no trace_linear, and so on) only to reproduce the old numbers.
  - **N1 (complete Cu line data):** the completeness item pre-declared in PLAN v3 §3.2 (v1, "Kurucz supplement"). Adopted as the new baseline regardless of direction. Both thin and trap NEC limits are rebuilt with it; the thin limit stays the hydro baseline, as in T060.
- **Unchanged:**
  - primary metric definitions (8 frames 80–300 ns, metrics_b_sa_high, R = 218 µm, current face row, clock +28 ns), gain convention and filter;
  - every past mechanism verdict. A mechanism rejected earlier is not re-opened by these fixes unless a new declaration is made.
- **Stage A:** T060/T061 it2 re-imaged with v3_rim. Reported next to v2r frame by frame: unblurred radiance, camera L, σx, σz, zc, peak lift.
  - **Acceptance checks of the new imaging:** pixelwise I_sa ≤ I_thin; profile-area convergence (du/5 changes the band radiance < 1%); the uniform LTE slab tends to B_λ·Δλ.
- **Stage B:** v1x5 build plus target and table fixes. The adopted configuration (v1rsxg_high, G0wr) gets a same-configuration Picard chain.
  - **Convergence:** target-model vs PLUTO absorbed energy within 10%, and vaporised mass within 10% between successive iterations. If this is not reached in 4 iterations, report the last two as a bracket.
  - G0wrr member at the converged iteration.
- **Stage C:** as Stage B plus complete Cu I–III lines (data: Kurucz gfall Cu I–III, frozen with SHA-256 under data/atomic/kurucz/; download only with user approval).
  - **Check:** NEC thin must be monotone non-decreasing in T at fixed ρ over 5–60 kK for Y = 1, or the remaining dip is reported with its cause.
- **Report:** final_report_S4.md is rewritten from Stage B (and C, if run) with review_1206 R1 and R2. Until then the current report is marked provisional.

## P1-ignition: declared 2026-12-06 ~19:30 (UTC+8); user approved 2026-12-06 ("同意启用 v1m"), before any v1m run on the P1 code
- **Finding (T070 it3, DECISIONS 2026-12-06):** with the cap fix S2, the bug-fixed LTE model does not ignite.
  - E_gas_abs is 4e-8 J vs 1.7e-4 J in T060; the peak gas T is 6.5 kK.
  - The shock reaches 270 vs 476 µm at 300 ns, against ~491 µm measured.
  - Cause: the Knight vapour at the capped surface (T_s = 7020 K) leaves at T_v = 4700 K with α1064 ≈ 3 m⁻¹. Before the fix, inner iterates at T_s = 10–11 kK (above T_c = 7800 K) gave T_v ≈ 7000 K and α ≈ 1e3–1e4 m⁻¹.
  - **Every earlier ignition in the project rested on this unphysical super-critical vapour state.**
- **Candidate already pre-registered and implemented:** v1m two-temperature avalanche breakdown (PREREG 2026-11-24; BD_ON; compiled in v1x5 with NTRACER = 2).
  - It was "inactive" in T024/T042 only because the bugged LTE source had already ignited the vapour.
  - Quasi-steady estimate with the code's own formulas: in the near-surface vapour (ρ ≈ 68 kg/m³, T_h = 4700 K) at 1–3 GW/cm², T_e = 8.2–9.3 kK and the ionisation e-folding time is 0.6–2 ns; at ρ = 5 kg/m³ it is 7–25 ns. So it can ignite within the pulse.
- **Run (card T071):**
  - case `configs/cases/v1rsxgbd_high.yaml` (= v1rsxg + `plasma.breakdown_2t`);
  - tables v1d_kz (Stage C baseline), plus a v1d_b member to separate the line-data effect;
  - same-configuration Picard from T060 it2 with the T070 criterion;
  - G0wr, with a G0wrr member at the converged iteration.
- **Reading rule, declared before results:**
  - **(i) Ignition:** at the converged Picard iteration, E_gas_abs(800 ns) ≥ 0.30 · E_inc(800 ns), AND the axial shock at 300 ns lies within ±20% of Fig. 3d (491 µm).
  - **(ii) If (i) holds,** v1m becomes part of the baseline (P1 model = v1x5 + v1d_kz + v1m). S4 metrics are then read with the unchanged primary definitions.
  - **(iii) If (i) fails,** v1m is insufficient. The model is reported as "no physical ignition path in single-T LTE + Knight source", and the user is consulted before any other mechanism (near-critical ablation source, seed-electron physics).

## P2-PE: near-critical ablation source, declared 2026-12-07 ~14:10 (UTC+8); user approved ("同意加入相爆炸") before any code or run
- **Why (DECISIONS 2026-12-07):** the bug-fixed model couples half the laser energy into the gas (85 vs 172 µJ). The shock is 0.87× T060, which is exactly E^(1/5). The deficit sits in the 2–7 µm near-face absorption layer.
  - The surface sits at the cap (0.9 T_c = 7020 K) for ~90 ns.
  - 12.9–15.5 µJ (33–37% of target-absorbed) of over-cap energy is discarded.
  - Physically this energy drives explosive boiling near 0.9 T_c (Miotello & Kelly 1999). The withdrawn T018 phase explosion (2026-11-19) injected the Knight state 21× above the choked flux and stalled.
- **Model (registry phase_explosion_v2_model, watson_exponent; no free parameter):**
  - **Mass:** where T_s is at the cap, m_pe = min(q_over / L_v(T_cap), ρ_sat(T_cap) · c_s(T_cap)), with L_v(T_cap) = L_v(T_b)·[(1 − T_cap/T_c)/(1 − T_b/T_c)]^0.38 (Watson).
  - **Ejecta state:** T_cap and ρ_sat(T_cap) (Clausius–Clapeyron, as the Knight source), with u = m_pe/ρ_sat ≤ c_s. There is no Knudsen-layer cooling: near-critical boiling is not free-molecular surface evaporation.
  - **Back pressure:** none is ejected where the wall-cell pressure ≥ p_sat(T_cap).
  - **Gas side:** mass and stagnation enthalpy e + p/ρ + u²/2 at (ρ_sat, T_cap), no direct momentum (as the Knight source, VMOM = 0).
  - **Energy:** energy beyond the sonic capacity stays booked as over-cap. Droplets are not modelled, so this is the vapour upper bound.
- **Runs (card T072):**
  - **PE + v1m:** v1rsxg + breakdown_2t + phase_explosion near_critical, tables v1d_kz.
  - **PE without v1m:** whether PE alone ignites.
  - **G0wrr** for the converged member.
  - Same-configuration Picard seeded from T071 C G0wr it5, with the T070/T071 criterion (absorption within 10% and mass change < 10%, max 3 iterations).
- **Reading rule, declared before results**, at the converged iteration or the bracket of the last two:
  - **(a) Adopt** PE into the P1 baseline if E_gas_abs ≥ 0.30 E_inc AND shock log-RMSE ≤ 0.10 (21 points, +28 ns), AND the no-spoil checks hold: σx ≥ 150 ns median within ±10%, and L730/L300 not worse than T071 it5 + 0.05.
  - **(b)** If (a) fails, report PE as tested and not sufficient. The P1 model without PE is then reported as the bug-fixed result, with the energy-coupling deficit stated. No further mechanism without the user.
- **S4 metrics** (scorecard_p1, frames) are reported for every member in every case.

## P2-rad (T076): self-absorbed Kurucz+NIST radiative-transport NEC, declared 2026-12-09 (UTC+8) before radius selection or any T076 run
- **Motivation (Phase 0 & T074 frozen-field findings, not a parameter fit):**
  - Paired NIST vs Kurucz `v3_rim_kz` imaging (`results/P1/scorecard_T071it5_v3_AB.md`) shows that adding 42,882 Kurucz Cu I–III lines under optically thin cooling (`nec_thin`) raises radiative cooling from 7.40 to 12.08 µJ over 90–300 ns, collapses the 300 ns emission denominator, and worsens `< 300 ns` saturation and `L(t)/L(300)` trend log-RMSE (`0.24 -> 0.36`).
  - The legacy `nec_trap` closure (`Ei == 0` removal only) removes only ~13–22% of Kurucz thin power on `T072 PE it8`, whereas exact conservative 3D axisymmetric ray transport (`T074`, `results/T074/rad_bench_PE_it8.csv`, static telescoping residual `<= 4.06e-15`; partial acceptance with Doppler residuals archived on the next targeted transport check) gives core escape ratios of `0.626, 0.518, 0.411, 0.398, 0.186, 0.212` (static) and `0.658, 0.546, 0.413, 0.401, 0.187, 0.213` (Doppler) at `50, 90, 150, 200, 328, 500 ns`, with small Doppler enhancement (`+0.5%` to `+5.4%`) and small cool-shell line re-absorption (`0%` to `4.3%`).
- **Radiative-transport NEC closure (`props.nec_esc(state, R_p)`):**
  - **Lines:** for every surviving line (`E_k < chi_z - (z + 1) * dchi_eV`) in the merged `nist+kurucz` line list (`Cu I–III`, `N/O/Ar I–II`), apply the volume- and angle-averaged uniform-sphere escape probability
    `beta(t) = (3 / (2 t)) * int_0^1 u [1 - exp(-2 t u)] du`
    evaluated across the line's normalized Voigt profile using a Voigt-HWHM-scaled, wing-converged quadrature (`2 * int_0^inf phi(nu) dnu >= 0.998` for all damping parameters `a_v`), with total radial optical depth `t(nu) = (kappa_line(nu) + kappa_c(nu_0)) * R_p`, where `kappa_line` includes stimulated emission once and `kappa_c(nu_0)` is the Kramers–Unsöld continuum opacity at line center.
  - **Damping policy:** use Kurucz radiative and Stark damping (`log_grad`, `log_gstark`) wherever present and non-zero; apply the Cowley (1971) Stark fallback strictly for entries with missing or zero Stark data (air lines plus 15 Cu II entries in the merged list).
  - **Continuum (Stage 1 approximation, explicitly labeled):** retain the existing bolometric free–free + free–bound continuum emission (`props.nec` continuum term) optically thin in Stage 1. At the six T074 representative states, continuum carries `11.6%, 8.0%, 3.0%, 2.2%, 0.9%, 0.6%` of thin NEC; cell-integrated continuum shares are reported alongside the radius check. Line overlap is verified on a matched wing-converged unified grid (`ovlp_noC <= iso`) and reported as an uncertainty rather than an empirical multiplier.
  - **Table storage & binary hygiene (`opt.bin:nec_trap`):** copy the exact `v1d_kz` table directory (`eos.bin`, `pop.bin`, and all other `opt.bin` fields bit-identical) and replace only `opt.bin:nec_trap` in `W m^-3 sr^-1` (PLUTO multiplies by `4*pi` under `NEC_LIMIT = 1`). Verify before launch: identical axes and SHA256 hashes of unchanged files, zero NaN/Inf, strictly positive `nec_trap > 0` at every grid node (avoiding PLUTO's automatic fallback from log to linear interpolation), recovery of `nec_thin` as `R_p -> 0`, pointwise monotonicity `0 < NEC_100 <= NEC_50 <= NEC_25 <= NEC_thin`, off-node log-interpolation check near ionization cutoffs, and full metadata (`R_p_m`, damping policy, hashes) in `manifest.json`.
- **Pre-registered radius-selection rule (benchmark-selected closure length `R_p`, frozen BEFORE computing the check):**
  - Candidate radii: `R_p ∈ {25, 50, 100} µm`.
  - On the saved `T072 PE G0wr it8` snapshots (`50, 90, 150, 200, 328, 500 ns`), compute the matched cell-by-cell core escape ratio `f_cell(R_p, t) = sum_{Y>0.5} j_esc(R_p) dV / sum_{Y>0.5} j_thin dV` using the exact same `Y > 0.5` mask, coarse `(20 × 24)` fields, and selected line list as the T074 static core rays, initially with continuum off. Separately report the full-grid, all-line, continuum-on production table estimate and cell-integrated continuum shares.
  - **Primary `R_p`:** the candidate in `{25, 50, 100} µm` with the smallest equal-weight RMS log discrepancy `sqrt(mean((ln f_cell(R_p, t) - ln f_ray_static(t))^2))` over `t ∈ {150, 200, 328, 500} ns`.
  - **Sensitivity (bracket) `R_p`:** the adjacent candidate in `{25, 50, 100} µm` with the next-lowest RMS log discrepancy (`25 -> 50`, `100 -> 50`, `50 -> argmin_{25, 100}`).
  - Report `50, 90 ns`, Doppler core rays, and a wing/grid refinement check; if reasonable wing or grid refinement reverses the ranking, report the two radii as a bracket.
  - Stage 2 recoupling uses the frozen-field Primary `R_p` only; Stage 1 camera images are never used to select `R_p`.
- **Stage 1 fixed-source matrix (3 members × 16 ranks = 48 cores, `G0wr`, `tstop = 800 ns`, `nec: trap`):**
  - `T076_PE_it8_R{primary}`: `v1rsxgpe_high`, tables `v1e_kz_R{primary}`, reusing bit-identical `T072/high_xg4pe_C_G0wr/it8/source` (SHA256-verified).
  - `T076_PE_it8_R{bracket}`: `v1rsxgpe_high`, tables `v1e_kz_R{bracket}`, reusing bit-identical `T072/high_xg4pe_C_G0wr/it8/source` (SHA256-verified).
  - `T076_C_it5_R{primary}`: `v1rsxgbd_high`, tables `v1e_kz_R{primary}`, reusing bit-identical `T071/high_xg4bd_C_G0wr/it5/source` (SHA256-verified).
  - Record admitted and suppressed PE mass (the live wall-pressure gate remains active), radiative power in clamped cells, and `E_rad_limited`. Image all three members with identical `v3_rim_kz --filters b` and the unchanged camera gain rule; report pre-gain `L_rad(300)` alongside normalized `L(t)/L(300)`.
- **Stage 2 recoupled PE adoption gates (applied only to a converged PE run at the frozen-field Primary `R_p`):**
  - **Ignition and shock:** at `800 ns`, `E_gas_abs / E_inc >= 0.30`; shock log-RMSE `<= 0.10` on the same 21 points at `+28 ns`.
  - **Late light & width:** unrounded `|L730/L300 - exp|` and `|tau_L(300–630) - exp|` no larger than `T072 PE it8`'s unrounded errors (~`0.021` and ~`13 ns`); `>= 150 ns` trend log-RMSE `<= PE it8` (displayed `0.22`); existing `±10%` median `sigma_x` guard.
  - **Saturation below 300 ns:** lower mean absolute `n_sat` error vs experiment across `70, 80, 150, 160 ns`, AND zero new saturation at `180, 200, 250, 260 ns`. Report `0–60 ns` diagnostically under the project clock rule, and report pre-gain `L_rad(300)` alongside normalized light.
  - **Recoupling and stop:** use `T075` wall-pressure relaxation only if `T075` converges within its declared iteration cap and convergence criteria, comparing against the correspondingly relaxed thin control. On a persistent Picard cycle, report both endpoints and stop adoption. A failed guard remains a reported outcome for that radius.

## P2-PE v2: pressure-consistent, energy-conserving surface closure, declared 2026-12-09 ~22:40 (UTC+8); user approved ("同意") before any run (review_1209)
- **Why:** three-way review 1209. P2-PE gated the ejecta off where p_wall ≥ p_sat(0.9 T_c) and discarded the over-cap energy: ~87% of the PE energy, 10–13 µJ in T075. That breaks energy conservation at the surface. Thermodynamically, a wall pressure above p_sat suppresses boiling until the liquid reaches T_sat(p_wall).
- **Model (no free parameter; registry watson_exponent; Clausius–Clapeyron as the existing source):**
  - **Surface limit:** T_lim = clip(T_sat(p_wall), 0.9 T_c, 0.999 T_c), using the relaxed Picard wall pressure (T075 rule). Fluxes and the exported T_s use min(T_s, T_lim).
  - **Over-cap flux above T_lim:** it leaves as saturated vapour at T_lim, m_pe = min(q_over / L_v,Watson(T_lim), ρ_sat(T_lim) c_s(T_lim)).
  - **Energy conservation:** energy not carried away (beyond the sonic capacity, or blocked where p_wall ≥ p_sat(T_lim) at the critical-point bound) is **kept in the surface layer**. It conducts inward or leaves later; it is never deleted.
  - **Gas side:** the ejecta state is (T_lim, ρ_sat(T_lim)), exported as `T_pe`, with the existing live gate p_cell < p_sat(T_pe). Mass and stagnation enthalpy only, as P2-PE.
- **Offline replay** (24 rings, synthetic wall-pressure pulse, 30% transmission): energy residual 6e-13. At a 300 MPa peak, PE goes 0.15 → 0.87 ng and the discarded energy 2.1 µJ → 0. At 600 MPa, PE goes 0 → 0.39 ng, with the rest retained in the target.
- **Runs (T077, racing, G0wr, from T075 it10, it11 → it13, T075 convergence criterion):**
  - (i) v2 with thin NEC;
  - (ii) v2 with nec_esc R100 (P2-rad tables).
  - **Then:** the G0wrr member for the winner.
- **Reading rule, declared before results**, at the converged iteration or the last-two bracket. **Goal = "at least T060 from 80 ns on":**
  - **(a) Adopt v2 (and the NEC variant that wins)** if all hold:
    - E_gas_abs/E_inc ≥ 0.30;
    - shock log-RMSE ≤ 0.10;
    - 80–250 ns L/L300 log-RMSE ≤ T060's value (computed with the same script on the same frames);
    - mean |Δσz| (80–300 ns) ≤ 37 µm;
    - n_sat at 150–250 ns ≤ T060's +100 per frame;
    - late guards: L730/L300 and τ(300–630) errors no larger than T060's.
  - **(b) If (a) fails:** report as tested; the stop rule of review_1209 applies.
- **Amendment, 2026-12-09 ~23:15, before any run (astra reviews 1209-B NO-GO → fixed; 1209-B2 GO-WITH-FIXES → both fixes applied):**
  - **Admission:** coexistence (p_wall = p_sat(T_lim)) admits ejection. Only a relaxed wall pressure ≥ p_sat(T_lim_max = 0.999 T_c) blocks it.
  - **Gas side, v2:** honours the target's decision (no live-pressure veto), re-applies the sonic bound at the interpolated T_pe, and rescales the PE flux each step so that its area integral equals the target debit Σ mdot_pe A_k.
  - **Target debit:** latent heat (Watson) **plus** ejecta kinetic energy (j/ρ_sat)²/2, with j solved from j[L + (j/ρ)²/2] = q_over and capped at sonic.
  - **Enthalpy table:** to 1e5 K. The departing liquid's sensible enthalpy remains in the fixed target grid (pre-existing approximation shared with the Knight source).
  - **T077:** one member (thin NEC) through the T075 convergence driver; the R100 member is dropped (astra 1209-A NO-GO for nec_esc).
  - **Replay (300 MPa pulse):** PE 1.12 ng (v1: 0.14 ng), no energy discarded.

## P2-SR: safeguarded Picard coupling for the v1x9 line, declared 2026-12-11 ~18:00 (UTC+8), before any code or run (review 1211-K)

Purpose: replace the fixed-relaxation Picard iteration (relax 0.25), whose iterates alternate between two states, with a residual-reducing scheme that has a declared stopping rule. This is a numerical change. It adds no physics. No image, decay time, shock score or experimental quantity enters acceptance, stopping or branch selection.

**Stage 0: observation replay, diagnostic only.**
- Take one frozen target source: the it14b source re-exported by the v1x9 build.py, already verified identical on the shared fields (T079).
- Run it once on the v1x9 binary. Hold the grid, tables, crater history, rank layout and controls fixed.
- In the same run, record two pressure measurements:
  - the legacy feedback;
  - a read-only measurement at every accepted source step. It takes pre-source pressure in the first exposed gas cell of each column, and records the sampled row, the floor-covered flag and the step time, plus transmission from the same source call.
- Report both fields against the same saved target input, at legacy cadence and at full cadence. Report:
  - the squared pressure-defect contributions split into exposed-only and covered-cell stencils;
  - the annulus-time fraction above p_sat(0.9 Tc) = 202.85 MPa and above p_sat(0.999 Tc) = 337.91 MPa.
- Stage 0 decides which observation convention Stage 1 freezes. The choice must be made before any Stage 1 run and recorded here as an amendment.

**Stage 1: definitions.**
- x = (τ, p) is defined on the fixed target grid.
- Each accepted source measurement is held constant over its hydro step. It is projected onto each target interval by time overlap, then linearly interpolated in radius with the existing even-axis extension.
- Complete support and a defined initial state are required. Extrapolation is an error.
- The residual is d = F(x) − x.
- The weighted mean is ⟨q⟩_w = Σ Δt_n A_i q_ni / Σ Δt_n A_i, with A_i the target annulus areas.
- The reference pressure is p* = p_sat(0.999 Tc).
- The merit function is Φ(x) = max( √⟨d_τ²⟩_w , √⟨(d_p/p*)²⟩_w ).

**Stage 1: update rule.**
- From the declared seed, try x' = x + α d for α = 1/2, 1/4, 1/8, 1/16, in that order.
- Each trial rebuilds the target and runs a complete hydro evaluation.
- Accept the first trial with Φ(x') ≤ (1 − 0.1 α) Φ(x). The accepted evaluation becomes the next base.
- Reject a trial if its fields are non-finite or out of domain, its output is incomplete, or the solver failed.
- Every trial and its input hash are recorded.

**Stopping rule.**
- Converged: two consecutive accepted hydro evaluations each satisfying all of the following, each attributed to that same hydro run:
  1. the original unweighted pwall_rel_l2 < 0.10;
  2. the annulus-time RMS transmission defect < 0.05 (absolute);
  3. |absorbed-energy mismatch| < 5%;
  4. |change in gross target vapour mass relative to the previous accepted input| < 10%.
- Valid wall-transfer and PE ledgers are required before any conservation claim.

**Failure rule.**
- Stop if all four step lengths fail, if a required conservation check fails, or after 12 complete hydro evaluations (counting the seed and rejected trials).
- Report the last two accepted states, or the seed plus the failed trials if none was accepted.
- Earlier T077/T078 verdicts are preserved unchanged.

**Prerequisites before Stage 1.**
- The v1x9 MPI wall-PE tests are reconciled (T079 item 3).
- The Stage 0 result is recorded.
- astra re-reviews this section and the implementation.

### P2-SR amendment A1: declared 2026-12-11 ~18:40 (UTC+8), before any Stage 1 trial (user direction)
- **User direction (2026-12-11):** T078 r3 it15 (v1x9) is the reference result. The goal is now a converged target–hydro coupling: the numerical/physical gate, not further image matching.
- **Seed.** The seed is T078 r3 it15:
  - its input x = (trans_used, pwall_used) from its target_source.npz;
  - its completed hydro evaluation F(x).

  No new seed run is needed. Φ(seed) is computed with scripts/p2sr_merit.py.
- **Trials.** The existing relaxation in target/build.py builds x + α d for α = picard_relax:
  - transmission: relax·F + (1−relax)·trans_used;
  - pressure: relax·F_p + (1−relax)·pwall_used.

  The trials are therefore ordinary build.py continuations from the it15 run directory with picard_relax = α. No new coupling code is needed.
  - The already running T078 r3 it16 (relax 0.25 from it15) is the α = 1/4 trial.
  - The trials α = 1/2, 1/4 and 1/8 may run concurrently. The accepted step is still the first α in the order 1/2, 1/4, 1/8, 1/16 that meets the sufficient-decrease test, so concurrency changes the wall time, not the decision.
  - α = 1/16 is run only if 1/2, 1/4 and 1/8 all fail.
- **Observation convention.** Stage 1 uses v1x9's existing feedback convention: surftrans at analysis cadence, and pre-source pressure on an exposed floor or the first exposed gas cell otherwise.
  - The map F is exactly the one build.py applies, including its fill (trans 1, pwall 0) outside the feedback support. p2sr_merit.py reports that fill fraction.
  - Stage 0 (T080) runs in parallel as a check. If it shows that the convention changes the pressure defect materially (more than half of the squared defect), the chain is re-declared before any convergence claim.
- **Merit and gate.** Merit and gate are as declared above. Every residual is computed by scripts/p2sr_merit.py from the same hydro run. Energy comes from that run's convergence_check, and mass from the previous accepted input.
- **Review.** astra reviews this amendment and p2sr_merit.py in parallel with the trials. No acceptance decision is taken before that review.

### P2-SR amendment A2: declared 2026-12-11 ~19:20 (UTC+8), after astra 1211-L and before any acceptance decision or Stage 0 analysis
- **Scoring is read-only.** `batch.read_surftrans` merges in memory. Coordinates are used exactly as printed: the earlier rounding of SI seconds to 12 decimals moved 0.5004 ns to 0.5000 ns. `merge_surftrans` is the only writer.
  - The it15 archive overwritten by the first seed scoring is regenerated from the raw rank files with the v1x9 (91561f30) merger.
  - Every dispatched trial is verified pointwise against the declared blend (`scripts/p2sr_blend_check.py`; trans ≤ 1e-9, pwall ≤ 1e-6 relative). A trial that fails is rebuilt and rerun. Its data are kept and excluded.
- **Validity of each evaluation** (`p2sr_merit.check_run`). All of the following must hold, or the evaluation is invalid:
  - the budget reaches tstop;
  - every rank feedback file has the identical analysis history;
  - the radial feedback axis is uniform, so no column is missing;
  - 0 ≤ trans ≤ 1 and pwall ≥ 0;
  - the merits are finite.
- **Energy and mass attribution.** Energy and mass are taken only from the convergence record whose `dir` matches the run. Missing evidence is reported as missing and fails the gate. A previous accepted mass ≤ 0 is an error.
- **Quadrature.** Δt_n is the trapezoid width on the nodal target grid, with half widths at both endpoints. The same widths apply to Φ, the fill fraction and Stage 0.
- **Re-declaration trigger for Stage 0, frozen before T080 is read.** Let A be the legacy feedback and C the full-cadence observer. On the common support of A, C and x_p, with annulus-time trapezoid weights w, re-declare the observation convention if 2 Σ w (F_C − F_A)² > Σ w (F_A − x_p)². Report the excluded weight. If the common support is below 95% of the target grid, the Stage 0 result is inconclusive and the convention is not changed.
- **Evaluation budget.** The 12-evaluation cap counts the seed and every completed trial, including concurrent siblings.
- **Required conservation checks:** the v1x9 Cu-mass ledger closes to within 1% of the source mass, and the wall-PE unplaced mass and energy are each below 1% of the admitted PE.

### P2-SR amendment A3: declared 2026-12-11 ~20:20 (UTC+8), after astra 1211-L round 2 and before any acceptance decision
- **Validity of an evaluation.** An evaluation is valid only if all of the following hold:
  - its own convergence record, matched by canonical full path, has returncode 0;
  - the budget.csv `t_ns` history is finite and ends at tstop;
  - the rank feedback files are numbered 0..N−1 and have identical analysis histories;
  - every budget analysis time from the first feedback time onward appears in the feedback;
  - the feedback radii match the run's `grid.out` cell centres one-to-one;
  - the driving source axes are strictly increasing, its field shapes match, and the fields are finite and in bounds;
  - both merit components are finite.

  Acceptance scoring uses the strict reader: numeric rank files only, and the forensic override is ignored. It always uses the run's own source.
- **Blend check, per node:** |Δtrans| ≤ 1e-12 and |Δpwall| ≤ 1e-3 Pa + 1e-9·|expected|, with identical axes.
- **Stage 0 support.** The 95% common-support threshold is measured in annulus-time trapezoid weight.
- **Ledger stops,** evaluated at the last budget row of the evaluation:
  - Cu closure |M_Cu − M_src| / M_src < 1%;
  - M_pe_unplaced / M_pe < 1%;
  - Ekin_pe_unplaced / Ekin_pe < 1%;
  - a zero denominator passes only if its numerator is also zero; a missing column fails.

  These are part of the gate (`gate["ledger"]`), so a failing ledger blocks convergence.

### P2-SR amendment A4: declared 2026-12-11 ~22:00 (UTC+8), after the blind verification and before any acceptance decision
- The acceptance tool is `scripts/p2sr_merit.py`, with three subcommands. It writes nothing; its output goes to stdout only.
  1. `dispatch RUN SEED ALPHA`, run before each trial's hydro starts:
     - strict seed feedback;
     - exact blend per node;
     - identical axes;
     - all fields finite and in bounds;
     - NPZ fields equal to `target_source.bin`, equal to the deployed `lip_tables/target_source.bin`, equal to `source_meta.bin_sha256`.

     It prints a manifest of the hashes (npz, bin, deployed bin, pluto.ini).
  2. `score RUN --manifest M`: the input hashes must be unchanged since dispatch, plus the following checks:
     - the convergence record matches the canonical absolute path and the `pluto.ini` hash (`ini_sha256`);
     - returncode is the integer 0;
     - the rank files are exactly 0..procs−1 (procs taken from the record);
     - the budget `t_ns` is strictly increasing and ends at tstop;
     - every k·Δt_analysis up to tstop has a budget row within Δt/2;
     - the feedback times equal the budget times one-to-one, with only the initial budget row allowed to precede feedback;
     - the radii match `grid.out` faces and centres;
     - there are no segment files;
     - the scaled pwall_rel_l2 is used.
  3. `decide CHAIN`:
     - the first α in declared order wins, and a larger α that is pending blocks the decision;
     - each round's base must be the accepted parent;
     - mass is compared with the accepted parent;
     - converged means two consecutive gate passes;
     - the cap of 12 evaluations counts all completed evaluations;
     - the chain stops on a ledger failure, or when all four α fail.
- `p2sr_blend_check.py` is withdrawn, because it is replaced by `dispatch`.
- Evaluations dispatched before A4, namely the α = 1/4 trial (it16), T081_a050_r2, T081_a0125_r2 and T078 it17, receive a retroactive `dispatch` check of their saved inputs. If any check fails, that evaluation is excluded.

### P2-SR amendment A5: declared 2026-12-11 ~22:20 (UTC+8), after the second blind pass; still before any acceptance decision
- **Chain integrity in `decide`:**
  - every completed evaluation has a distinct run identity, so the same run cannot count twice;
  - an over-cap chain is rejected;
  - a trial's dispatch identity (its parent and α, carried from its manifest into the score) must equal its round base and slot;
  - the seed carries an explicit seed identity;
  - a trial cannot be its own parent;
  - every completed sibling's ledger is inspected;
  - a smaller α is accepted only if every larger α is complete and rejected;
  - α = 1/16 is dispatched only after 1/2, 1/4 and 1/8 are all complete.
- **Dispatch binary validation:**
  - the axes are exactly (t, r) of the NPZ;
  - the field set is exactly the v1x9 PE v2 set (mdot, Tv, rhov, uv, Ts, A, mdot_pe, T_pe, Mpe_cum, Kpe_cum);
  - all fields are finite;
  - fields that must be non-negative are non-negative, and A lies in [0, 1].
- **History:**
  - the budget must start with the writer's t = 0 row;
  - the cadence slots k·Δt are matched one-to-one, in order, to distinct rows within Δt/2, plus an optional final row at tstop;
  - the terminal budget and feedback times must equal tstop at %.6e;
  - feedback and budget times may differ by at most one unit in the last printed digit.
- Segment files are recognised only by the writer's numbered names.

### P2-SR amendment A6: declared 2026-12-11 ~23:15 (UTC+8), after the third blind pass; still before any acceptance decision
- **History follows PLUTO's scheduler (main.c).** Analysis is written at the time t of the step whose [t, t+dt] crosses a boundary k·Δt, plus forced calls at t = 0 and at tstop.
  - Valid history: a t = 0 row, then exactly one crossing row per boundary k = 1..N with ceil(t/Δt) = k, then the forced row at tstop.
  - Feedback must equal every row after t = 0, to within one unit in the last printed digit.
  - Assumption: dt < Δt_analysis. A run that violates it is rejected, not silently accepted. Production has dt of about 0.004 ns against Δt = 0.5 ns, and the it15 and it16 archives show 1602 budget rows and 1601 feedback rows, consistent with this.
- **Parent-state binding.**
  - A score carries a digest of the run's source and raw rank feedback.
  - A dispatch manifest records the parent's digest at dispatch and a binding hash over (run, seed, α, input hashes, parent digest). `score` verifies the binding.
  - `decide` requires each trial's parent digest to equal the accepted parent's score digest. A parent changed after scoring therefore invalidates its children.
- **Cap and 1/16.**
  - `decide` replays all completed rounds first. The cap of 12 applies only to authorising further work, so a chain can still converge on its 12th evaluation.
  - Dispatching α = 1/16 requires a chain whose `decide` result authorises exactly that slot.

### P2-SR amendment A7: declared 2026-12-12 ~04:40 (UTC+8), after the fourth blind pass and astra 1211-M; still before any acceptance decision
Tooling and bookkeeping only. The merit Φ, the Armijo rule, the gate thresholds, the α order and the cap are unchanged.
- **Record checksums.**
  - Every `score` record carries `record_sha256`, a checksum over all of its other fields.
  - `decide` rejects any seed or trial record whose checksum does not match, so a hand-transcribed CHAIN.json fails closed.
  - `decide` also requires Φ = max(rms_trans_defect, rms_p_over_pstar).
  - A5/A6 scores lack the checksum. They are re-scored with A7 before use. The data and Φ are unchanged.
- **Seed binding.** The chain seed must be the declared reference: run `d:/sim_runs/t078/pe2_thin_g0wr_v1x9_r3/it15` with state digest `2f9c711a…343651a`, its A6 score digest.
- **α = 1/16.**
  - Dispatch re-computes the parent's current digest and requires it to equal the authorising chain's base digest.
  - `decide` rejects a round where 1/16 is present although a larger α passed sufficient decrease.
- **Invalid trials.**
  - A dispatched trial whose hydro completed unusably (crash, failed history or feedback validation) is recorded with `invalid RUN --manifest M --reason R`.
  - Such a trial counts towards the cap of 12 and is a rejected step length. It is not a ledger stop.
- **Supported configurations.** The tool fails closed (rejects, never accepts) on:
  - histories where two analysis calls print the same %.6e time;
  - tstop that is not an integral multiple of the analysis Δt.

  The production campaign (tstop 800 ns = 1600 × 0.5 ns, dt ≈ 0.004 ns) is outside both cases. Its archives pass with 1602 budget rows and 1601 feedback rows.
- **Stage 0 script.** The A2 trigger is evaluated on one common finite mask with annulus × trapezoid weights before T080 is analysed. The 1211-M majors are fixed first: end-step join, per-row radial interpolation, per-contributor cover flags, and input binding.
- (A7 addendum, 2026-12-12 08:35) `dispatch --diagnostic` verifies diagnostic inputs at any 0 < α ≤ 1, for the T083 sensitivity run at α = 2^-10. The manifest and score identity are marked `diagnostic`, the binding covers the mark, and `decide` rejects any diagnostic record. Diagnostic runs never count towards or enter the P2-SR chain.

### P2-SR amendment A8: declared 2026-12-12 ~09:10 (UTC+8), after Stage 0 (no trigger), T084 (map gain 4–9, anti-correlated) and astra 1212-A; before any A8 quantity has been computed on any state
- **Scope.**
  - A7 stays the definition of full-field convergence. All A7 verdicts are preserved and always reported.
  - A8 adds a second, prospective endpoint: **target-response and ring-impulse convergence**. Both verdicts are reported. it15 stays the reference.
  - Images, shock tracks and experimental agreement play no role in either decision.
- **Same-run response.**
  - For a completed hydro evaluation with input x, let y = F(x): the A7 projection with fill (`p2sr_merit.py project`).
  - Re-solve the production target model only at y, unrelaxed, with the same case, initial state, grid and 800 ns horizon (`scripts/a8_response.py --mode full`).
  - D_qabs = Σ A_i Δt_n |q_abs(y) − q_abs(x)| / Σ A_i Δt_n |q_abs(x)|, with target right-endpoint debits Δt_n and ring areas A_i. **Require D_qabs < 0.05.**
  - D_M = Σ A Δt (|Δmdot_bp| + |Δmdot_pe|) / Σ A Δt (|mdot_bp| + |mdot_pe|), on the same baseline. **Require D_M < 0.10.**
  - A zero denominator passes only with a zero numerator.
  - Harness check: `--mode x` must reproduce the saved q_abs, mdot_bp and mdot_pe of x. Otherwise A8 is not evaluable for that state.
- **Pressure data.**
  - Ring impulse J_i(z) = Σ_n h_n p_ni(z), with A7 trapezoid widths over 0–800 ns.
  - **Require Σ A_i |J_i(F_p) − J_i(x_p)| / Σ A_i |J_i(F_p)| < 0.10.** The 10% is a proposed numerical-accuracy scale taken from the P2-SR mass scale. It is declared here before any evaluation.
  - Every ring's impulse, the A7 pressure residual, and its early/late split are published.
- **Acceptance.**
  - The A7 trial order and Armijo selection are unchanged.
  - A8 convergence requires TWO CONSECUTIVE prospectively accepted hydro evaluations, each passing all three A8 tests plus:
    - the A7 transmission RMS < 0.05;
    - same-run energy mismatch |E_hydro − E_target| / E_target < 5%, recomputed from the matched joule records;
    - accepted-parent vapour mass change < 10%;
    - every A7 ledger < 1%.
  - Evaluations already completed (it15, the round 0 siblings, and the round 1 siblings in flight) may demonstrate the calculation. They cannot supply either prospective pass.
  - Before any convergence claim, the open tool items from 1211-N must be closed: dispatch inventory, invalid-run evidence, campaign and snapshot binding, the dt < Δt bound, and the PE cumulative checks.
- **Chain control.**
  - The round 1 siblings already dispatched (α=1/2 and α=1/8 from it16) are finished and scored under A7.
  - No α = 1/16 or next-round dispatch until the late-pressure materiality test and T083 are read.
  - At most one further diagnostic hydro run: an exact repeat if the it15 replay is not identical, or α = 2^-13 if the replay is identical and the 2^-10 response stays large.
- **Late-pressure materiality (target only, zero hydro).** For it15 and it16, compute `a8_response.py --mode latep`: x transmission, x pressure before 30 ns, F_p from 30 ns on. Report D_qabs, D_M, PE kinetic and mass totals, and crater depth and radius against the saved baseline.
- (A8 addendum, 2026-12-12 17:25) **Round-off sensitivity diagnostic.** This is declared before the runs and replaces nothing. On the observer build v1x9o, with LIP_OBS_SOURCE=1, make two replays of it15's exact inputs that differ only in MPI decomposition: radial-only `-dec N 1` (8 ranks and a larger count), as required by the LipSource full-column guard (corrected 18:00). Report:
  - whether they are byte-identical to it15;
  - otherwise, the T084-style ‖ΔF‖/‖F−x‖ table (trans and pwall; all, early and late), with the time of first divergence.

  Purpose: decide whether the sensitivity floor seen at α = 2^-10 is reached from round-off alone, i.e. chaotic amplification of round-off. Diagnostic only: these runs never enter the chain. Together with eps13 they are the last diagnostic hydro runs before the floor-relative scheme decision.

## Spatter v0 (S-v0): one-way melt-crown model driven by the it15 plume. Declared 2026-12-15 ~00:30 (UTC+8), before any run on it15 inputs
Supervisor direction (2026-12-14): simulate the spatter (morphology and fields) and couple it to the plasma. Panel 1215: docs/analysis_1215_synthesis.md. S-v0 is **one-way** (plume → liquid). The plume (T078 r3 it15) is not changed, and no S4 adoption rule applies to S-v0.

**Forcing scenarios.** Both are always reported, and neither is selected by agreement with the experiment:
- **X:** the it15 target input pwall_used.
- **F:** F(x), the A7 projection of it15's own wall-pressure feedback.

In both, the excess over 1 atm is applied as an interfacial pressure jump on the liquid surface (p_liquid − p_gas = σκ + p_ext):
- **Mode A (primary):** p_wall(r, t) on interface cells below z = 2 µm above the original face. Above that, the sheet gets no excess pressure. This is a declared geometric cut, not a fitted parameter.
- **Mode B (bracket):** the it15 PLUTO gas pressure p(z, r, t), resampled uniformly in time and interpolated at the interface cell.

**Liquid model** (spatter/crown.c, Basilisk axisymmetric VOF):
- incompressible liquid Cu with registry ρ_l 8000 kg/m³ and σ 1.30 N/m; μ_l 4 mPa·s (Assael et al. 2012, liquid Cu near T_m; to be registered);
- a gas stand-in with ρ_g 1 kg/m³ and μ_g 1e-4 Pa·s. These are numerical values: halving and doubling ρ_g is a declared sensitivity;
- momentum-conserving VOF and height-function curvature.

**Pool geometry:**
- **Primary:** a paraboloid with depth 2D(t)(1 − r²/R(t)²) from the target melt history D(t), R(t). The area-mean depth equals D(t), and the axis depth 2D equals the it15 axis melt depth 11.6 µm at 800 ns.
- **Bracket:** the per-ring running melt depth of the instrumented replay (T091 fields_X / fields_F).
- Cells below the face outside the pool are solid (velocity zero each step, frozen Cu). The pool only grows, since the history is a running maximum.
- Re-solidification and thermal coupling are not in v0 (declared limitation). The melt temperature field shown in figures comes from the target replay, not from the VOF.

**Numerics:**
- adaptive quadtree; the pool zone (r < 30 µm, −14 < z < 4 µm) stays at the finest level;
- maxlevel 11 (0.125 µm) is primary;
- levels 10 and 12 form the convergence bracket. A metric that moves by more than 10% between 11 and 12 is reported as not converged;
- time step capped at 0.1 ns.

**Reduced-order model (scripts/spatter_rom.py, cross-check):** a radial shallow-melt layer, an edge outflux into a crown sheet, a Taylor–Culick rim, and Rayleigh–Plateau and τ_c breakup. Same inputs, no parameters.

**Reported, not fitted:**
- (a) **Spatter top h(t).** Highest liquid point (f > 0.5) above the original face, as a connected sheet and as any liquid (droplets included). Compared with data/exp/paper/spatter_top_fig4e1.csv on the plume clock t_exp = t_solver − 28 ns. Points up to 640 ns only; the 1500 ns point is beyond the plotted range.
- (b) Rise speed over 130–440 ns (exp clock) against 344 m/s.
- (c) Plateau slope over 480–640 ns.
- (d) Ejected liquid mass above the face and the droplet count and size distribution, against the assumed DROP_M of 5.43 ng.
- (e) Crater depth and radius at 800 ns.

**Proposed validation bands** (panel 1215; reported only in S-v0):
- speed within ±20% of 344 m/s;
- h(t) RMSE ≤ 25 µm (exp clock 90–640 ns);
- plateau slope < 50 m/s.

**Labels:**
- S-v0 morphology and field figures: **C** (conditional on the it15 forcing).
- Camera branches: C0 without the measured rim mask, C2 with computed liquid occlusion, C1 = the old measured-mask reference, label **M**.

**Next steps:**
- No S4 adoption claim follows from S-v0.
- The two-way step is the moving, flaring liquid surface with a vapour source that follows the surface. It needs its own PREREG entry and an astra review before any hydro run.

### S-v0 amendment A1 (astra 1215-A), declared 2026-12-15 ~01:30 (UTC+8), before any it15-driven VOF result was looked at
- **Wall (B1).** Frozen copper is impermeable in the projection: faces touching a solid cell get uf = 0 and 1/ρ → 1e-6 of the liquid value. The frozen-copper overwrite of f is booked in a ledger (V_fix).
  - **Verification gates**, which passed in the cloud at 0.5 µm:
    - (a) frozen target under a 300 MPa pulse: V_up < 1e-4 µm³ and V_fix ≈ 1e-10 µm³;
    - (b) growing pool with zero pressure: V_up = 0, and the pool volume equals the paraboloid volume.
  - These gates are rerun on the workstation build.
- **Wording (N4).** S-v0 has **no calibration to spatter measurements**. It does have declared choices:
  - the mode-A cut H_A = 2 µm, with a bracket at 1 and 4 µm;
  - the gas stand-in ρ_g = 1 kg/m³, with a bracket at 0.5 and 2;
  - the paraboloid pool;
  - excess pressure clipped at ≥ 0 (no sub-ambient suction);
  - μ_l = 4 mPa·s.
- **Scenario labels.** The F scenario uses **F-pressure | X-pool**: the F wall pressure on the X melt history. Changing only the pressure is the comparison. A self-consistent F-pool bracket (melt radius 10.76 µm) is a declared later member.
- **Observables (B6/N5):**
  - **H_any**, the highest liquid with f > 0.5 above the face, including detached pieces, is the primary "spatter top". Shadowgraphy sees droplets too.
  - **H_conn**, the top of the pool-connected sheet, is secondary.
  - M_above (liquid above the face), M_det (detached), the crater depth on the axis and the per-piece table (equivalent sizes, axisymmetric tori) are reported.
- **Estimators (N5).** All on the experiment clock (solver − 28 ns), using the 1 ns log:
  - rise speed: OLS slope of H_any over 130–440 ns, compared with both the published 344 m/s and the OLS slope of the digitised points over the same window (293 m/s);
  - h RMSE: at the digitised times 90–640 ns;
  - plateau: OLS slope over 480–640 ns (|slope| < 50 m/s) and the mean plateau-height residual against 160 µm.
- **Grids.** The domain is 512 µm. Primary dx = 0.125 µm (maxlevel 12). Brackets at 0.25 and 0.5 µm (levels 11 and 10).
- **Mode B** is on hold until a gas-validity mask excludes the artificial crater-wall cells of it15 (astra B5).
- **Reduced-order model.** It is withdrawn as a fallback until it passes:
  - a zero-drive test;
  - mass and momentum ledgers;
  - Bernoulli and Taylor–Culick limits (astra B2/B3).
- **(A1 addendum, 2026-12-15 ~01:00 UTC+8, before any it15-driven VOF result was looked at.)** Runtime check: in the cloud, 0.5 µm takes about 1.5 h for 800 ns on 2 threads. 0.125 µm costs about 64× more and cannot finish before the deadline. Therefore:
  - **The primary grid is dx = 0.25 µm** (maxlevel 11).
  - **0.125 µm** (maxlevel 12) is the convergence member, run as far as time allows and reported up to the time it reached.
  - **0.5 µm** is the coarse member.
  - A metric that moves by more than 10% between 0.25 and 0.125 µm, at the times both reached, is reported as not converged.
- **(A1 addendum 2, astra 1215-A round 2, 2026-12-15 ~01:50 UTC+8, before any it15-driven result was looked at.)**
  - **Wall faces:** the face acceleration is zeroed as well (uf = a = 0, 1/ρ = 1e-6 of the liquid value).
  - **Gates rerun:** (a) V_up = 0 exactly; (b) V_up = 0 exactly and V_liq = 1274.7 µm³; (c) 1e-6 against 1e-5 gives V_up 286.400 against 286.399 µm³.
  - **Pool component:** the tagged liquid piece with the largest volume below the face.
  - **R_conn:** the largest r of that piece above the face.
  - **Camera branch C2 is "C2-erase":** an illustrative upper-bound mask from (H_conn, R_conn). It removes foreground radiance too, and detached pieces are transparent. It is not the panel's physical ray-termination occlusion, which is post-Wednesday work.
- **(A1 addendum 3, 2026-12-15 ~20:45 UTC+8, before any result of these members.)** Second workstation bvrop8c (WSL2 Ubuntu 24.04, gcc 13.3, Basilisk default memindex). Gate (c) is identical to the Linux reference. It adds:
  - **F-pool (self-consistent F):** F pressure on the F melt history. The history is derived from the F target replay (results/T091/fields_F_v2.npz) by exactly the build.py D(t)/R(t) rule; the same rule reproduces the X history exactly. End state: D 4.26 µm, R 10.76 µm, against X 5.82 µm and 9.57 µm. Members at dx 0.125 and 0.0625 µm.
  - **F sensitivity at dx 0.125 µm:** H_A 1 and 4 µm; ρ_gas 0.5 and 2 kg/m³. These mirror the X members of T094.
  - Reported like S-v0: label C; no selection by agreement with the experiment.
  - Main-workstation L13 (X, F; dx 0.0625 µm) runs since 20:19 as the finest convergence members.
- **(A1 addendum 4, 2026-12-16 ~08:25 UTC+8, before any result of these members.)** Fill idle cores. The user asked for full use of both workstations.
  - **Thread count:** a 0-60 ns scaling probe on bvrop8c (L12, F drive) was fastest at OMP 8. 16 threads were slower and 32 far slower, so the extra capacity goes to more members at OMP 8. No running member is restarted.
  - **bvrop8c (WSL2):**
    - X_L12_lx and F_L12_lx: cross-platform replication of the production 0.125 µm members. X production was Windows/MSYS2 range.h; F production was cloud Linux.
    - X_L12_HA1 and X_L12_HA4: the X H_A sensitivity at production resolution. At 0.25 µm these exist in T094.
  - **Main workstation (WSL2):**
    - X_L12_rg05 and X_L12_rg2: ρ_gas sensitivity at 0.125 µm.
    - X_L12_as5 and F_L12_as5: the registered ALPHA_SOLID bracket (1e-5 against 1e-6), using compile-time -DALPHA_SOLID=1e-5.
  - All members are reported with label C. H_A = 2 µm, ρ_gas = 1 and ALPHA_SOLID = 1e-6 remain the production choices. No member is selected by agreement with the experiment.

## S-v1a: geometry-only moving liquid wall (registered 2026-12-16 ~16:50 UTC+8, before any implementation or result)
Adopted from astra 1216-C (docs/astra_reviews.md). This is the first step of the two-way coupling in docs/S-v1_design_draft.md. All results are conditional on the it15 forcing.

1. **Freeze before the first S4-scored run:** input hashes, build, masks, the face→PLUTO-floor transform, camera settings, verification tolerances and the analysis script. The tolerances get their own dated amendment, written before the gates are run.
2. **Scenarios:**
   - primary: Linux X pressure on the X pool;
   - mandatory bracket: Linux F pressure on the X pool, same build;
   - both at 0.125 µm VOF, H_A = 2 µm, ρ_gas = 1 kg/m³.
   - Windows runs and the H_A / ρ_gas variants are sensitivities only.
3. **Geometry input:**
   - pool-connected interface every 1 ns on the solver clock (crown CROWN_POOLGEOM=1), with frozen connectivity, detachment and interpolation rules;
   - 2 ns subsampling as a cadence check.
4. **Paired runs:** each G0wr moving-wall run is paired with the it15 growing-crater control. Identical admitted Knight/PE budgets are replayed per ring and per time at the original floor cells. If the liquid covers an active injection site, that pair is invalid; moving the source belongs to S-v1b.
5. **Verification gates, which must pass before any S4 reading:**
   - conservation ledger: gas mass, Cu, momentum and energy, including wall impulse and p dV work;
   - static-wall regression against v1x4, including a thin wall crossing an MPI partition;
   - analytic moving piston: advance and retreat legs, refinement, and split-restart agreement.
   - Also report the G0wrr and halved-step sensitivity of the paired effect.
6. **Imaging:** C0, band b high-defocus SA, the registered 300 ns normalisation, experiment time = solver − 28 ns. All eight frames: 80, 150, 160, 180, 200, 250, 260 and 300 ns.
7. **Metric:** E = mean over the 8 frames of |σz − σz,S4|, and G = E_control − E_moving. Report:
   - signed G;
   - every frame's residual;
   - aspect-ratio error;
   - shock log-RMSE;
   - early light log-RMSE;
   - L730/L300.
8. **Decision:**
   - If both scenarios give G < 3 µm across the registered numerical checks, S-v1b gets priority.
   - G < 0 is reported as worsening.
   - A split across drives is scenario dependence; a split across refinements is numerically unresolved.
9. **Follow-up:** a resolved primary G ≥ 3 µm warrants further testing only. Adoption needs the separately frozen §5 gates of the design draft. Every later mechanism is registered before implementation.
- **(S-v1a amendment A, 2026-12-16 ~18:20 UTC+8, before any implementation or result.)** Frame and wall composition, fixed from the archived it15 setup (results/T078/it15_setup).
  - **The control's frame:** it15 uses the v1x3b ring wall on a flat surface (CROWN_W = +D, growing crater from crater.txt).
    - PLUTO z = 0 is the original surface and the source floor for r < R(t).
    - The crater is represented as a ring R ≤ r < R + D of height D + H_crown.
  - **The mismatch:** the VOF crater is a pushed-in dish. At 150 ns, the X liquid surface is at −6.6 µm on the axis, −3 µm at r = 6 µm and about 0 at r = 8 µm. A rigid shift of the dish onto the flat PLUTO floor would cover active floor rings, which is invalid under item 4.
  - **Composition (declared):** wall_moving = (the control's own ring/crater solid) ∪ (VOF pool-connected liquid with z_V > 0), where z_P = z_V + D_P(t) and D_P(t) is the control's crater.txt depth.
    - Below the original face, the control geometry is kept unchanged.
    - The test therefore isolates the above-face crown/sheet/jet geometry, which is the S-v1 question. The floor source cells can never be covered.
    - Any VOF liquid above the face at r < R (for example the axis jet) is wall at z_P ≥ D_P.
    - The dish-shaped cavity is not represented. This is a declared limitation, left to S-v1b (surface-following source).
  - **Wall velocity:** at faces of control-solid cells it is zero; at faces of VOF-liquid cells it is the liquid velocity of the nearest interface segment.

## S-v1 mode C: whole-interface gas pressure (panel 1216 W3; registered 2026-12-16 ~22:00 UTC+8, before any result)
1. **Pressure on the VOF interface:**
   - Below the original face (z_V < 0, inside the pushed-in crater): the it15 face drive, exactly as mode A.
   - Above the face: the it15 gas pressure on the gas side of the interface. Start at the interface cell, march along the unit interface normal (Basilisk interface_normal, which points into the gas; checked: n = (+1, 0) above a flat liquid) in steps of 0.25 µm up to 8 µm. Take the first point where the PLUTO gas is valid: trilinear interpolation over non-wall corners only.
   - **No valid point:** zero pressure, booked in modeC.log as an invalid area fraction. Never clamped to a nearby row.
   - This replaces the arbitrary H_A of mode A.
2. **Frame:** z_P = z_V + D_P(t), with D_P(t) from the it15 crater.txt (PREREG S-v1a amendment A).
3. **Gas table:** scripts/spatter_drive.py gas, built from results/T100/it15_p_window.npz (all 321 dbl, 0–800 ns).
   - Excess over 1 atm, floored at 0, the same convention as field mode.
   - Uniform grid 0.5 µm × 0.5 µm × 2.5 ns over z_P ≤ 400 µm and r ≤ 200 µm. Outside the table, the excess is 0.
   - The it15 v1x3b ring wall is reconstructed analytically: R ≤ r < R + max(D, 0.5 µm), z_P < D, crown height 0. This was verified on the T100 527.5 ns snapshot, where the wall cells hold T = 293 K and v = 0 exactly. Wall points are NaN.
4. **Members:** X and F face drives (Linux, bvrop8c build), 0.125 µm, ρ_gas = 1, OMP 8, CROWN_FIELDS=2, 800 ns.
5. **Gate before production:**
   - The test case (L10, 100 ns) runs in modes A and C. Mode C must run without NaN or crash.
   - The modeC.log invalid fraction must be reported.
   - **Kill:** if the time-averaged invalid fraction of the above-face interface exceeds 20% over 50–800 ns in production, mode C is reported as not established and is not used for the height claim.
6. **Reported, not selected:** spatter metrics (rise, RMSE, plateau, H_vis) and the composite. Label C; no adjustment to agreement.
- **(Mode C amendment 1, 2026-12-16 ~23:40 UTC+8, after astra 1216-E and before any production result.)**
  - **Gas table (B1):** the native it15 wall is masked at each native time, then interpolated as normalised (p·valid)/valid. Destination wall nodes and nodes outside the native coverage (r > 197.6 µm, z > 398.2 µm) are NaN. Table: z ≤ 398 µm, r ≤ 197.5 µm.
  - **Sampling (B2):** a query point inside the analytic it15 ring wall at time t is invalid, and the march continues. Inside the table, interpolation clamps to the last interval; outside it, the far field is zero excess and is booked separately. A sample is never taken past the end of the table.
  - **Branch rule:** the face branch applies to cells with x < Δ, i.e. cells touching or below the original face. An aligned interface at x = 0 therefore gets one consistent value, with no face/gas blending.
  - **Ledger:** reconstructed segment length × radius. Logged: the invalid fraction, the far-field fraction, the mean march distance, and the sampling step's own time. Reported in addition to the registered time-mean kill rule (> 20% over 50–800 ns): the invalid fraction in the early window 50–200 ns, and its peak.
  - **Gates passed (cloud, L10):**
    - static equilibrium: with uniform 5 MPa on the face and in the gas, V_up at 40 ns is 0.0015 µm³, against 0 for zero pressure;
    - affine sampling: p = 1e6 + 2e4 z + 3e4 r, maximum relative error 1.6e-8;
    - the normal points into the gas.

## W2: plasma → liquid interaction budget along the VOF surfaces (registered 2026-12-17 ~08:30 UTC+8, before any W2 code or number)
Panel 1216 synthesis §2(a)–(d). A diagnostic post-processor. It changes no simulation.

### Inputs
- **Liquid geometry:** VOF facets and pieces of X_L12_mC (results/T104), X/F S-v0 (results/T102). F mode C is added when complete. The nearest available 10 ns snapshot is used, and its time is reported.
- **Gas state:** the 11 it15 snapshots of T100 at solver 108, 178, 188, 208, 228, 238, 278, 328, 358, 528 and 788 ns.
- **Frame:** z_P = z_V + D_P(t), as in mode C.
- **Sampling:** each facet segment is sampled at its midpoint, at the gas state of the it15 cell containing it. The run is one-way: it15 has no liquid there.
  - Cells with tr2 > 0.5, or inside the analytic it15 ring wall, are invalid. They are replaced by the nearest valid cell within 2 µm, else dropped.
  - Dropped area is reported; the result is void if it exceeds 20% of the above-face area.
- **Liquid counted:** facet segments with z_V > 0.5 µm. The face itself is the PLUTO ablation boundary and is already modelled there.
- **Area element:** dA = 2π r̄ ds.

### Heat-flux brackets (W/m², per unit liquid area)
**Plasma state.**
- T_e = T_i = T.
- Heavy-particle mass m̄ = 1/(Y/m_Cu + (1−Y)/m_air), with Y = tr1.
- n_h = ρ/m̄.
- n_i = min(n_e, n_h).
- c_s = sqrt(2kT/m̄).

**Bracket K (kinetic only).** q_K = α · ¼ n_h v̄ · 2kT, with v̄ = sqrt(8kT/(π m̄)) and α ∈ {0.65, 1}.

**Bracket S.** q_S = q_K + γ_s n_i c_s kT + β n_i c_s E_i + q_rad, with:
- γ_s ∈ {6.5, 8.5};
- β ∈ {0.85, 1};
- E_i = 7.73 eV (Cu);
- q_rad ≤ σT⁴, an optically thick blackbody upper bound, reported separately.

**Two settings of S.**
- **S_up** (the falsifier, most generous): α = 1, γ_s = 8.5, β = 1, q_rad = σT⁴, no vapour shielding.
- **S_lo** (nominal): α = 0.65, γ_s = 6.5, β = 0.85, q_rad = 0, vapour shielding f_vs = ln(1+B)/B with B = 1. That is f_vs = 0.69, a declared stand-in because a surface-temperature model is not part of W2.

### Energy-limited evaporation (upper bound)
- All absorbed heat goes to evaporation: no conduction into the drop interior, no radiation loss, no condensation.
- h_ev = L_v = 4.73 MJ/kg (Cu, 300.4 kJ/mol at T_b). This is generous: it assumes the liquid is already at T_b.
- A nominal h_ev = 5.46 MJ/kg (L_v plus c_p (T_b − T_m), with c_p = 495 J/kg/K) is reported alongside.
- ρ_l = 8000 kg/m³.
- **Time integration:** trapezoidal over the 11 snapshot times, 108–788 ns solver. Before 108 ns is excluded; its contribution is bounded separately by q at 108 ns × 108 ns.

### Outputs per run
- Above-face liquid area A(t) and the power P(t) = Σ q dA, for K_lo, K_up, S_lo and S_up.
- The cumulative energy-limited evaporated mass M_ev(t), against M_above(t) and the plume Cu inventory (0.3–0.7 ng).
- **Leading set:** the facets with z_V ≥ H_any − 10.72 µm (one camera pixel). Reported: their area-mean q(t), and the evaporated depth δ(t) = ∫ q dt / (ρ_l h_ev) taken as if the leading position kept the same liquid (generous). This is compared with the leading set's V/A: a_t/2 for ring tubes, r_d/3 for drops, and the local cell size of 0.125 µm for attached sheet edges.
- The mean excess pressure on the leading set, times the time interval (momentum per area), against ρ_l h Δv. This is informational only: mode C already includes it.

### Decisions (frozen)
- **(E-kill)** If under S_up the leading set's δ at exp 500 ns (solver 528) is below its V/A, plasma evaporation cannot remove the leading liquid. It is rejected as the plateau mechanism, and the negative result is reported. If δ ≥ V/A only under S_up and not under S_lo, the result is "possible only at the most generous bound", and W8 is not triggered on that alone.
- **(Cu-branch)** The Cu I branch (synthesis §2(d)) is triggered only if, under S_lo, the leading set's evaporated mass exceeds 0.05 ng by solver 528 ns.
- **(Exchange omission)** If M_ev under S_lo is below 1% of the plume Cu inventory, the spatter → plume mass source is omitted from W6/W7, and the omission is stated.

### W2 amendment 1 (2026-12-17 ~09:00 UTC+8, after astra 1217-A; first results had been seen)
These are corrections from the review. They are labelled post hoc. The registered quantities are kept, and the additions are sensitivities.
- **B1 (Cu-branch integral).** The leading-set evaporated mass is M_lead = (1/h_ev) ∫ A_lead(t) q̄_lead(t) dt, integrated trapezoidally on the instantaneous leading set. The first implementation multiplied the integrated mean flux by the final area.
- **B2 (E-kill scope).** E-kill is a *screening* diagnostic over the sampled interval, solver 108–528 ns. The pre-108 ns interval is not covered. The leading set's V/A is reported two ways: the minimum over its detached pieces (the registered proxy, generous to removal), and the V/A of the highest piece. A categorical "rejected as the plateau mechanism" is not claimed. The wording is "insufficient mean leading-liquid removal over the sampled interval". A trajectory-based per-piece test would need its own registration.
- **F1.** tr2 is excess non-equilibrium electrons, not a wall flag, and it is identically 0 here. The wall mask is the analytic it15 ring alone. Results are unchanged.
- **F2.** Sampling uses the cell that contains the point, found from the cell faces. Replacement requires a valid cell within a Euclidean distance of 2 µm. If the dropped area exceeds 20%, the decisions are void.
- **F3.** The pre-108 ns figure is a constant-power extrapolation, not a bound.
- **F4.** Two denominators are reported:
  - the source-estimate Cu (0.3–0.7 ng);
  - the contemporaneous full-grid plume Cu inventory ∫ρ·tr1 dV from each snapshot.
  The exchange-omission threshold uses the smaller of the two.
- **F5.** The output adds cumulative histories, the excess-pressure impulse on the leading set (Pa·s) and ρ_l·(V/A)·Δv, and native booleans.
- **N2.** Sensitivity S_lo_n: as S_lo, but the kinetic term counts neutrals only (n_h − n_i), to avoid the overlap with the sheath ion flux.
- **N3.** Sensitivity S_up_norad: as S_up, without σT⁴.
- **N4.** E/h_ev is called the "conditional evaporation capacity".
- **W7 note.** W7 replaces the legacy DROP source and never adds to it.

### S-v1 mode C amendment 2: enclosed-bubble regularisation (2026-12-17 ~11:15 UTC+8, after the F divergence diagnosis, before any F result past 262 ns)
- **Finding (F_L12_mC_diag, CROWN_DIAG).** The divergence at 262.0 ns starts at z ≈ 44.7 µm, r ≈ 1.9 µm, inside the axial jet. A gas pocket a few cells across is enclosed by the liquid there:
  - at 257–259 ns it sits at z ≈ 42.6–43.3, r ≈ 0.5–0.8 µm, with p ≈ 12 MPa;
  - it is carried up with the jet at about 320 m/s.

  Within one step the liquid |u| jumps from 494 m/s to 7×10⁵ m/s. All F L12 mode C variants diverge at 260–270 ns. F L11 does not resolve the pocket and survives.
- **Regularisation (numerical, declared).** With CROWN_NOBUB=1, every step, every gas region other than the largest (exterior) one is filled with liquid, using Basilisk `remove_droplets(f, -1, 1e-4, bubbles = true)`.
  - **Rationale:** in the incompressible two-phase model an enclosed gas pocket has no physical pressure, and plume gas cannot reach it. Pockets of a few cells are below resolution in any case.
  - **Ledger:** the added liquid volume is V_bub, reported in modeC.log and at the end. If V_bub exceeds 1% of V_up at any time, the result is flagged.
- **Adoption.** F mode C with CROWN_NOBUB is adopted as the F mode C result only if all four hold:
  1. it agrees with the unregularised F_L12_mC up to 260 ns (H_any and M_above within 2%, V_up within 1%);
  2. V_bub stays below 1% of V_up;
  3. X_L12_mC_nb reproduces X_L12_mC within the replica noise (X_L12_mC_r1);
  4. astra reviews it.

  Otherwise F mode C is reported as L11 only, plus L12 up to 260 ns.

### S-v1 mode C amendment 3 (2026-12-17 ~12:10 UTC+8, after astra 1217-C, before any F result past 262 ns)
astra 1217-C withheld adoption of amendment 2. Its blockers:
- the largest gas component, ranked by leaf-cell count, is not guaranteed to be the exterior gas;
- filling unrestricted cavities can erase physical ones;
- filling creates momentum.

Its fix list:
- restore the solid before filling;
- treat the diagnosis as a pocket-associated projection instability, not a proven collapse;
- tighten the adoption criteria.

**Amendment 2 status.** CROWN_NOBUB=1 is retained as a sensitivity only. Its runs F_L12_mC_nb and X_L12_mC_nb continue.

**Three independent F_L12 controls** (crown.c sha256 d35eec52…; each off by default; launched 12:08):
1. **F_L12_mC_nb2 (CROWN_NOBUB=2, N=4).**
   - Gas = non-solid and 1−f > 1e-4, tagged.
   - A component is exterior when it touches the open top or side boundary, and is never filled.
   - An enclosed component is filled only when its bounding box is ≤ 4 Δ_min (0.5 µm at L12) in both directions. Resolved enclosed cavities are kept and counted, with solid-contacting ones counted separately.
   - The solid overwrite runs first.
   - Booked: V_bub, the added axial momentum, the |momentum|, the kinetic energy and the fill count.
   - The cutoff bracket N = 2 and 8 runs when slots free up.
2. **F_L12_mC_ext (CROWN_EXTONLY=1).** Pockets are kept. The plume pressure is not applied on interface cells whose gas neighbours all belong to enclosed components. Surface tension is unchanged. Booked as A_encl.
3. **F_L12_mC_jet (CROWN_JETREF=1).** Pockets and forcing are kept. Maxlevel is forced in r < 6 µm, 0 < z < 150 µm.

**Reading.**
- If only (1) survives, the failure is pocket-intrinsic.
- If (2) survives, the plume forcing on the pockets drives it.
- If (3) survives, it is adaptation coarsening around the jet.

**Adoption (frozen now, before any of these results passes 262 ns).** A control is adopted as F mode C only if all of the following hold:
- **Completion:** it reaches 800 ns with finite solver residuals.
- **Agreement up to 260 ns** with F_L12_mC, at every 10 ns:
  - V_up within 1%;
  - M_det and H_conn within 5% or 1 µm, whichever is larger;
  - H_any within 2 µm;
  - the leading piece's identity (pool-connected or detached) unchanged.
- **Ledger (NOBUB=2):** V_bub ≤ 0.1% of V_up at every 1 ns row, and the added |momentum| ≤ 0.1% of the total liquid |momentum|.
- **Topology:** no fill of a resolved cavity (by construction), and n_keep_solid reported.
- **Robustness:** the registered F observables (rise 130–440 ns, RMSE 90–640 ns, plateau slope) agree within 10% across the surviving controls. If only one survives, it is reported as conditional on that regularisation.
- **Replica noise:** X_L12_mC_r1 against X_L12_mC, max |ΔH_any| and |ΔV_up|/V_up over 10 ns rows. Agreement with X uses 2× that noise.
- **Review:** astra reviews the result.

If none qualifies, F mode C is reported as L11 (complete) plus L12 up to 260 ns.

### S-v1a amendment B (2026-12-17 ~17:00 UTC+8, after astra 1217-B, before any gate run)
**1. Wall velocity (B6).** At VOF wall cells it is the volume-weighted liquid velocity of the cell (CROWN_POOLGEOM=2 cells), in the PLUTO frame: w_r = u_r, w_z = u_z + dD_P/dt. This replaces "nearest interface segment" in amendment A. Control solid: w = 0, and it takes precedence in the union.

**2. Table and geometry (B3/B5/F4).**
- Table format v2 is fail closed: magic SV1AWAL2, version 2, coordinate arrays, m/s.
- Frame k applies on [t0 + (k − ½)dt, t0 + (k + ½)dt).
- One geometry epoch per full step at step-start time, keyed on the step number. It is immutable through RK2 and RKL.
- Every mask change is handled by one conservative transaction (wall_move.c header), and the counters are booked.
- Before any hydro run, preflight every adjacent mask pair, plus the 2 ns subsample. Report covered and uncovered volume, maximum changed-region thickness, isolated cells, components without donors, and the maximum directional displacement.

**3. Gate tolerances (frozen; from astra 1217-B).**

*Gate 1, conservation:*

| check | limit |
|---|---|
| remap per transaction, relative | ≤ 1e-12 |
| per-step ledger | ≤ 1e-10 |
| cumulative ledger, ideal gas | ≤ 1e-9 |
| cumulative ledger, production PVTE/RKL | ≤ 1e-6 |
| missing transfers, ambient creations, invalid states, covered active sources | 0 |

*Gate 2, static regression:*

| check | limit |
|---|---|
| disabled path | bitwise against the unchanged build, same decomposition |
| stationary masks with the hook active, same decomposition | normalised L∞ ≤ 1e-12 |
| stationary masks with the hook active, across decompositions (serial, -dec 2 1, -dec 16 1) | ≤ 1e-10 |
| static wall mass, tracer and energy flux | ≤ 1e-13 |
| static wall work | 0 |
| uniform-pressure gas, \|v\|/c0 after 1000 steps | ≤ 1e-11 |

*Gate 3, analytic piston:*
- **Setup:** ideal gas γ = 1.4, ρ0 = 1, c0 = 1, piston w = ±0.2, T = 0.5, Δx = 1/400 and 1/800, frames every Δx/(4|w|) and also twice that interval, passive Cu 0.25. Also a planar axial piston on the cylindrical grid, and an annulus test.
- **References:**

| | advance | retreat |
|---|---|---|
| p2 | 0.9397205673 | 0.5367481986 |
| ρ2 | 1.2157091796 | 0.8153726976 |
| wave speed | 1.1271742650 | 0.76 (rarefaction tail) |
| impulse | 0.4698602836 | 0.2683740993 |
| work | 0.0939720567 | −0.0536748199 |

- **Limits (coarse / fine):**

| quantity | coarse | fine |
|---|---|---|
| shock speed | 3% | 2% |
| plateau p, relative to the jump | 6% | 4% |
| plateau v | 5% | 3% |
| plateau ρ | 8% | 5% |
| impulse and work | 5% | 3% |

- **Also required:**
  - Cu error ≤ 1e-11;
  - geometric residual ≤ Δx;
  - fine-grid L1 ≤ 0.85 × coarse;
  - no failure counters;
  - advance–reverse runs across an MPI cut, with restarts before, after and between switches, agreeing to ≤ 1e-10.

### S-v1a amendment C: liquid geometry for the paired runs (2026-12-17 ~18:35 UTC+8, before any paired run)
**Primary geometry.** X_L12_mC: mode C, whole-interface it15 gas pressure, the coupled spatter model of panel 1216.
- Table: /root/T095/wall_X_L12_mC_v2.bin on bvrop8c, sha256 99632065…, 801 frames.
- Preflight:
  - at most 18 covered and 16 uncovered cells per frame;
  - largest changed component 12 cells (12 in z, 6 in r);
  - 0 uncovered components without donors.

**Registered geometry (amendment A), kept as the second scenario.** X_L12_pc: S-v0 mode A.
- Table: wall_X_L12_pc_v2.bin, sha256 aac79a15…
- Preflight: at most 19 / 15 cells; largest component 7 cells; 0 without donors.

**Mandatory F bracket.** Stays as registered (F pressure on the X pool, F_L12_pc). F mode C has no complete L12 geometry (divergence at 262 ns, DECISIONS 16:10). This scenario is skipped unless compute allows, and the skip is reported.

**Metrics.** The decision rule (G, E, signed G < 3 µm, and so on) is unchanged and is evaluated for each geometry separately. A split between the two X geometries is reported as model dependence.

### S-v1a amendment D (2026-12-17 ~21:00 UTC+8, after the union preflight, before any scored run)
**1. Floor compliance (amendment A).** VOF wall cells whose centre lies below the control depth (z_P < D_P(t)) are removed from the tables (scripts/wall_table_floorfix.py). Tables v2b sha256:
- X_L12_mC: b216a001…
- X_L12_pc: 73dc2bc8…
- F_L12_pc: d598f3fa…

The union preflight then shows floor overlap 0 for all three.

**2. Topology fallbacks.** These are conservative and booked; they are not silent:
- **(a) Trapped cover.** A covered cell with no old-gas path to persistent gas routes its content through any cells to the nearest persistent-gas cell (BFS; ties as in the alignment order). Counted as fb_cover.
- **(b) Donorless uncover group.** The group takes all persistent-gas cells at the minimal BFS distance as donors. Groups that share such a donor are merged, so every donor is debited once. Counted as fb_groups.

The maximum fallback distance (cells) is recorded. A group still unresolved aborts the run (fail closed).

**3. Union preflight (VOF ∪ control, strides 1 and 2) of the v2b tables:**

| table | donorless | trapped | when |
|---|---|---|---|
| X_L12_mC | 2 | 1 | 488, 793 / 532 ns |
| X_L12_pc | 0 | 0 | |
| F_L12_pc | 14 | 20 | 165–255 and 593 ns |

**4. Reporting.** Paired-run results report the fallback counts, volumes and distances.

**5. Adoption threshold.** For the primary geometry, fallback volume must stay ≤ 1% of the covered/uncovered volume over the run. Otherwise the result is labelled "topology-limited".

### S-v1a amendment E (2026-12-17 ~21:15 UTC+8, before any formal gate run)
**1. Runtime composition clock.** VOF wall cells are clipped below the control crater depth at each epoch time, using the same continuous clock as the control (wall_move.c build_mask, lip_crater_depth). Floor overlap is therefore 0 at runtime by construction.

**2. Intentional numerical change at thin walls.**
- A gas cell whose adjacent solid run is no thicker than NGHOST (2 cells) and has gas behind it is reconstructed at first order when a wall table is active.
- Reason: the reference mirror fill (FluidInterfaceBoundary) writes such cells from both sides, which contaminates the gas-side slope (astra 1217-D B1, reproduced).
- Gate 2.2 is therefore evaluated as follows:
  - **(a) Thick stationary walls.** Table-on against legacy must agree to 1e-12, same decomposition. A local serial check already passes bitwise: 16 × 500 cells, a 3-cell-thick ledge plus the bottom block, inflow −0.2, T = 0.01, gas-cell differences exactly 0.
  - **(b) Thin stationary walls.** Table-on is compared against itself across decompositions (≤ 1e-10). Its difference from legacy is reported, not gated.

**3. Decomposition rule.** A rank must own at least NGHOST cells in each decomposed direction (astra 1217-E). MPI gate runs use at least 32 radial cells.

### S-v1a amendment F (2026-12-18 ~17:20 UTC+8, after astra 1218-G; registers two engineering rules already in code, before any scored run)
**1. Replay straddle (lip_glue.c, 58d23a71).** In read mode a replay record can fall on a floor ring that the legacy ring wall covers at the replay step, because the replay and control step sequences differ by roundoff-driven dt.
- The amount is moved to the first open cell above, in the same column, and booked.
- The run aborts if a ring stays covered for more than 4 consecutive calls, or if its column has no open cell.
- **Validity rule for scoring.** Each straddle event must also be verified against the control's own open intervals. The event is a clock shift only if the control had that ring open during the record's [t0, t0+dt] for at least part of the interval, and the cover started less than one control step before the replay step. Any other event is a genuine source conflict and invalidates the pair (PREREG S-v1a item 4).
- Required audit: per-ring and per-time mass, energy and axial impulse of all straddles, and a check that every replay stream covers its interval completely and contiguously, with identical grid, decomposition and input hashes.

**2. Droplet parcel weights (ed049fa6).** The v1j drop_W and v1r par_W weights sum only over cells that the update loop sources, i.e. solid cells are skipped.

### S-v1a amendment G: common numerical safeguards (2026-12-18 ~17:20 UTC+8, after T109 NaN aborts and astra 1218-G; frozen before implementation)
**Status.** Scoring of S-v1a is on hold. ctrlW800 does not qualify as the paired control: it logged 9.65e7 ConsToPrim T_CUT_RHOE messages, it has cold cells below 200 K, and its energy repairs are unbooked. It stays as engineering evidence. All rules below apply identically to both arms. Any rule that changes the control requires a fresh write-mode control, a new replay stream and re-run gates.

**G-1 PVTE guard (common).**
- Before any repair, every hydro and parabolic stage checks: finite U; ρ > 0; internal energy after kinetic subtraction; the EOS inversion status; and 0 ≤ ρY ≤ ρ (roundoff tolerance 1e-12 relative).
- The undefined gmm1 read for non-IDEAL EOS on E < 0 (Src/HD/mappers.c) is removed. An invalid state is rejected, never silently rewritten.
- A valid state at an exact table endpoint is distinguished from a below-range state; both are counted.
- Every event logs the operator, cell, stage, raw state and attempted correction.
- No accepted repair may change mass, Cu, momentum or energy. Rejected trials are reported separately.

**G-2 Positive parabolic (RKL) update (common).**
- The stage count uses the receiving-cell explicit rate Σ A_f κ_f / (V ρ c_v Δx_cc) over open faces, plus the matching Cu diffusion bound, with the global maximum.
- On an inadmissible stage, the whole pre-RKL state is restored on all ranks, the parabolic interval is bisected, the coefficients are recomputed, and both halves are retried.
- LipSource is applied once and the geometry stays fixed. The run fails closed after 8 bisections (≥ 1/256 of the interval) or on no representable progress.
- Fluxes: one matched (ρY, E) flux per internal face, including dh·F_Y; zero flux on wall faces. There is no local freeze, clipping or energy credit.

**G-3 Bounded PLM faces (common).**
- After limiting and thin-wall handling, and before the final mirrors and PrimToCons, each gas cell's two faces are tested against the centre-to-neighbour intervals for ρ, p and Cu fraction, and for PVTE admissibility.
- On a violation, both faces of that cell are set to the centre value for all primitives.
- The rule applies identically to reconstructed halo cells in both directions. An invalid centre is rejected.
- Only shared Riemann fluxes change, so internal conservation is pairwise. Activations are counted by direction and site.

**Thermodynamic coverage (report, not repaired).**
- Count states below the EOS table (ρ < 1e-5 kg/m³ or T < 200 K) separately from inversion failures, by time and region.
- If the resolved flow needs these states, a wider validated EOS and transport range must be registered before scoring. Table clamping is not presented as physics.

**Rejected:** G1 (production mass floor). **Deferred:** pocket flattening (G2) and mesh smoothing (G4). Each is revisited only if G-1 to G-3 fail.

**Acceptance (engineering, before any new pair).**
1. Unit tests: negative-E PVTE rejection, both table edges, nonfinite input, Cu bounds.
2. RKL: insulated high-contrast diffusion and cold-expansion tests, timestep halving, and the 46957 / 47045 restart.
3. PLM: the F triplet with the rank cut moved off the grid jump, and the 45.13 ns restart.
4. Re-run: the static, thin-wall MPI, piston and restart gates (amendment E), and the same-build wall-disabled bitwise check.
5. Fresh ctrl (write mode) and dry X_mC, X_pc and F_pc through 800 ns, with zero accepted invalid states.

**M2 consequence.** If acceptance 1–5 is not complete by 12-20 12:00 UTC+8, the M2 package uses fallback tier 2 (the mode C composites plus the heating and Cu-source ledger). S-v1a is then reported as engineering status, unscored.

### S-v1a amendment G-4: thermodynamic coverage (2026-12-18 ~17:00 UTC+8, after T110 interim, before any run on new tables)
**Trigger.** With G-1 failing closed, both restarts stop on states below the table, not on a solver error:
- X at step 46107: ρ 0.055 kg/m³, p 2.64 kPa, i.e. T ≈ 167 K as ideal air, at (11.25, 0.375) µm.
- F at step 13428: (9.75, 0.125) µm.
- The archived it15 has 7.3e7 such repairs, at 125–610 ns and r < 30 µm.
Adiabatic expansion of ambient gas below 200 K, and near-vacuum pockets, are resolved states of the flow. The table (log10 ρ ∈ [−5, 3], T ∈ [200 K, 3e5 K]) must cover them. Rule G-2 deals with stiffness only; G-4 deals with range.

**Rule.**
- All solver tables used by the it15 setup (the EOS, transport and optics set, including derived fields) are rebuilt with the same builder and the same physics. The axes are a strict superset of the old ones: the same node spacing, extended down to T ≈ 19 K (51 extra log T nodes) and ρ = 1e-8 kg/m³ (30 extra log ρ nodes). The Y_cu axis is unchanged.
- Every old node must be bitwise identical in every field. Lookups strictly inside the old range are then unchanged, which is checked.
- New nodes must satisfy these physics checks:
  - Below 500 K: ionization ≤ 1e-12, p = ρkT/μ̄ within 1e-6, and e consistent with the frozen-composition c_v (Cu as a monatomic vapour; supersaturation is not modelled and is noted).
  - Low-ρ nodes: continuous Saha extension; derivatives are reported at the old boundary.
- Optics at T < 200 K: the thin emission is ~0 by construction and is checked.
- Nothing is tuned. Cu condensation in the cold expansion is out of scope and listed as a limitation.

**Consequence.** These are new common tables, so the fresh control, the replay stream and all amendment E/G gates run on them. The archived it15 stays the user's reference. Its 7.3e7 repairs are quantified (T110 part 0b) and reported.
- **(G-4 addendum, 2026-12-18 ~17:00 UTC+8, after the T111 bracket failure, before any extended table was produced.)** Neutral cold limit in the charge solve (src/lipsim/eos/mixture.py equilibrium and saha.solve).
  - If the charge-neutrality residual is already negative at the bracket's lower end, log n_e = −600 (n_e ≈ 1e-261 m⁻³), the equilibrium ionization is below what double precision can represent. In that case n_e is set to exp(−600) and the neutral (atomic and molecular) equilibrium is taken. For example at 19 K, ln n_e ≈ −χ/kT ≈ −4600.
  - Every node where the old bracket succeeded takes the unchanged path, so old nodes stay bitwise identical (checked).
  - The branch is counted, and every node that takes it is listed in the T111 report with its max |charge| / n_tot.
- **(G-4 addendum 2, 2026-12-18 ~17:20 UTC+8, after the T111 cold molecular overflow, before any extended table was produced.)** Frozen composition below the old edge.
  - Rule: for T < T_FREEZE = 199 K, `equilibrium()` takes the species densities of the T_FREEZE equilibrium at the same ρ and Y. This is fully associated N2/O2, with ionization ≤ 1e-72 m⁻³. It then recomputes p and u at T with the unchanged species-energy formulas (translation, RRHO rotation and vibration, electronic levels).
  - Rationale: association and neutralisation are already complete at 200 K, so the composition shift between 200 K and 19 K has no effect on p or e at double precision.
  - Every T ≥ 199 K takes the unchanged path, so old nodes are unaffected.
  - Local check on a 4 ρ × 3 Y sample from 1e-8 to 1e3 kg/m³: p = nkT holds to 1e-12. Mean c_v over 19–200 K is 715.07 J/kg/K for air (5/2 R/M = 717.6) and 196.26 for Cu (3/2 R/M = 196.2).
  - Cu condensation is not modelled (limitation).
- **(G-4 addendum 3, 2026-12-18 ~18:15 UTC+8, after the T111 probe found α1064 ≈ 9e117 m⁻¹ at 19 K, before any extended table was produced.)** Optics below the old edge.
  - The Unsöld ff+bf term K·ne·ni·(e^{hν/kT} − 1) assumes Saha-consistent ne·ni. With the frozen composition of addendum 2 that consistency is lost, and at 19 K e^{hν/kT} ≈ e^{705}.
  - Rule: for T < T_FREEZE, the optics fields (alpha1064, nec_thin, nec_trap, population fields) are evaluated on the T_FREEZE state. The neutral cold gas is optically inert at 1064 nm and does not emit. EOS and transport (κ, D, dh/dY) use the actual T with the frozen composition.
  - Local probe: α1064 ≤ 1.5e-95 m⁻¹ and nec_thin ≤ 1.1e-79 at 19–158 K. κ and D scale as ~√T.
  - Old nodes are unaffected.

### S-v1a amendment G-5: fixes after astra 1218-H (2026-12-18 ~20:40 UTC+8, before any scored run; T112 demoted to unscored diagnostics)
All items are common to both arms. Any qualification before these are in place is void.
- **G-5A thin-wall predicate is global (blocks moving runs).** The amendment E thin-wall test (solid run ≤ NGHOST with gas behind) and the G-3 decision are evaluated from the global wall mask (the table frame and the control union by global index), not from the rank-local halo. Both owners of a face therefore make the same decision. Acceptance:
  - runs of 1–4 solids, one cell behind each MPI cut, in both orientations;
  - the astra 1218-H stencil (dryX_pc2 DBL 18, row j = 6, cut at r = 6 µm);
  - moving and zero wall speeds;
  - serial, shifted and 16-rank layouts;
  - both copies of every gas-face flux (mass, Cu, momentum, energy) equal to 1e-14 relative.
- **G-5B source-path guard.** The post-LipSource conserved state is validated with the G-1 checks before any energy inversion. True table endpoints are distinguished from out-of-range values with an energy tolerance scaled by |E| and K (not a fixed 32ε). Raw ρY is kept for accounting (no clipping in the ledger). An invalid state is rejected (fail closed), never overwritten. Acceptance: high-kinetic-energy endpoint cases just inside and just outside the range, in both directions.
- **G-5C one parabolic rate convention.** The main.c timestep cap uses the same dt_exp = CFL_par / rate as rkl.c, and cap hits are counted. The stage-time offset follows RKL2 (w1/3 at stage 1).
- **G-5D complete audit.**
  - Every rejection, restoration and PLM activation is recorded with site, reason, operator and action, in compact per-rank files.
  - Owner-only unique counts.
  - The terminal summary is written before the log closes.
  - Below-old-range residence (mass, energy and emission fractions) is reported by time and region.
  - Replay straddles are recorded at full precision (ring, interval, destination, transfer) for the amendment F audit.
- **G-5E scale-normalised Van Leer.** The limiter is evaluated on scale-normalised differences, so trace-Cu subnormal arithmetic cannot trigger G-3. The G-3 interval postcondition is unchanged. Subnormal-triggered activations are counted separately in the old build for comparison.
- **Slab gate.** The registered second-order criterion (≥ 3.5) stays. It is decided by astra 1218-H §2 tests 1–3: a self-converged fixed-end-time sequence, a smooth discrete eigenmode with fixed and adaptive stage counts, and a forced-rejection rollback equivalence check.
  - If the smooth test passes and only the stiff slab misses, the miss is recorded as a regime property, not a defect.
  - If the smooth test fails, the implementation is defective and qualification stops.
- **G-3 trigger unchanged** (the interval rule stays; no post hoc narrowing).
- **G-4 tables accepted** as a conditional gas model, with the reporting and edge-derivative checks of astra 1218-H §4.
- **Requalification:** all of the above, plus the B/E static and piston gates with measured spatial L1 and geometric residual, same-build wall-disabled identity, cold expansion, and complete ledgers (≤ 1e-12 remap, ≤ 1e-10 per step, ≤ 1e-6 cumulative, zero accepted invalid states). Then fresh ctrl (write) and the three 800 ns dry arms. The amendment F record audit comes before scoring.
- **Deadline unchanged:** if this is incomplete by 12-20 12:00 UTC+8, M2 uses fallback tier 2.

### S-v1a amendment G-6: fixes after astra 1219-A (2026-12-19 ~07:40 UTC+8, registered before any implementation or run; S-v1a is unscored in M2)
T113 step 3 failed on 1676d5a9: X G-2 depth 8 at 84.066 ns, and F G-5B at step 13420. astra 1219-A diagnoses three separate defects. All fixes are common to both arms. None changes material physics, the v1s flux and energy laws, the tolerances or the depth limit.
- **G-6A RKL increment form (arithmetic only).** The existing RKL2 stage combination is evaluated as U₀ + μ(Uⱼ₋₁ − U₀) + ν(Uⱼ₋₂ − U₀) + the same RHS terms. Stage increments are stored relative to U₀. The common Cu and enthalpy flux, the 1e-12 Cu bound, raw Cu accounting, depth 8 and collective rollback are unchanged. Forbidden: widening the tolerance, clipping, or raising the depth.
  - Acceptance:
    - bitwise zero-RHS invariance at both Cu bounds for all stage counts;
    - a nearly pure nonuniform Cu transport test;
    - stage-by-stage conservation;
    - smooth-eigenmode orders unchanged (G-5 slab test 2);
    - X restart to 90 ns.
  - If X still fails, the accepted drift is traced before any algorithm change.
- **G-6B inactive solid–solid faces.** After the final mirrors and before conversion, a face pair with both cells solid gets valid, identical scratch states. Alternatively, it is excluded consistently from conversion, Riemann and timestep evaluation. Gas–gas and gas–wall states, traction, work, flags and all owned conserved data are unchanged, and no ledger credit is taken. The G-1 guard stays global.
  - Acceptance:
    - frame 63 of dryF_pc_G, both on and off a cut;
    - active fluxes and timestep bounds identical to the G-5 build where no solid–solid face exists;
    - the static and piston gates repeated.
- **G-6C joint wall/condensation source integration (numerical amendment).** Wall cooling, radiation and Hertz–Knudsen recondensation no longer each spend the initial internal energy independently. The LipSource interval is integrated either with a joint wall/condensation solve, or with conservative local substeps that recompute the rates on the evolving gas state.
  - Rules:
    - gas admissibility is enforced at every substep;
    - the specified rates are integrated over the full interval;
    - there is one committed LipSource call per step, with the same geometry and replay interval;
    - mass, Cu, both momentum components and energy are each charged once to their matching ledgers, with equal and opposite target transfers;
    - no laser, parcel or replay credit is duplicated on retry.
  - Forbidden: a new energy floor, or an arbitrary mass cap.
  - Acceptance:
    - convergence against refined source integration;
    - no accepted repair;
    - both T113 F restarts (16 and 15 ranks) to 50 ns;
    - an extended F run through frame 63.
- **G-6D audit flush.** Rejection records and source audits are flushed before MPI abort. The source audit records actual dt, pre-source U, T, Ts, the intermediate wall and radiative debits, Δm, effusive energy, momentum and final U.
- **Requalification:** the full G-5 list on the G-6 build, then a fresh ctrl (write) and the three 800 ns dry arms. **Schedule:** this is post-M2 engineering work. M2 reports S-v1a as engineering status with the T113 and 1219-A record. The registered 12-20 12:00 fallback decision is unchanged.
- **(G-6C addendum, 2026-12-19 ~09:00 UTC+8, frozen before any G-6C implementation or test.)** The G-6C algorithm and its numerical checks are adopted verbatim from results/S-v1a_gates/astra_1219C_G6C_spec.md, file sha256 prefix 2a3e7acf1d3df42c. Its "proposed" values become binding:
  - Heun local substeps at the open physical floor; one outer LipSource transaction (replay, parcels, optics and clock once);
  - controller θ = 0.01, β = 0.4; at most 8 successive halvings per proposal; at most 65,536 accepted substeps per cell or column, as a fatal diagnostic;
  - accuracy: maximum scaled error ≤ 1e-3 against the independent midpoint reference; refinement (h/2, h/4) must decrease the error until it is ≤ 5e-5; smooth wall-relaxation order ratio ≥ 3.5;
  - local closure ≤ 1e-12 of the gross magnitudes; |Σh − H| ≤ 8ε·H; the dump-17 reconstruction reproduces −46.50272035 to within 1e-5 J/m³ before the new integrator is applied;
  - trajectories and repeated gates exactly as the spec's §5 tables.
  - Any later change to these values needs a new dated amendment and review **before** the affected test is rerun.
- **(G-6C.1, 2026-12-19 ~10:35 UTC+8, registered before any rerun of the T116 case list; the text was written and reviewed by astra 1219-D.)** Signed-rate crossing quadrature for condensation, adopted verbatim from results/S-v1a_gates/astra_1219D_review.md §2 ("Exact rule" items 1–5 and "Tests to freeze with the change"), file sha256 prefix 66c8cc489932e309.
  - **Rule.** When the two Heun stages of the continuous Hertz–Knudsen driver g strictly bracket zero, the positive part is integrated with the linear active fraction λ = b/(a+b). Mass, momentum and energy transfers use the positive stage's carried properties. All other pairs keep the existing arithmetic bitwise.
  - **Unchanged.** The physical law, guards, θ, β, controller, work and retry limits, the 1e-3 accuracy limit, the refinement criteria and the midpoint reference.
  - **New frozen tests.**
    - Analytic switch quadrature at 1e-12 relative, at ξ = 0, 1/16, 1/4, 1/2, 3/4, 15/16 and 1.
    - Invariance and rollback: same-sign, zero, disabled and veto pairs stay bitwise unchanged.
    - Actual PVTE: dump 17, all eight original rate cases, the >half-Cu case, and the reverse fixture (T₀ = 2700 K, Ts = 1800 K, Y = 0.5, H = 2 wall times).
  - **On a miss:** stop and preserve the stage trace. No second method and no relaxed criterion is pre-authorised.
- **(X gate, 2026-12-19, astra 1219-D §3.)** The G-6A X dump-33 → 90 ns gate is kept.
  - Interim milestones: the first successful frame-85 and frame-86 transactions (84.5 and 85.5 ns), each with its next full step and ledgers.
  - A continuous chain of verified same-build native checkpoints is allowed. No time skip and no substitution of a dump from another trajectory.
  - Opt-in instrumentation on the next build: record the global maximum parabolic rate (owner, indices, channel, stencil terms) for diagnosis only. Never change rmax_par, faces, density or CFL on that evidence.
  - If the gate cannot be completed, it is reported as open.
- **(G-6C.2, 2026-12-19 ~10:50 UTC+8, registered before any further G-6C test; text and review by astra 1219-E, sha256 prefix 01832e062b8f363a.)** Refinement verification protocol only.
  - **Record.** The frozen T116 G-6C.1 mixed wall-cooling result stays a FAIL under the conservative reading, with h/4 error 5.59e-5 > 5e-5.
  - **Independent rationale.** The frozen limits require a factor of 20 between the 1e-3 base error and the 5e-5 target. Two halvings at second order give only 16. Three halvings (factor 64) is the smallest whole number that spans the range. This argument uses no measured error.
  - **Rule.** For every local PVTE fixture (both dump-17 inputs included), compute E_k for k = 1, 2, 4, 8 against the same settled midpoint reference, with rates and brackets recomputed on k equal subdivisions of each accepted interval.
    - E₁ ≤ 1e-3.
    - For k = 2, 4, 8: if E(k/2) > 5e-5, then E_k < E(k/2); otherwise E_k ≤ 5e-5.
    - E₈ ≤ 5e-5 in every case.
    - E₄ and its original disposition are published.
  - **No** extrapolated pass, selective extra level or h/16. Every other tolerance, reference rule, controller, rate and smooth ratio (≥ 3.5) is unchanged. Stop on any miss.

### S-v1a amendment B-1: exact analytic piston mask (2026-12-19 ~20:00 UTC+8; registered before any rerun; astra 1219-J, sha256 prefix 72dc6d2485397f42)
- **Record.** The slow-advance B Gate 3 density L1 ratio failed on every build: T110/T113 0.997537, T115/T117 0.993289, against 0.85. These failures stay in the record.
- **Independent rationale.** The original generator (commit aab576bc) specifies strict z_c < w·t_k. Its floating-point comparison of two separately rounded coordinates violates that specification at exact ties: 14/40 coarse and 21/80 fine early covers, and 41 irregular fine gaps against 4 coarse. The correction restores the registered intent and is defined before any rerun.
- **Rule (analytic piston fixture only).** solid iff m·[2(j − N/5) + 1] < 2σk, in integer arithmetic. Equality is gas. Here m = 4 (native) or 2 (slow) and σ = sign(w).
- **Unchanged.** Speed, frame clock and phase, both grids, terminal time, solver, references, gas domain, volume weights, the per-field 0.85 limit, all eight cases, and all other B gates. No tolerance band, cadence substitution or near-wall exclusion.
- **Procedure.**
  1. Verify every mask before any hydro run: the exact predicate, both signs, both cadences, both grids, uniform interior switches every m frames, and correct initial and terminal volumes. Keep the old and new hashes and the frame-difference list.
  2. Rerun the eight cases on the same frozen solver. The collector must fail explicitly on any fine/coarse miss.
  3. Report the corrected result together with the old failure. If slow advance still misses, Gate 3 stays open as a staircase/remap limitation, and the local compression and entropy budget are investigated before any solver change is proposed.

### S-v1a amendment B-2: radial annulus fixture for B Gate 3 (2026-12-19 ~21:15 UTC+8; registered before any reference computation or run; astra 1219-K, sha256 prefix 6304a3b86a736961)
- **Gap.** Amendment B names a radial annulus convergence test but registered no radii, transverse extent, reference or post-wave rule. This addendum fixes those choices before any computation. It is derived from the B-1 planar precedent: the interval is translated by +0.25 and made radial.
- **Adopted verbatim** from results/S-v1a_gates/astra_1219K_annulus_spec.md:
  - **Setup.** Cylindrical domain r ∈ [0, 1.25], z ∈ [0, 0.04]. Piston R(t) = 0.25 + 0.2σt, both signs. N = 500 and 1000 by 32 cells. m = 4 (native) and m = 2 (slow), Δt_f = Δr/(m|w|), T = 0.5.
  - **Mask and solver.** The integer mask (B-1 predicate on i). The frozen T117 B-1 ideal executable.
  - **Reference.** An independent, continuously moving 1-D cylindrical Euler reference per sign, with its own settling rule.
  - **Tests.** Full-domain volume-weighted norms with 12 per-field fine/coarse ≤ 0.85 tests, plus the cylindrical ledger.
- **Unchanged.** All other B limits and the B-1 rules. Any later change needs a new dated amendment before the affected run.
- **(B-2.1, 2026-12-19 ~22:10 UTC+8; registered before any new projection or run; astra 1219-L, sha256 prefix 3e05f28baa86d50e.)**
  - **Record.** The B-2 advance reference stays "reference inconclusive" at M = 64000, and the original projections are preserved. Gate 3 stays open (planar part passed under B-1).
  - **Independent rationale.** Centre samples of a solution with a discontinuity are not a convergent observable: an arbitrarily small shift of the front across a target centre changes the sampled norm by the full cell weight. Conservative shell means, by contrast, satisfy Σ V_i |avg_i(A) − avg_i(B)| ≤ ∫|A − B| dV.
  - **Change.** Use the conservative shell-average projection specified in results/S-v1a_gates/astra_1219L_review.md §3, applied identically to reference certification and to scoring.
  - **Unchanged.** All limits, both grids, the terminal time, the cap, and the 12 per-field 0.85 tests.
  - **Not allowed.** No fitted allowance, no moved terminal time, no dropped samples, no separate operators for certification and scoring.

### S-v1a amendment H: paired control on the conservative table path (2026-12-20 ~00:20 UTC+8; registered before any replacement test; astra 1219-N, sha256 prefix 5943fc4b53203546)
- **Record.** Production Gate 1 failed on the table-absent control:
  - the legacy ambient release at step 183 creates unfunded gas (0.339 mass and 0.071 energy per radian);
  - hydro-first covers lose gas, including Cu (step 340).
  The moving arms do not share either error. The failed control and its measured terms are preserved.
- **Independent rationale.** The registered geometry-only comparison (PREREG ~L1158) requires that removing the added VOF geometry leaves the same numerical experiment: the same transition timing, routing and conservation laws. A table-absent control uses a different operator and violates that requirement whatever this result shows.
- **Rule.** The paired control uses a verified SV1AWAL2 table with the same coordinates and 801-frame clock as the moving tables. All VOF bits and velocities are zero; CROWN_ON and the continuous crater/crown inputs are kept. So the union equals the control ring with w = 0.
  - One step-start transaction runs before either operator, using the existing conservative cover routing and the shared-donor merge.
  - There is no ambient source and no new material law.
  - The table-absent path stays only as a diagnostic and a disabled regression.
- **Repeat scope** (astra 1219-N §4, pre-registered):
  - both operator orders, with simultaneous covers and releases;
  - nonzero Cu;
  - repeated boundary calls;
  - cut and switch restarts;
  - identical geometry with zero added VOF on both sides;
  - a diagnostic writer with a matched read;
  - stage clocks, source admission, amendment F open intervals and complete ledgers.
  - The 1219-M production balances are repeated from 0 to 46 ns for the replacement control and both moving F layouts. Limits: ≤ 1e-12 per transaction, ≤ 1e-10 per step, ≤ 1e-6 cumulative PVTE, ≤ 1e-9 ideal, and zero forbidden events.
  - X finishes on the final build.
- **Unchanged.** The executable, the it15 ring inputs and every numerical limit. Under G (L1471) a fresh writer and new reads follow requalification.

### S-v1a amendment H.1: replay endpoints and complete packet consumption (2026-12-20 ~10:55 UTC+8; registered before any implementation; astra 1220-B, sha256 prefix 6681b94b8cecdbc7)
- **Record.**
  - astra 1220-A §3.1 found that, on the 46 ns H diagnostic stream, the reader's replay clock ends 37 ULP before the writer's. The final writer packets are therefore not fully consumed.
  - The existing checker did not test the tail. Its receipt check summed rings per rank.
  - That stream and its finding are preserved unchanged as regression evidence. They are not certified.
- **Independent rationale.**
  - Each writer packet is a uniform measure on its hydro step, and the reader must divide that measure exactly once.
  - Two strictly increasing partitions of the same closed span have half-open intersections that partition both lists exactly.
  - Accumulating rounded dt_SI on separate sides does not commute with the hydro clock, so two correct runs can end on either side of each other. The represented PLUTO step endpoints give an exact common coordinate.
  - No measured distance or amount sets any rule.
- **Rule.** Binding text: results/S-v1a_gates/astra_1220B_replay_clock_spec.md, §§2–4.
  - Use one ns time coordinate with a span declared before the run.
  - Latch the step endpoints (a, b = RN64(a + d)). Physical dt_SI and all physical source integration stay unchanged.
  - Use a new RPL2 stream format.
  - The reader consumes in order with a cursor (q, x). Shares are duration-weighted directly: f = RN64(RN64(hi − lo) / RN64(v − u)).
  - At the stop time, require full exhaustion on every rank.
  - Checkpoints are versioned.
  - An independent exact-rational checker verifies every record, call, ring and destination. The tolerance is ≤ 1e-12 of the gross shares in each group, and exactly zero for a zero gross. A missing interval always fails.
  - All §4 tests apply: aligned and shifted, rounding and end cases, negative controls, integrated G-6C, native split.
- **Repeat scope** (astra 1220-B §5):
  - candidate §4 checks;
  - a fresh H 46 ns write, step-for-step identical in physics to the frozen H writer;
  - a seal, then a fresh matched read with full receipts;
  - H restarts against the new parent;
  - zero-start F16/F15 moving checks;
  - T117 addendum items 5–10.
  Limited carry-forward applies only after an identity and diff review. Any change to the common physics path triggers the full 1219-I §4 and 1219-C §5 requalification.
- **Unchanged.**
  - physical source dt and the admission law;
  - the G-6C local clock (8εH);
  - every numerical limit;
  - amendment F and 1219-C routing;
  - the hydro update.
- **Not allowed.** No snapping, clipping, extra intervals, minimum of the two end times, tolerance increase, credit assigned to the last receipt, or ledger adjustment.
- **Release.** No automatic release. The 800 ns campaign needs a separate clearance (1219-M §3). The 46 ns streams carry no production credit. S-v1a stays unscored for M2.

### S-v1a amendment H.2: layout-independent source sums (2026-12-21 ~06:00 UTC+8; registered before any implementation or changed-path run; astra 1221-B final, sha256 88a57edcdda2b7a3; review astra 1221-C)

- **Record.** T117 item 9 failed the changed-cut exact epoch check at 7861 and later fields differed. Step 3b (`f959331b`) reproduced the frozen prefixes and miss. Equal open-ring terms gave different PE denominators under different rank grouping. A later admitted difference survived into owned state at 7796 and propagated to the kind-2 limiter and the dt used at 7805. See `results/S-v1a_gates/astra_1221C_review.md`. Frozen item 9 stays FAIL.
- **Independent rationale.** Repartitioning preserves the physical quadrature and must preserve the source and future inventory at a restart. Summing rounded owner subtotals makes the arithmetic depend on ownership. Fixed physical order defines one serial result for every partition. A passivity comparison for replay must hold that arithmetic fixed in both members.
- **Rule.** Adopt `results/S-v1a_gates/astra_1221B_final.md` §§1–5, SHA-256 `88a57edcdda2b7a3674bb80d49c192cbc09e706f38dd5abf88c5109e18b22869`. Assemble unique eligible owner terms by global key without floating addition between owners. Fold once per scalar in increasing physical order with binary64 rounding after every addition. Cover PE `m_gas`, droplet `drop_W`, both `par_W` channels and actual limited `par_ev` per parcel. Keep Knight local. Validate ownership and agreement and fail closed. Apply §5's quoted replacement verbatim in place of H.1's frozen-writer identity clause and corresponding frozen F witnesses. The reference is T117 plus H.2 alone, replay off. Preserve historical same-input comparisons.
- **Repeat scope.** Complete the independent shadow archive first. Freeze both diffs, the reference, the combined candidate and all derivatives. Require arithmetic, active late-source and negative controls, and both dump-14 layouts through 7870. Apply full H.1 §5.4, 1219-I §4 and 1219-C §5 as amended, including X, F, B/E, G, H, T117 items 5–10 and all H.1 isolated, native split and receipt tests. Review before any 46 ns work. Use one fresh combined zero-start H writer to exactly 46 ns, one immutable seal, a fresh matched read through exhaustion, all three switch/cut restarts against that parent, and both zero-start moving F layouts. Require final §5 passivity, observer identity and full balances. Stop on the first miss.
- **Unchanged.** Physical model, input tables, masks, support, term expressions, source interval and dt law, caps, admission, parcel limits, F routing, H control, H.1 endpoints and receipts, G-6C integration, checkpoint semantics, ledger rules, all tolerances, exact restart columns and terminal field bytes.
- **Not allowed.** No floating rank-subtotal reduction for the four sums, privileged layout, fit to a historical answer, new global Knight factor, packet correction, ledger adjustment, forced dt, tolerance change, retrospective credit or limited carry-forward for the changed common build.
- **Release.** No automatic release. A separate clearance is required for a new 800 ns production writer. Validate and seal it before X_mC, X_pc and F_pc reads. No diagnostic stream earns production credit. S-v1a remains unscored for M2.

- **Replacement clause (verbatim, per the Rule above):**

  > For the combined H.1 + H.2 build, replace H.1’s identity to the frozen H writer and the corresponding frozen F16/F15 witnesses with the following test. From zero to exactly 46 ns, compare the fresh H writer and both replay-off moving F histories, each on its own layout, step for step against frozen T117 plus H.2 alone with replay off and identical live inputs. Require bitwise equality of physical clocks and dt, owned fields, wall epochs, masks, admissions, ring packet components and physical ledgers. Exclude only versioned replay metadata and added audit fields. Demonstrate observer identity to each parent. Keep frozen T117 as the historical arithmetic control under 1221-B final §5. All within-build identities, exact restart criteria and H.1 seal, consumption and audit requirements remain in force.


### S-v1a amendment H.2 clarification H.2-a: restart boundary rule (2026-12-21 ~09:00 UTC+8; registered before any H.2 checker acceptance or rerun; astra 1221-F)

- **Record.** The T117 after-switch restart (PID 35200) matched every evolved row, ledger and DBL, but the parallel checker's raw-shape assertion tripped on the parent's pre-advance phase-2 analysis row at the restored step. astra 1221-F rules it PASS with a recorded checker defect under the original 1220-A protocol. The before-switch seed shows the same pattern. Changed-cut and item 9 remain FAIL.
- **Independent rationale.** The frozen driver (`main.c:146–164,206–212,798–811`, `init.c:59–60`, `wall_move.c:562–605,618–630` at cce6d7c0) runs scheduled analysis before advancement and skips it on the first restarted step. The parent therefore emits 2 → 0 → 1 at the seed, while a restart emits 0 → 1. The seed observation precedes the restored evolution by construction, independent of any result.
- **Rule.** This clarifies 1221-B final §4 item 4. The original specification and its SHA-256 88a57edc… are preserved unchanged.

  1. Freeze the parent, dump, switch bracket, restored step s, exact epoch time and analysis schedule before comparison. Verify seed bytes and check restored phase 0 separately against parent phase 0 using the existing exact columns and cumulative limits. For the registered cadence require exactly one parent (s,2) immediately before (s,0), identical except for phase, and no restart (s,2). Require both (s,0) then (s,1). Archive the seed observation. Fail on any different boundary pattern.
  2. Compare in original file order exactly **phase 1 for step ≥ s plus phase 2 for step > s**. Start both incremental ledger baselines at (s,1). Demand identical shapes and ordered keys, every expected step and scheduled analysis, no duplicates, gaps, extras or malformed rows. No sorting, intersection or blanket deletion of the restored step.
  3. Apply every existing §4.4 column, zero-counter, remap, cumulative and incremental limit, exit, exact 46 ns terminal phase-2 and terminal byte check. Negative controls must reject a missing (s,1), a duplicate seed, a missing or reordered later analysis and a one-ULP time change. No solver change or tolerance change.

- **Not allowed.** Sorting or intersecting rows, blanket deletion of the restored step, tolerance changes, and retrospective credit for the frozen changed-cut run.


### L-1: low-fluence companion to M2 (2026-12-21 ~18:20 UTC+8; registered before any T120 target, hydro, VOF or comparison run; astra 1221-M; user decision 12-21)

**Record.** M2's production case is high fluence. The paper's nominal 42 J/cm² series has plume images, mean grayscale and radius (Fig. 2a–c and SI S3), a shock track (Fig. 3d), and a spatter-top observation (Fig. 4d1, SI S12a and text, ≈190 m/s). No low height curve has been digitised here. Earlier low runs, including the reported late ignition and weak coupling of v1rs, remain historical evidence. This is a prospective transfer of the high settings to a second laser condition. It does not reopen the high P2-SR decision of 2026-12-13 or alter M2.

**Frozen transfer.** Use T078 r3 it15's v1x9 executable, v1d_kz tables, pe2_thin_G0wr, radial 16×1, 800 ns, 0.5 ns analysis and 2.5 ns DBLs. Keep the target model, source, radiation, solver and numerical settings. Use §1's Gaussian 0.32 mJ and 31 µm **diameter** at 1/e² (the project's convention), same 60 ns FWHM and origin. The PLUTO mesh stays fixed. Rebuild the 24 target nodes over 0–2.5 beam waists, 0.05 ns target step through 800 ns. Regenerate the source, melt and crater histories, drop inventory and launch size, wall and pressure tables from the corresponding low evaluation. Check the resolved YAML, INI, tables, source binaries, executable, layout and hashes before starting. Never copy a high drive.

- This is a **laser-only perturbation** of the gas calculation. Retain the v1r parcel transport input `DROP_VD=344 m/s` as in it15 and the T120 Stage A case. State explicitly that this high-derived assumption is held fixed in the low run and can affect the gas drive. The ≈190 m/s observation is reserved for comparison. It enters neither the parcel model nor VOF. Changing to the historical `cu_spatter_speed_low` would answer a different question and requires a separate prospective declaration.
- **New start, diagnostic only.** P2-SR A1/A7 binds one completed high it15 run by path and digest. It defines no generic startup. No existing low state, high state, remapped feedback or replacement A7 seed qualifies. L-1 authorises a fresh low it0 with the ordinary target builder, no predecessor or shielding file, transmission identically 1 and imposed wall pressure identically 0. Verify both arrays, the binary and metadata. This is the unshielded target input. Gas shielding and back pressure remain enabled as in production. Score its own complete hydro feedback. Parent mass change is unavailable at it0.
- **Continuation if time permits.** This separate diagnostic sequence uses the P2-SR observation, quadrature, merit and trial rules. From each complete valid base take its own A7 projection F with the registered outside-support fill (1,0), reporting fill weight. Try x′ = x + α(F−x) in order 1/2, 1/4, 1/8, 1/16. Rebuild both fields and the target for each trial. Use `p2sr_merit.py dispatch --diagnostic` before hydro and matched scoring afterwards. Preserve the low base digest, α, trial identity, input hashes, histories, invalid evidence and scores. Leave A7's seed check and `decide` untouched. Use the first valid trial with Φ′ ≤ (1−0.1α)Φ as the next diagnostic base only after all larger steps have failed. No advance from an incomplete sibling set needed for that decision. Count seed, rejected, invalid and concurrent evaluations towards 12. Stop on failed seed, ledger failure, exhausted round or budget. Preserve A2–A7 validity and ledger rules, including zero denominators. No experiments enter these decisions. A7 full-field and A8 response/impulse quantities may be reported separately where computable. Neither endpoint receives prospective chain credit under L-1.

**One-way liquid.** Use the same evaluation's T100 native exports, actual DBL times, 321-frame pressure window, crater and running X melt history, T095 `crown_mc`, mode C including amendment 1, and T114 diagnostics. Reconstruct the native ring mask from that crater history. The export's zero wall placeholder is unusable as geometry. Require complete forcing and the registered smoke/validity checks before production. Keep the same X pool for X and F. X uses input pressure, F the same run's projected feedback. Report both, with L11 (0.25 µm) and L12 (0.125 µm) separately, including pending and failed members. Prioritise it0 F for the driven comparison. At it0 X has exactly zero excess face pressure. It is a control, with the mode C gas branch still active above the face. Never relabel F as X or substitute an external pool. Report invalid and far-field fractions, early and peak diagnostics and the existing >20% time-mean invalid-area exclusion over solver 50–800 ns. Partial windows leave that check open.

**Comparisons fixed before launch.** Use experiment time = solver time − 28 ns throughout. Give actual coverage, missing points, saturation and failures. Record the first cumulative gas absorption of 1 µJ and absorption by solver 150 ns, with any missing crossing stated. Optical first light is a separate observation.

1. **Shock.** Use `scripts/shock_track.py` at its default, outermost axial centre at the first radial column with p > 1.2 times the outer 5×5 median. Apply `scorecard_p1.py`'s finite-track linear interpolation at each of the 22 low Fig. 3d times +28 ns, no endpoint extension. Report all pointwise pairs, missing-front gaps and √mean[ln(Rmodel/Rdata)²] over positive finite supported pairs, with n/22. Retain the high 0.10 reference and identify partial coverage. No time fit or ray-overlay proxy.
2. **Plume.** Use C0 `configs/imaging/v3_kz_C0.yaml`, band b SA, native v3, strict Stark, subpix 1, series low and defocus low (0 µm). Exclude the high Fig. 4e1 occultation file. Use S3 sampling, scale and times, with complete 10 ns gates starting at t+28. A full 800 ns run covers 22 unique S3 times through 750 ns. Compare to `data/exp/metrics_low.csv` grouped by time, frame-derived counterparts of Fig. 2b/c. Do not label them digitised plot points.
   - Preserve `image/run.py`'s single-gain rule per simulated series/scenario. Experimental L at 300 ns is linearly interpolated between 280 and 340 ns. The nearest scheduled model frame is **280 ns**. Divide the former by that frame's pre-gain summed signal. Record both times and the gain. If the reference gate or positive denominator is missing, withhold calibrated metrics. No substitute reference or framewise rescaling.
   - On the resulting 8-bit frames use the existing threshold-27 region (strict >27, opening, closing, largest component). Report half the maximum row width in µm and mean grayscale inside it, raw and as each series' mean-gray ratio to its own 280 ns value. Mark empty regions or undefined ratios missing. This ratio describes shape after calibration. Keep summed L and mean gray distinct.
3. **Spatter.** Publish the entire supported unsmoothed H_any curve from `crown.log` and H_conn separately. Use the existing high S-v0 A1 estimator to keep the observation window independent of fluence and results. Fit H_um with an intercept on all 311 one-ns samples over 130–440 ns inclusive (solver 158–468 ns), multiplying µm/ns by 1000 for m/s. Require the complete valid window, otherwise give the curve only. Compare descriptively with ≈190 m/s as an edge-height rate. The paper's low fit window is unspecified. No individual-drop velocity inference, high Fig. 4e1 RMSE, plateau target or transferred 344 m/s acceptance band.

**Reporting and release.** Register first and await explicit Stage B release. At 2026-12-22 12:00 UTC+8 report whatever exists by iteration, parent, α, status, grid, drive, clock and last supported time. Include unsuccessful trials and outstanding gates. Partial output has descriptive status only. No new pass bands, fitted parameters, gain or timing searches, agreement-based seed or member selection, extrapolation or convergence claims. Subsequent results are dated additions.


### SYNC-1: step-synchronous target-gas coupling, high fluence (2026-12-23 ~17:50 UTC+8; registered before any synchronous run on 109C; scheme reviewed in astra 1223-B)

**Record.** it15 is an unconverged iterate: wall pressure residual 0.457 (limit 0.10), energy -6.5% (limit 5%), transmission 0.027 (limit 0.05). Its executable also has a defect: parabolic_update.c lacked the prototype of lip_T_from_prim, so d->Tc held an integer status (0 in ordinary cells) and gas-gas heat conduction was effectively absent (DECISIONS 2026-12-23 17:35, results/SYNC_1223/conduction_check.md). Conduction was a registered part of the model since v1. Restoring it is a correction of the code to the registered model, not a new mechanism, and it is made whatever its effect on agreement.

**Scheme.** docs/SYNC_COUPLING.md on branch sync-v1x9 (from 91561f30). Target and gas advance together with one exchange per target step. Feedback is the dt-weighted mean over completed solver steps. The lag of one interval is explicit. The solver step is never clipped. No relaxation, no iteration.

**Unchanged from it15.** All physical parameters, tables, mesh, 16x1 layout, target grid, zero-height crown table, imaging configuration and clock. DROP_M and DROP_A0 stay at it15's values and are checked afterwards.

**Members, 800 ns, high fluence.**

| Member | Build | Exchange interval | Role |
|---|---|---|---|
| S1 | conduction corrected | 0.05 ns | result |
| S2 | conduction corrected | 0.025 ns | lag and target-step check of S1 |
| S0 | defective, as it15 | 0.05 ns | attribution only: S0 against it15 is the effect of coupling, S1 against S0 the effect of the correction. Never a paper result |

**Before production.** G2 (hooks inert) and G1 (served rows from it15's recorded feedback) reproduce it15's budget prefix to 60 ns byte for byte, on the defective build. G3 (live, 60 ns, both intervals) closes the ledgers. astra reviews the code difference.

**Convergence criteria, on numbers only, fixed now.**
1. S1 against S2: absorbed energy < 5%, vapour mass < 10%, ring impulses < 10%, wall pressure < 0.10 and transmission < 0.05 with the A7 norms on common time bins. If any lies within a factor 1.5 below its limit, a third member at 0.0125 ns is run.
2. Replaying S1's recorded source through the solver without coupling reproduces S1's gas within the same limits.
3. Mass and energy ledgers < 1%. Target and gas absorbed laser energy differ by < 5%.
4. DROP_M and DROP_A0 rebuilt from S1 differ from the values used by < 5%. Otherwise one rerun with the new values, once, reported as such.

Failure of 1 leads to substep iteration, then 8 ns windows. No physical parameter is changed.

**Comparison with experiment, reported separately and for every member.** Frames at the S14 times, 80-250 ns brightness log-RMSE, L730/L300, decay time and shock log-RMSE, with it15 alongside (values in CONVERGENCE_PLAN_1222.md section 6). The aim is no worse than it15. It is not an acceptance criterion, and no member, interval or build is chosen by it.

**A2, separate variant.** As S1 with `wall_heat 1`: conductive gas-to-wall heat and condensation heat enter the target surface balance one interval later. Reported as a separate physical variant whatever its result, after S1 and S2 exist.

**SYNC-1 addition: member C1 (2026-12-23 ~18:00 UTC+8; registered before launch; astra 1223-C).** it15's archived inputs byte for byte (prescribed source, crater, tables, pluto.ini, 16x1, 800 ns), executable built from 91561f30 plus the single missing include. No target coupling. Role: direct effect of the conduction correction at fixed drive, before any feedback amplification. Attribution only. Its returned pressure and transmission are scored against it15's as recorded, not iterated. Same frames and metrics as the other members. The run may start before the synchronous code exists because it does not use it.

**SYNC-1 revision R1 (2026-12-23 ~18:00 UTC+8; registered before any live run on 109C; astra 1223-D).** No limit is changed.

1. **Common bins.** Fixed half-open 0.5 ns bins from solver time zero to the common endpoint, all 24 rings. A gas-side accumulator adds the pre-source sample of each step times its exact overlap with each bin, divided by the bin width; the last bin is closed at the endpoint. Same linear radial map. It also runs without coupling, for replays, and changes neither the step nor the feedback.
2. **Norms, S2 as reference.** Pressure: unweighted ||p1-p2||2 / max(||p2||2, 1 Pa) < 0.10. Transmission: RMS difference weighted by ring area times bin width < 0.05. Ring impulse J = time integral of p in the bins: sum A|J1-J2| / sum A|J2| < 0.10, each ring listed. Gross vapour mass < 10%, gas absorbed energy < 5%. No smoothing, time shift or ring selection. A zero denominator is a failure to score.
3. **Reported beside them, not gated:** phase-explosion switch times and counts, veto duty per ring from the target's own decisions, retained surface energy, cumulative phase-explosion mass and kinetic energy, early and late impulse.
4. **Knight mass settlement (`knight_settle 1`, used by S0, S1, S2).** Gas and target evaluate the same back-pressure law on different samples (cell and instant against ring mean and interval mean), so the two masses differ: archived it15 differs by 35% of gross target vapour at 60 ns and 7.0% at 800 ns. The gas transfer is authoritative. Each request carries the mass actually added per column, mapped conservatively to the rings. The target keeps its predicted debit and in the next step books (cumulative gas transfer - cumulative debit at the same time) as extra evaporated mass, with its latent heat Lv taken from or returned to the surface. Nothing is fitted. Mass beyond the last ring and the outstanding amount at the end are listed. Closed-endpoint mass ledger < 1% stays the gate.
5. **Energy references.** Knight and phase-explosion energies given to the gas are logged separately. The target pays Lv from the liquid; the gas receives e + p/rho + u^2/2. The difference in reference state is derived and booked as its own term, not added to the target debit.
6. **If chatter makes S1 against S2 fail:** within-interval iteration with rollback of gas and target; if that two-cycles, the registered 8 ns windows. No hysteresis, no damping constant, no averaged open fraction multiplied into the phase-explosion rate.
7. **Order.** G2 and G1 on 8341fb54 (archive reproduced, including its mass mismatch), repeated on the final commit with the new switches off. G3 at both intervals is diagnostic until scored. The 800 ns members start only after G1-G3 pass and astra clears them.
8. **Scope.** Restart is refused by design; the restart test of CONVERGENCE_PLAN_1222.md section 4 is dropped for these runs.


### E1: energy-consistent target surface, high fluence (2026-12-23 ~21:30 UTC+8; registered before any E1 code or result; astra 1223-G)

**Record.** The frozen target model does not conserve energy at the surface: archived it15 supplies the gas with 8.71 uJ more through phase explosion than the target pays, 28.1% of the energy the target absorbs (astra 1223-F). S0/S1/S2 keep that model on purpose, as the convergence test.

**Rule.** Adopt results/SYNC_1223/astra_1223G_energy_spec.md in full, SHA-256 75c334df64e5af95e9bca5c01982b4ae8a7de14e87bcd7abed1ee045b174dda9. In short:
- one energy reference (solid Cu at T0) and one interface flux, booked with opposite signs on both sides;
- the target surface recedes, so removed liquid takes its own enthalpy;
- phase-explosion vapour is the state of the gas table at the registered saturation pressure, and the target pays its full enthalpy. The proposal to give the gas the Watson enthalpy was rejected on thermodynamic grounds (it implies 1861 K gas at 7020 K and no state at all near the critical point);
- Knight state from kinetic theory, target pays the matching energy; actual mass and energy are settled in every interval, including the last;
- conductive wall heat and condensation heat return to the target;
- droplet parcels stay an external supply, so the claim is a first-law balance of the modelled target and gas with named external terms.

**Members, gates and limits.** Sections 4 and 5 of the specification, among them combined first law < 1% against total and against target absorption, and the R1 refinement limits. E1a 0.05 ns, E1b 0.025 ns. No fitted constant and no new material input. A2 stays a separate attribution run.

**Status.** Candidate for the final model if its gates pass, whatever its agreement with experiment. S1 is not replaced or withdrawn by it.

**SYNC-1 note (same date).** To recover two lost hours, the two G3 runs may be started before G1/G2 are decided. They stay unopened until all four G1/G2 gates have passed and are void if one fails. No other order is changed.


### PLATEAU-1: visible top of the computed liquid (2026-12-23, UTC+8; post-processing only, no new run)

**Seen before registration (exploratory).** The archived frames of X_L13_mC (7) and F_L13_mC (5) and the published Fig. 4e1/S12b/S14. Not yet computed: any projected or visible height. Not yet available here: the full 10 ns series.
- The highest liquid in X is one detached ring, tube radius 0.15-0.24 um, total speed about 300 m/s at 52 degrees from the vertical. In F, from 212 ns, it is one droplet of 0.1 um3 on the axis.
- Fig. 4e1: scatter of the rise about its line 7.1 um, of the four plateau points 1.3 um; the reading rises 37 um between 445 and 474 ns (about 1270 m/s). One body in ballistic flight does not do this. S14 frames show about 450 um above the surface, so the frame edge does not cut the top at 160 um.

**Measure.** Revolve the liquid cells (or closed facets), integrate the liquid length along the horizontal line of sight, and average over square pixels of 2.5 um (S14: 200 um bar over about 80 px). Dark fraction of a pixel = fraction of its area covered by liquid along the line of sight. Visible top H_vis(q) = highest pixel row containing a pixel with dark fraction >= q, for q = 0.05, 0.1, 0.25, 0.5. All four curves are reported beside H_any; none is chosen by agreement. Pixel 5 um is reported as a sensitivity.
**Rings.** An axisymmetric ring stands for many droplets. Second variant: every detached ring is replaced by its Rayleigh-Plateau droplets of equal volume at random azimuth (seed 0, 20 draws, median and range).
**Comparison.** Fig. 4e1 pixel re-digitisation, times 90-645 ns: RMSE, rise 130-446 ns, mean and slope 474-642 ns, for each q, X and F separately.
**Hypothesis and failure.** Supported only if H_vis stops rising (|slope| < 50 m/s over 474-642 ns) at one and the same q and pixel in both X and F while H_any continues. Otherwise visibility does not explain the plateau in this model, and that is reported. Evaporation in the hot plume, which the authors propose, is not in the liquid model and cannot be excluded by this test.


#### E1, clarifications before implementation (2026-12-23, UTC+8; no E1 code or result exists)

1. **Lag check fails (spec 3.7).** The member fails. Rollback is written only then; its unit is the first complete PLUTO step touched by the interval. No member passes with a failed lag check.
2. **Pressure sampling.** The 0.5 ns scoring bins use the pressure before the enclosing step, as in R1. The feedback uses the pressure before each source segment.
3. **Phase explosion area.** No renormalisation onto the remaining opening and no column limiter on the gas side. Offers on covered overlaps are rejected and logged.
4. **No-ejection test.** Limit unchanged. Radiation is switched off by a test-only option that a production build refuses.
5. **Ambiguous branch.** A non-monotonic residual inside the bracket, or solutions on both sides of the condensation switch, fails the interval.
6. **E1 off.** Compared with the 60 ns S1 configuration (G3 at 0.05 ns).
7. **Cost.** The target solve is timed first; a compiled kernel is allowed if it agrees with the Python reference to the registered 1e-9.


#### E1-r1: conservative surface reconstruction (2026-12-23 22:15 UTC+8; registered before any r1 code or result)

**Record.** E1 (e1-target e80fa131) fails its own verification: steady ablation with phase explosion, L1 profile error 1.08% against 1% at 64 cells per thermal length (astra 1223-I). The failure stays recorded.
**Rule.** Adopt results/SYNC_1223/astra_1223K_surface.md, SHA-256 7b3dee87b3e3875bc70dc96b0d777770a37fbfa05624be2a7fc50707f8c790f1. The limit temperature, evaporation, absorption, wall heat and condensation act at a surface trace without mass or heat capacity, joined to the first cell by exact half-cell conduction and one energy flux. It replaces only the surface closure named there.
**Unchanged.** All limits, meshes, forcing, member order and the depth comparison of E1. No new material value. If r1 misses the same limits, E1 is not released and this is reported.


### W: temperature jump at the floor for molecular air (2026-12-23 22:25 UTC+8; registered before any W code or result; astra 1223-J)

**Record.** In C1 the late gas loses 12.3 uJ to the floor after 400 ns, almost all to the 293 K surface outside the target rings, over a first half cell comparable to the mean free path. A continuum flux without temperature jump is not valid there (astra 1223-H).
**Rule.** Section W of results/SYNC_1223/astra_1223J_transport_spec.md, SHA-256 83f1669c72bcd80cc15581acb35cc03527b1788c52536fb70f7c967d728e307a. Two published accommodation coefficients of air on commercial copper, run as a pair: W-lo 0.698 and W-hi 0.823. Only the share of the conductivity carried by N2, O2 and NO gets the jump; copper vapour, atoms and electrons keep the present wall law, because no transferable coefficient was found. Verification and limits as given there.
**Members.**
- C1W-lo, C1W-hi: C1 (it15 drive, fixed conduction, uncoupled) with the W wall law, 800 ns. Attribution only: what this one gap does to heat loss and image. W off must reproduce the parent code bitwise.
- The same pair on E1, only after E1 has passed its gates.
**Limits of the claim.** A partial correction and a sensitivity study until the kinetic benchmark of the specification passes. Both members are always reported together. Neither endpoint is chosen by the images. S1/S2 are not changed by it.
**Reactive conduction K.** Held: no code before the collision data are complete. Estimated effort 4-8 person-weeks. It is stated as a known gap (air at 5-7 kK conducts 5-20 times too little).

**W, correction of a citation (22:22 UTC+8, no W result exists).** The specification now cites Klett and Irey, Adv. Cryog. Eng. 14, 217-223 (1969), DOI 10.1007/978-1-4757-0549-2_27, and Lafferty Eqs. 1.183-1.185 for the jump. Values and equations are unchanged. New SHA-256 67f5cf52729d97dd307e3f95a4c021a71e7cb69372b9ffa9d38c583fa5855d13.


#### E1-r2: predictor evaluated on the gas overlaps (2026-12-23 22:29 UTC+8; registered before any r2 code or result)

**Record.** The first joined runs of E1 (coarse local grid, 60 ns, old surface scheme) close the first law to 4e-13 but fail the lag check: 0.0221, 0.0234, 0.0223 at 0.05, 0.025, 0.0125 ns against 0.01. The predictor used the ring-centre pressure for evaporation, the gas the pressure of each column. These members stay failed. They also carry the failed profile gate of the old scheme.
**Rule.** Adopt results/SYNC_1223/astra_1223L_lag.md, SHA-256 8ca7c05f27ae21bec113a99250e0804ab522eab122c541c40b913f55e89fa747, on top of E1-r1: the predictor sums evaporation, wall heat, condensation and light over the same overlaps as the gas, from the preceding measured segments. One limit temperature and one phase-explosion offer per ring stay. The rollback of 3.7 stays the fallback.
**Unchanged.** Every limit, the member order, the settlement and all physical inputs.


#### SYNC-1, reading of "the client closed" on Windows (2026-12-23 23:09 UTC+8; registered before any G3 output was opened)

**Record.** G1_661_TDM51 and G1_8341_TDM51 are raw FAIL on one item: the server recorded WinError 10054 instead of the text "client closed". All 17 other items pass. The solver leaves its socket open at exit; Windows then sends a reset (reproduced 5 of 5 on 109C). A solver that dies mid-message gives the same text, so the text alone proves nothing.
**Rule.** The four-part conjunction in results/SYNC_1223/astra_1223N_close.md, SHA-256 982184d6660d01f5cac40c1e512c8c54b2076de47beb37ef95dcc0b4caf561b1, decides the ending item for G1, G3, S0, S1 and S2 alike. It replaces only that item. Raw verdicts stay on record, the adjudication is reported beside them. If completion cannot be shown, the run is held and repeated.
**Applied.** Both G1 meet it (astra 1223-N). No numerical limit is changed.

**SYNC-1, third 60 ns run (23:25 UTC+8, registered before it runs).** G3 at 0.0125 ns, same build and settings, for information on the order in time. It is no gate and replaces no 800 ns member. Reason: the G3 pair (0.05/0.025 ns) differs by 0.183 in wall pressure at 60 ns, above the limit of 0.10 that applies at 800 ns.


#### E1-r1, admissible root of the surface equation (2026-12-24 05:06 UTC+8; registered before any E1 member of 60 ns or longer on the 188-column grid)

**Record.** In the coarse joined runs 65, 90 and 127 ring-intervals (0.05, 0.025, 0.0125 ns) had several disconnected solutions just below melting. Specification K excludes additional roots, read literally. The code already followed the continuation rule below in those runs; they stay diagnostic.
**Rule (astra 1224-A, section 3, verbatim).**

> On each ring and interval, enumerate roots on every admissible continuous piece of the surface equation, splitting at the solid/liquid melt plateau, property knots, pressure-dependent Knight switches, condensation switches, the zero-PE and sonic-cap endpoints. If multiple disconnected roots exist, select a root only when exactly one admissible root lies on the continuous continuation from the saved surface trace and the residual rises through zero along that continuation. The selected root must be bracketed by non-positive and non-negative residuals on its lower and upper sides. The continuation and its solving bracket must have one residual direction, with no unresolved turn, hidden root, state jump, or switch-set change. Other roots may be excluded only when the branch search has accounted for them and demonstrated that they are disconnected. Fail the interval on zero or multiple continuations, a non-rising crossing, unresolved monotonicity, a root only across a pressure/condensation switch, or a residual that changes sign by a jump. Do not select by proximity to experiment or by choosing the lowest or highest temperature. Log per ring and interval the saved trace, candidate-root count and brackets, switch set, residual endpoint values and directions, selected branch/root, and failure reason. Retain full precision. A positive-outflow plateau state with three admissible traces remains a failure unless a separate physical closure resolves it.

**Roundoff.** The 64-eps allowance in the surface residual is accepted only as a cancellation bound of the conductivity primitives. Raw and normalised residuals are logged; the limit stays 1e-9.
**Disclosure.** Retained cells above the critical temperature (43-52 kK in the coarse runs) are extrapolated enthalpy equivalents. No liquid temperature, phase or melt motion is claimed there.
**Unchanged.** Solver selection code, limits, members, inputs.


#### E1-r1, two further refusals (2026-12-24 05:26 UTC+8; registered before any E1 member of 60 ns on the 188-column grid)

**Reason.** 1224-A asks that the 64-eps allowance never hides a resolved error above 1e-9. The allowance alone cannot guarantee that where the surface terms are small.
**Rule.** (1) The raw surface residual, before the allowance, must be at most 1e-9 as well, unless it is below 4 eps of the conductivity integrals (two temperatures, 2 eps each; largest value measured 0.62 eps). (2) The residual must rise through zero at the root taken, also when there is only one root. A miss of either stops the member. Neither can change a number: three recorded coarse members replay bitwise identical.
**Code.** e1-records 457c75cc (from e1-deploy 98099384; no change to the C sources).
**Known limit of the 60 ns runs.** In the coarse members the retained energy is still at its maximum at 60 ns, so its later release is not seen there.


#### E1, three 60 ns members at once (2026-12-24 05:08 UTC+8; registered before any E1 member of 60 ns on the 188-column grid)

**Record.** In the coarse joined runs the member at 0.05 ns fails its lag limit (1.44% against 1%) and the pair 0.05/0.025 ns fails five comparison limits; 0.025/0.0125 ns passes all. These coarse failures stay recorded.
**Rule (astra 1224-A, section 2, verbatim).**

> **E1 three-member 60 ns amendment.** Run E1a (0.05 ns), E1b (0.025 ns) and E1c (0.0125 ns) from cold initial states, with identical registered physical inputs, production tables, build, mesh, 16×1 decomposition and 60 ns endpoint. All are scored independently. Preserve and report every member and comparison outcome. Keep each registered member limit, including lag <1%, all conservation/admissibility gates, and every comparison limit exactly as written. E1a/E1b and E1b/E1c comparisons are both formed. E1b/E1c is the designated decision pair. E1a and the E1a/E1b comparison remain diagnostic and cannot invalidate or rescue E1b/E1c. If E1b or E1c fails any member gate, or E1b/E1c fails any comparison gate, the 60 ns qualification fails and the registered rollback procedure applies. No member is accepted solely because its refinement comparison passes when one of its own gates fails. A passing 60 ns E1b/E1c pair authorizes planning the 800 ns E1b/E1c pair only after replay, DROP, depth-sensitivity and independent-ledger prerequisites are met; it does not authorize an 800 ns claim or waive its full gates. Register a fourth 0.00625 ns member before use if the full E1b/E1c pair invokes the existing limit/1.5 refinement trigger.

**Unchanged.** Every member limit, every comparison limit, rollback as the next step after a failure of E1b, E1c or their pair.


#### SYNC-1, finer pair S3/S4 (2026-12-24 02:13 UTC+8; registered while S1 and S2 are near 60-100 ns and before S3 or S4 exist)

**Record.** At 60 ns the wall-pressure difference falls from 0.183 (0.05/0.025 ns) to 0.111 (0.025/0.0125 ns), observed order 0.82. Vapour mass and gas absorption do not fall: 0.032 to 0.052 and 0.031 to 0.048. A 60 ns run at 0.0125 ns costs about as much as one at 0.05 ns.
**Members.** S3 at 0.0125 ns (the third member already registered, started before its trigger to save time) and S4 at 0.00625 ns. Everything else as S1/S2, 800 ns.
**Rule.** All pairs S1/S2, S2/S3 and S3/S4 are scored with the same five limits, the finer member as reference, and all three are reported. The verdict of S1/S2 stands as it falls. Time convergence is claimed only at an interval whose comparison with the next finer one passes all five limits and the ledgers, with no metric at or above limit/1.5 unless a still finer passing comparison exists. For S4 no finer member is planned, so a pass of S3/S4 with a metric in that band is reported as a pass without margin, not as convergence with margin.
**Consequence.** If S3/S4 passes, S4 (the finest) is the member used for the paper, whatever its images look like. If it fails, the coupling is reported as not converged in time and the iteration inside each interval (1223-O part B, step 3) follows.
**Unchanged.** Limits, norms, inputs, build.


#### SW: step coupling and wall temperature jump together (2026-12-24 06:57 UTC+8; registered before any combined run)

**Record, disclosed.** The image results of C1W-lo/hi, S1 and S2 were known when this was written; both corrections move the late image toward the experiment. The combination is run because both were registered separately before any result, not because of the images. S1/S2 at 800 ns fail wall pressure (0.207 against 0.10); S1 fails its droplet inputs (8.2% and 24.4% against 5%).
**Rule (astra 1224-B, verbatim).**

> **SW combined variant, registered before any run.** Apply live coupling and the registered W temperature-jump law together. Keep S without W as the coupling attribution, and keep the W-lo/W-hi accommodation values 0.698/0.823 as a paired sensitivity bracket. Do not select one endpoint. Use the 0.00625 ns coupled member as candidate only after the S3/S4 time comparison passes. Launch S4W-lo and S4W-hi after the preflight below, even while S3/S4 is pending, for attribution and schedule efficiency. These preliminary runs do not pass or replace the S3/S4 gate.
>
> Report S4W-lo and S4W-hi side by side, with their difference as a sensitivity measure. Do not apply the time-pair comparison limits across endpoints because alpha is intentionally different. Each member must independently pass its applicable member gates. If S3/S4 passes, also run S3W-lo and S3W-hi at 0.0125 ns on the same build family, grid, inputs, parcel values, and endpoint. Compare S3W-lo/S4W-lo and S3W-hi/S4W-hi separately using the existing S3/S4 time criteria. Both bracket endpoints must pass, including ledgers and the existing refinement-margin rule. If either endpoint fails, no time-converged combined result is claimed. Do not infer W-on convergence from the W-off S3/S4 pair.
>
> If S4's registered one-time DROP rebuild is required, derive the replacement DROP_M and DROP_A0 once from the completed, original-input S4. Freeze those two values for a matched W-off S4r, S4W-lo, S4W-hi, S3W-lo, and S3W-hi. Keep S1r using S1's already registered rebuild. Report the original and rebuilt runs and any second miss; do not iterate the parcel inputs. A time-pair comparison with different parcel inputs is invalid. Retain the S1/S2 failure and all original limits. Follow the registered rollback if S3/S4 or either W-on refinement pair fails.

**Checks before a combined run counts.** Section (d) of results/SYNC_1223/astra_1224B_combined.md: W off with live coupling equal to S4 bitwise over the common prefix; side tables verified for the S inputs; signed split of the wall heat reconciled with the ledger to 1e-10.
**Claim.** A partial, bracketed correction for molecular air on this grid. No grid limit, no kinetic benchmark, no selection of an endpoint.

**S4 rebuild is required; S3r added (2026-12-24 11:02 UTC+8; the S1/S2, S2/S3 and S3/S4 scores are known, no image of S3 or S4 has been seen, no run with the rebuilt values exists).** S4 rebuilt/used: DROP_M 1.0029, DROP_A0 0.8251 (limit 5%). The replacement values are the ones rebuilt from the completed S4, used once for S4r, S4W-lo, S4W-hi, S3W-lo, S3W-hi. Added member S3r: 0.0125 ns, W off, the same values, because S3/S4 with the first inputs says nothing about S4r and a pair needs equal inputs. S3r/S4r uses the same five limits, ledgers and margin rule. The original pairs stay reported. The paper member is S4r if S3r/S4r passes; if it fails, S4 with its droplet miss stated and the failure of S3r/S4r reported. Neither depends on the images.

**Build for the combined runs (2026-12-24 13:35 UTC+8).** f7a530dd refused the wall jump together with the step coupling, on purpose, because the combination was untested; the first S4W starts stopped at time zero. Branch sync-wall removes that one line. Coarse tests to 60 ns: off = byte for byte the S and W parents; heat in budget, wall record and journal agree to 1.2e-11 (limit 1e-10); all ledgers pass; two ranks = serial. Not covered by them: droplets, 16 ranks, the late phase. The registered checks of section (d) are therefore repeated with the new executable (W off against S4 to 30 ns) and made on the W-on runs themselves at 60 and 800 ns before a combined run counts. No law, coefficient or limit changed.


#### SYNC-1, finer member S5r at 0.003125 ns (2026-12-25 00:15 UTC+8; registered before S5r or any S5 member exists)

**Record, disclosed.** Known when this was written: S3r/S4r passes with the wall pressure at 0.0989 against 0.10 (pass without margin); S3W-lo/S4W-lo fails with 0.1020 (all other limits and ledgers pass); S3W-hi/S4W-hi is being scored; all images of S3r, S4r and S4W are known. A limit passed by 1% and missed by 2% in two nearly equal pairs does not settle the time error of the wall pressure. The earlier text planned no finer member; this entry adds one because the machine is free, not because of any image.
**Members.** S5r: 0.003125 ns, everything else as S4r (executable, inputs, parcel values, 188x270, 16x1, 800 ns). S5W-lo and S5W-hi: the same interval, everything else as S4W-lo/hi, started only if the review of this entry agrees.
**What it can test.** The gas exchanges at most once per gas step. S5 refines the exchange only while the gas step is shorter than 0.00625 ns. Later both members exchange every gas step and the comparison says nothing about the gas step itself. The number of non-empty exchanges is reported for each member.
**Rule.** S4r/S5r (and S4W/S5W, each endpoint) scored with the same five limits, ledgers and margin rule, the finer member as reference. All earlier verdicts stay: S3W/S4W-lo remains FAIL.
**Consequence, fixed now.** The paper member stays S4r in every case; S5r is its check and its images are reported. S4r/S5r passes with every metric below limit/1.5: the step coupling is reported as converged in time at 0.00625 ns with margin. It passes without that margin: pass without margin at two successive pairs. It fails: the text says that the wall pressure is not shown to converge at 0.00625 ns, with all four differences in the table. The wall-jump runs get a claim at 0.00625 ns only if both endpoints pass at S4W/S5W.
**Unchanged.** Limits, norms, inputs, builds. No further refinement before 28 December.

**Amendment after review 1225-A (2026-12-25 00:10 UTC+8, commit 305fad0c; S5r had just been started, nothing of it scored; no S5W run existed). The time in the heading above is wrong: the entry was committed at 00:07 (ddc1722f), before the start of S5r. The score of S3W-hi/S4W-hi (wall pressure 0.0996, pass) was pushed 13 seconds before this amendment and was not read until after it.**
1. For the runs without wall jump this entry replaces the sentence "For S4 no finer member is planned". S5r is a sensitivity check, not a replacement of the paper member.
2. Wording of a pass, replacing "converged in time": "If S4r/S5r passes, the registered comparison supports exchange-interval stability when halving the nominal maximum interval from 0.00625 to 0.003125 ns under the adaptive gas-step rule. It does not establish convergence of the gas time integration." The three outcomes (margin, no margin, fail) stay as fixed.
3. Runs with wall jump: the SW rule says that a failed endpoint of S3W/S4W means no time-converged combined result. This amendment allows one further comparison, S4W/S5W for both endpoints, after that known failure. S3W/S4W-lo stays FAIL. No claim is made unless both endpoints pass S4W/S5W, and then only in the wording of item 2. No other comparison follows.


#### SYNC-1, if S3/S4 fails: threshold completion and exact interval ends (2026-12-24 07:33 UTC+8; registered before S3 or S4 has reached 800 ns and before any code of the threshold form)

**WITHDRAWN 2026-12-24 07:46 UTC+8, before any code or run.** The threshold text below names p_sat(T_lim) and the donor cell. The registered switch (P2-PE v2, amendment of 2026-12-09) blocks only at p_sat(0.999 T_c) = 337.91 MPa, on the lagged ring mean, and admits ejection at p_sat(T_lim). The text would be a new law, not the completion of that switch (docs/SYNC_THRESHOLD.md, sync-threshold 1da8d0ed). I registered it without checking it against the P2-PE v2 entry. astra 1224-D rules on a replacement. What stays valid: the record of the two-cycles, the withdrawal of the 8 ns windows, the FAIL verdict and wording if only the wall pressure misses, and no 800 ns member with the present switch if S3/S4 fails.

**Record.** The registered iteration inside the interval (sync-rollback 58b0d077) does not converge on the coarse grid: the member stops at 26.60 ns on a two-cycle of the step count, and from 27.00 ns the blocking switch alternates; 70% of the intervals to 60 ns converge. The 8 ns windows are withdrawn as the next step, because they give the alternating switch no fixed point (astra 1224-C, section 3).
**Rules (astra 1224-C, verbatim).**

> **Threshold completion of the PE pressure veto.** Preserve the registered PE offer, limit temperature, donor-cell back-pressure law, sonic cap, and available-energy bound. On each ring and gas/target overlap, let `J_cap` be the existing PE mass offer after those bounds. Set `p_block = p_sat(T_lim)` from the registered ring limit temperature for that interval. Apply the pressure switch to that overlap's donor-cell pressure `p_d`: release `J_cap` for `p_d < p_block`, release zero for `p_d > p_block`, and at equality solve for `0 <= J <= J_cap` as part of the coupled interval so that the donor pressure equals `p_block`. This is the set-valued graph of the registered binary switch, not a fitted release fraction. The ring's available PE energy is shared conservatively across its overlaps and cannot be spent more than once; the per-overlap sonic cap remains enforced. Book actual overlap mass and its registered energy and momentum identically on the gas and target sides, and log offered, released, blocked, retained, and settled quantities by ring and overlap. Accept a threshold root only when the coupled pressure map is continuous and strictly increasing on a bracket spanning `p_block`, with exactly one root to the existing solver tolerance. Fail the interval on no bracket, non-monotonicity, a jump across the threshold, multiple roots, an exhausted iteration cap, or any mass/energy/admissibility ledger failure. Keep all existing member and pair limits and norms unchanged. Preserve the original binary-veto results and report the amended variant separately.

> **Exchange-time alignment.** End each coupling interval at its prescribed exchange time by clipping the final PLUTO hydro step to the remaining interval duration. Do not move exchange times, change the nominal interval, alter any physical parameter, or force any other hydro step. Integrate source, transfer, and ledger terms over the clipped duration. Log every clipped step and verify that the interval endpoint is exact within floating-point time representation, with no accumulated endpoint drift. Before production, show deterministic serial replay, off-mode byte identity against the frozen build, and matching coarse-grid results when the old interval happened to end on a completed hydro step. Report the changed step sequence. This alignment addresses only trial-dependent interval duration; all pressure-veto and registered convergence gates remain in force.

**Order.** Small problem first, then the coarse case through 26.6-27 ns and to 60 ns with a refinement in time, then review, then a 60 ns pair at 0.0125/0.00625 ns on the 188-column grid with every existing limit. No 800 ns member of this form is promised for 28 December.
**If S3/S4 passes**, this form is not needed for the claim and is reported as a method test only.
**If only the pointwise wall pressure fails**, the verdict stays FAIL and the wording of 1224-C, section 4, is used.

#### SYNC-1, result of the finer members S5r, S5W-lo, S5W-hi (2026-12-25 07:14 UTC+8, commit 1a6922f8)
S4r/S5r: wall pressure 0.1269 (limit 0.10) FAIL; transmission 0.0042, ring impulse 0.0166, copper vapour 0.0775, gas absorption 0.0272 pass. S4W/S5W: wall pressure 0.1255 (lo) and 0.1268 (hi) FAIL, the other four pass. The registered consequence of a failure applies: the wall pressure is not shown to converge at 0.00625 ns, all four differences go into the table, the paper member stays S4r, no claim for the wall-jump runs, no further refinement before 28 December. The target outputs of the three members were rebuilt from the journal (scripts/finish_target.py, commit 67b44347); the raw member verdict stays FAIL on "server exit code 0" (killed by the 600 s limit of the launcher).

## SP-1: liquid model driven by the S4r and by the S5r plume (2026-12-25 08:13 UTC+8, commit 1b47e02d; registered before any drive file, gate or run of it exists)
**Purpose.** S4r/S5r fails on the wall pressure (0.127, 75% of it within 3 um of the axis). SP-1 shows how much this difference matters for the spatter. It is a sensitivity of two non-converged pressures, not a bracket and not a convergence test. No feedback of the liquid on the gas.
**Members.** SP-S4r and SP-S5r, each at 0.125 um (L12) and 0.25 um (L11). crown_mc as built for T095 (source ce34aeab..., executable e2039548...), mode C with amendment 1, 800 ns solver time, OMP 8, CROWN_FIELDS=2, CROWN_POOLGEOM=2, rho_gas as in X_mC. The 0.0625 um grid (L13) took 119 and 176 h for X and F and cannot finish before 28 December; it is not started.
**Inputs, per member from its own plume run.** Face pressure: pwall_used of target_source.npz (spatter_drive.py face, 0.25 ns); gas table: 321 snapshots through export_it15_fields.py and spatter_drive.py gas; crater table and melt history: own D(t), R(t). S5r target files are the ones rebuilt from the journal and are named so. Everything else (mesh, solver settings, post-processing) identical. All SHA-256 are written before the launch.
**Gates.** L10, 100 ns, modes A and C without NaN or crash; invalid fraction of the interface above the face reported, kill rule of S-v1 mode C unchanged (time mean above 20% over 50-800 ns: not used for the height).
**Reported for every member, none selected:** the PLATEAU-1 measures (rise speed 130-446 ns, RMSE 90-645 ns, late slope and mean height 474-642 ns), highest connected and detached liquid, visible top by the PLATEAU-1 rule, liquid mass above the surface; differences S4r-S5r beside the differences L11-L12 and beside the archived X and F at the same grid.
**If a run stops early** (F diverged at 262 ns at L12), it is reported up to its last regular time; no rerun with changed settings.
**Figures.** Figs. 4 and 5 use SP-S4r at L12 as the drawn case because S4r is the paper member, whatever the comparison with the experiment gives; SP-S5r is shown or stated beside it. The finer X and F runs stay in the SI as the grid evidence. No start after 28 December 10:00.
**Amendment 1 after review 1225-C (2026-12-25 08:16 UTC+8; no gate and no run scored).**
1. SP-1 measures sensitivity to the complete S4r and S5r plume-derived forcing, including their respective melt histories. It does not isolate the effect of pressure alone. Neither forcing is selected by agreement with experiment. This replaces "how much this difference matters" in the purpose.
2. If either L12 member fails, Figs. 4 and 5 use both completed, qualified L11 members for the common comparison. Show each L12 result separately through its last regular output. Never splice resolutions into one trajectory. If either L11 member also fails, report only the common valid interval. No pocket regularisation, substitute drive or selection by appearance is permitted.
3. Verify that the crater table actually loaded covers 0-800 ns without truncation (the reader stops at 8192 rows and then holds the last value; the table is therefore made from melt_history.csv at 0.4 ns, not from the exchange record) and that the gas-table mask and solver use identical crater interpolation. Verify all 321 native timestamps, pressure units, face-drive impulse before and after resampling, and complete forcing coverage. Run both L10 smoke modes separately for each drive.
4. Require finite solver residuals and complete output for qualification. Report early, peak and full-window invalid fractions and far-field fractions. Retain the registered 20% exclusion. Partial runs leave that gate open and cannot support full-window height claims.
**Amendment 2 (2026-12-25 08:32 UTC+8; known so far: only the solver times after ten minutes, 392/364 ns at L11 and 160/160 ns at L12; no height, field or log value of any member seen).**
1. The 0.0625 um grid (L13) was left out only because X and F took 119 and 176 h. The present L12 runs advance about 16 ns per minute, so L13 may finish before 28 December. SP-S4r and SP-S5r are therefore also started at L13, same inputs, executable and settings.
2. Grid of the figures, fixed now: Figs. 4 and 5 use the finest grid on which both members are complete to 800 ns and qualified; every other grid is shown or tabulated beside it. Drawn case S4r as before. This replaces "at L12" in the entry and leaves the fallback of amendment 1 unchanged for the case that L12 fails.
3. L13 runs that are not complete on 28 December 10:00 are reported up to their last regular output and are not used for the figures.

**SP-1, result at L11 and L12 (2026-12-25 11:18 UTC+8).** All four members rc 0, finite, 0 u.x warnings, 800 ns; invalid interface fraction (time mean 50-800 ns) at most 0.08031%, peak 1.32%: qualified; 50-200 ns mean 0% at L11, 0.03658% (S4r) and 0.03056% (S5r) at L12 (recomputed in review 1225-D). Figures 4 and 5 use the finest grid on which both members reach 800 ns and qualify by 10:00 UTC+8 on 28 December; today this is L12. PLATEAU-1 measures (rise m/s, RMSE um, slope m/s, mean height um): S4r L11 131.8, 51.7, 130.6, 72.3; S4r L12 155.1, 44.9, 86.6, 84.8; S5r L11 120.6, 56.7, 73.9, 66.5; S5r L12 161.1, 44.2, 87.6, 87.7; experiment 288.0, -, -3.3, 161.5; archived X L13 183.3, 36.5, 155.2, 100.0; F L13 482.0, 52.4, 348.2, 227.3. S4r-S5r at L12: 1 to 4%; L11 to L12: 13 to 34%. No plateau in any member. Not converged with the grid. L13 members still running (89 and 94 ns at 11:11).

## PARAM-1 (25 December 2026, before any of these runs): effect of the copper data deviations on the target
Reason: docs/PARAM_CHECK_1225.md. Question: how much do the deviations change the copper removed and the crater, with the plume held as recorded?
- Method: the target model is stepped again over the recorded journal of run S4r (transmission, wall pressure, step size, all inputs from the gas as recorded). Only the copper data are replaced. One-way test: the plume does not respond, so this is a bound on the direct effect only, not a new coupled result.
- Cases: P0 registered values (must reproduce the archived target output, otherwise nothing is reported). P1 heat capacity: solid table T 300, 600, 900, 1200, 1300, 1357 K with 385, 416.7, 441.4, 480.3, 505.8, 524.5 J/(kg K), liquid 516.9. P2 absorptance: room value 0.0274 and resistivity table T 293, 600, 900, 1200, 1357, 1357.01, 2000 K with 1.678, 3.792, 6.041, 8.626, 10.16, 21.01, 27.39 (1e-8 ohm m). P3 both. P4 absorptance room value lowered so that the liquid value at 1400 K is 0.0635 (middle of the measured 0.061 to 0.066), registered heat capacity.
- Reported for each case at 800 ns: evaporated mass, phase-explosion mass, total removed mass, absorbed energy, crater depth on axis and largest radius, deepest liquid layer; difference from P0 in percent.
- Reading, fixed now: all of |evaporated + phase-explosion mass| < 10%, absorbed energy < 5% (the limits already used between coupling intervals) means "direct effect within the limits used for the coupling interval"; otherwise it is stated as outside. In either case the values go to the SI, the register and the production runs stay unchanged before 28 December, and no case is chosen by agreement with the experiment.

**Amendment 1 (2026-12-25, after P0 passed and before any result of P1 to P4 exists).** P1 to P4 stopped at the handshake: the replay wrapper compared the record tag with the text "S" instead of the bytes b"S". No target step was computed. The tag is corrected; data, cases, limits and reading stay as registered. P0 used the byte-comparing client of finish_target.py, P1 to P4 use the client of the wrapper that checks only the reply length, so P0 does not test that path. Added control P0v: registered copper data through the path of P1 to P4. All its reply bytes, ledger and target outputs must equal those of P0; otherwise no case is reported.

**PARAM-1, result (2026-12-25 18:10 UTC+8, commit 0fc4f7a6).** P0 and P0v agree in reply bytes, ledger and target outputs. Change from P0 in absorbed energy / phase-explosion mass / total removed mass: P1 (heat capacity) -1.6 / -9.6 / -7.4%; P2 (absorptance and resistivity) +18.7 / +56.0 / +43.3%; P3 (both) +17.9 / +48.5 / +37.5%; P4 (liquid value 0.0635 at 1400 K) -43.2 / -62.5 / -48.3%. By the registered reading P1 is within the limits, P2, P3 and P4 are outside.
Limits of the test, found when reading the result: (a) The evaporated mass is not a result. The target settles its evaporation against the recorded gas ledger at every step, so it equals the record in all cases (differences 1e-6%); the change of the removed mass is the change of the phase-explosion mass alone. (b) The model has no surface recession: "crater depth" and "crater radius" are the deepest liquid layer and the outermost molten ring. They move in steps of one cell, about 0.3 um in depth (3%) and 1.2 um in radius (11%), so 0% means less than one cell. (c) P4 shifts the absorptance at all temperatures by the same amount. The room value becomes 0.0084, below the literature range of 0.015 to 0.05, and the solid absorbs too little before melting. P4 therefore does not isolate the measured liquid value and overstates its effect. (d) One-way test: the plume does not respond.

**PARAM-1, correction of the result paragraph after review 1225-E (2026-12-25).** (1) The evaporated mass differs between the cases by at most 3.4e-5%, not 1e-6%. (2) The settlement also changes the surface energy balance (P2 receives 1.92 uJ back, P4 loses 1.80 uJ), so the unrestricted change of absorbed energy and phase-explosion mass can be larger or smaller. PARAM-1 is a constrained replay, not a bound; the word "bound" in the registration is withdrawn. (3) P4 exaggerates the change before melting; that it overstates the effect of the liquid value alone is not shown. (4) The evaporation the target itself predicts before settlement is 0.376, 0.314, 0.796, 0.724, 0.008 ng for P0 to P4.

## PARAM-2 (25 December 2026, before any of these runs): coupled sensitivity to the copper data
Question: do the shock wave and the energy partition of STAGE_1225 section 1 hold when the copper data are replaced and the plume responds? For these SI members only, this replaces the sentence of PARAM-1 that no further run is made before 28 December. S4r stays the paper member, the register stays unchanged, no member is chosen by the images.
- Members, 0 to 800 ns, with the code, executable, interval (0.00625 ns), grid, ranks and settings of S4r (S4r_retry2_TDM51). Only the overrides differ:
  T, tabulated data: the values of P3 (cu_cp_solid, cu_cp_liquid 516.9, cu_A1064_RT 0.0274, cu_resistivity as in P2).
  L*, joint low side: cu_A1064_RT 0.015 (lower end of the registered range) and the two liquid entries of cu_resistivity (1357.01 and 2000 K) lowered by their registered uncertainty of 10% to 18.90 and 24.03 (1e-8 ohm m); all solid entries and the heat capacity as registered. A(1400 K) = 0.0644, inside the measured 0.061 to 0.066. A low-side stress test, not a measured optical law.
- Droplet inputs start from S4r. Both rebuilt/used differences must be below 5%; otherwise one rerun with both inputs rebuilt. Both attempts are reported. A second miss is unqualified.
- Gates: ledgers and close check as for S4r. The server gets enough time after PLUTO to write its outputs.
- Shock holds: natural-log RMSE at most 0.10 over the 15 high-fluence points from 175.1 to 756.1 ns, clock offset +28 ns, same interpolation as S4r, no extrapolation (S4r 0.01803). The change from 0.01803 is reported also on a pass.
- Energy shares hold: gas, target and escaped fraction of the incident energy, wall heat and radiation at 800 ns each differ from S4r by less than 5% relative, from unrounded budget values.
- Qualitative partition holds: gas absorption exceeds target absorption, escaped energy exceeds target absorption, wall heat exceeds radiation.
- Each member is judged separately; a statement about the pair needs both. A missing or unqualified member leaves it open.
- Not testable here: the effect of gas conduction and of stepwise coupling; each would need its own control run. The five interval metrics against S4r are reported as parameter sensitivities, not as convergence verdicts.
- Also reported: Knight evaporation, evaporation including droplets, phase-explosion mass, camera signal, decay time, image height at 300 ns, saturated pixels at 80 and 200 ns.
- A run not complete and qualified by 28 December 10:00 UTC+8 is reported up to its last regular output and not used.

**PARAM-2, amendment 1 (2026-12-25 22:45 UTC+8; known: gates, ledgers and droplet ratios of T; no shock, energy share or image of T has been read).** T reached 800 ns, all ledgers pass. (1) The item "input hashes = manifest" failed for its form only: the launcher wrote full paths as keys, the scorer asks for the four file names. All nine input files were hashed again and equal the manifest; the four tables and pluto.ini equal those of S4r. The original manifest and the raw result "false" stay on record. The close check is repeated on a marked copy of the manifest in which only the keys of "inputs" are file names; the hashes are recomputed from the files, not copied. The same applies to L*, which was already running. The launcher is corrected for all later runs. (2) The droplet inputs of T miss their limit: mass 5.12%, radius 8.18% (limit 5%). The registered rerun T_r2 therefore follows with DROP_M 5.1713773859758816e-12 kg and DROP_A0 4.910637212583642e-06 m, rebuilt from T. The launcher had skipped it because of (1). (3) T_r2 may run beside L* if the ranks of the two runs do not share cores; otherwise it follows L*. Limits, members and reading are unchanged. T is reported as the first attempt and is not used for the reading.
