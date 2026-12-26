# S-v1a independent review 1218-I • T113 shared faces

**Keep the bounded mirror-loop fix in `1676d5a9`. No broader reconstruction change is warranted.** At the initial pull (`d1960870`) the lower edge of the mirror scan missed a required solid neighbour. The workstation correction landed during this review. I independently checked the original and corrected data. No solver edits or launches by this reviewer.

* The first disagreement is at an **open** face next to **four** solids. The unmirrored solid value reproduces the wrong Cu face to the last printed digit.
* The same defect explains the static maximum. Its cut flux predicts the local density error to about 0.013%. The corrected source-free fixture has zero field differences.
* Accept the corrected reconstruction for the tested stencils. Carry the fix into both arms. This review does not clear the 800 ns launch.

Sources are the [T113 report](T113_report.md), [original comparisons](T113/synthetic_static_cold.txt), [retest](T113/mirror_retest.txt), [saved stencil](T113/saved_stencil_flux.log), [other checks](T113/targeted_checks.log) and [amendments E and G-5](../../docs/PREREG_v0.md#L1452). Below, solver paths are relative to `pluto/lip`, Src to the PLUTO 4.4-patch4 source, Raw to `D:\sim_runs\T113`, and Tools to `D:\sim_tools\T113`. Indices are global, zero-based unless marked local.

## A. Identify the first incorrect state

I grouped the raw `T113_F` lines by direction, RK stage, face and transverse index, retaining the rank. In every original layout (radial or axial, 0 or 20 m/s, 15 or 16 ranks), **4 of 72** duplicate pairs disagree. They are exactly transverse 36 and 37 at stages 1 and 2. At stage 1 the lower-coordinate rank matches serial in every case. The higher-coordinate rank is wrong. At stage 2 both already see the consequences. The quoted maxima across the suite are relative Cu-flux differences, not a percent loss of total domain mass.

| Sweep indices along rows 36–37 | 19–22 | 23 | 24 | 25 |
|---|---|---|---|---|
| Mask | four solids | gas | gas | gas |
| Higher rank's local indices (three ghosts) | 19–20 outside, 21–22 at 0–1 | 2 = beg | 3 = nbeg | 4 |
| Role | 22 must mirror 23 | left state | right state | next gas |

The probe labels **23 | 24** as face 23. The two copies are ranks 7/8 at 16 and 6/7 at 15. See Tools/`synthetic.py` in the mask builder, Tools/`synthetic_build/update_stage.c:244–255` and Raw/`static_thin_16/pluto.8.log` for the three-ghost header. Despite the suite name, the failing run is thick by the actual `GetNghost() = 3` criterion. Amendment E's parenthetical “2 cells” is stale.

1. `update_stage.c:180–185,223–224` copies the full stripe, then requests states on [nbeg−1, nend+1]. `plm_states.c:144–145,174–176,182–204` mirrors first and uses differences starting at **beg−1**. The old `fluid_interface_boundary.c:50,74–82` indexed interfaces by the left cell and started at **beg**. On the higher rank it skipped 22 | 23. The lower rank and serial saw it. The opposite orientation was already covered at `end`.
2. `wall_move.c:221–245` correctly returns false for four solids. For 1–3 solids with gas beyond, `plm_states.c:375–400` discards both slopes, masking any two-sided overwrite. For four, the far mirror can reach only the first three solids from its side. It cannot overwrite the nearest solid on the other side. The defect is the **omitted near mirror**. The 1218-H three-solid example consequently passed G-5A while this example failed.
3. The raw solid centre leaves a plausible nonzero slope that can pass the G-3 intervals (`plm_states.c:401–416`). The exact final mirror at lines 420–433 only changes the solid-facing state. It cannot undo a wrong gas slope at 23 | 24. `wall_move.c:54–59` skips gas–gas faces. The probe excludes all solid faces and the failure is present at zero wall speed.
4. Shock flags are set before sweep-local reflection (`rk_step.c:125–128`, Src/`flag_shock.c:335–337` exchanges flags, `plm_states.c:210–218` consumes them). No forced flag change is indicated here. The wrong face below follows Van Leer even without a flag discrepancy.

### Independent numerical check

At stage 1 and transverse 36, mass flux is positive. Thus **F_Cu / F_mass = Y_left** (Src/`adv_flux.c:67–73`). I evaluated the normalized limiter on tr1 from `data.0000.dbl` using Src/`States/plm_coeffs.c:79–87` and `plm_states.c:95–100,284–290`. Inputs and logs are Raw/`synthetic_0_0_16` and `synthetic_axial_0_16`.

| Sweep | Raw Y at 22, 23, 24 | Rank 7 and serial | Rank 8 | Predicted with raw 22 |
|---|---|---:|---:|---:|
| r | 0.18489583333333334, 0.18698655437352246, 0.18906958616780048 | 0.18698655437352246 | 0.18802275902315618 | 0.18802275902315618 |
| z | 0.19947916666666668, 0.20052558980213092, 0.20156725646879758 | 0.20052558980213092 | 0.20104760954396844 | 0.20104760954396844 |

Reflecting 23 into 22 makes the backward Cu difference zero, hence the face equals Y at 23. The corrected rank 8 has precisely that value. For comparison the unmirrored minmod values would be 0.18802083333 and 0.20104642314. This identifies the faulty reconstruction upstream of HLLC.

## B. Minimal rule and fallback choices

**Rank 1 for this build, both correctness and time** — retain `1676d5a9`, [fluid_interface_boundary.c:35–81](../../pluto/lip/fluid_interface_boundary.c#L35). For every reconstructed gas cell including both halos, prepare both immediate solid neighbours before differencing. Scan interfaces with left indices `max(0,beg−1)…end` inclusive. Bound writes and reflected reads by `0…np_tot[dir]−1` in both table and legacy paths. Stop at gas. Copy the gas primitive and reflect only the normal velocity about the solid's committed speed. The PLM stencil already has the extra cell. No wider exchange is needed. Keep the global thin override, G-3, final face mirrors and gas-owner ledger. No new mass, momentum or energy booking is appropriate. Both owners must use the same internal flux. The legacy bound also changed, so qualify the control on the corrected build.

| Fallback | Correctness ranking between alternatives | Implementation time and risk |
|---|---|---|
| (ii) Owner exchange | First for preserving the registered reconstruction. Send each bordering gas cell's **own outgoing state** after G-3. Both sides must have matching V, U and solver flags before HLLC (`update_stage.c:224–238`). Rebuild any dependent state consistently. Agreement still requires each owner's stencil to be serial-correct. | Slower. Requires matching stripe order, tags, directions, stages, physical edges and performance checks. Avoid adding this communication in the 12 h window unless a residual mismatch demands it. |
| (i) All adjacent gas first order | Second for fidelity. Sufficient for this slope error if both faces of every directionally adjacent gas cell are reset on owners and halos and solver flags agree. It also removes legitimate thick-wall normal-velocity slopes. | Faster fallback, at `plm_states.c:375–400`. Changes the numerical rule for the control and moving walls. Requires an amendment and fresh comparisons. Do not overwrite unrelated flag bits. |

The bounded scan is already available and preserves the intended order of accuracy. If another mismatch appears, compare the two centres, scratch mirrors, flags, V/U faces and final pressure plus flux at the **first** divergent stage before choosing a fallback.

## C. Static gate and scope of confirmation

The original `static_thin_*` fixture contains **all four thicknesses**. Its final DBLs at 1 and 16 ranks match `synthetic_0_0_*` at the respective ranks. At (i,j) = **(24,36)**, immediately downstream of the bad face, both 2 and 16 ranks have Δvr = +6.97186234e−9 relative to serial. Dividing by max |vr| = 0.00749676413 gives **9.29982886e−7**. The extra 16-rank discrepancy at rows 17–18 is consistent with another four-solid run at 25–28, gas 29 and a cut at 29 | 30. That face was outside the probe.

A local check uses the two measured incoming mass fluxes at the 23 | 24 face in Raw/`static_thin_16/pluto.8.log` minus Raw/`static_thin_1/pluto.0.log`. The cylindrical incoming area/volume factor is 48 × 24/24.5. With RK2 weights and dt = 1e−5, this face alone predicts

    Δρ = (1e−5 / 2) × 48 × (24/24.5)
         × [(0.009025579188116 − 0.008978225820415)
          + (0.009024853103990 − 0.008977518477472)]
       = +2.22613407e−8.

The DBL gives **+2.22585943e−8**. The estimate omits changes at other faces after stage 1. The sign, location, magnitude and corrected fields support a common cause. Stationary volume closure was zero even in the failing case and cannot detect unequal gas fluxes.

**Retest evidence.** I checked Raw/`mirror_{axis}_{speed}_{1,16}`, `mirror_final_{axis}_{speed}_15`, `mirror_thin_{1,2,16}` and `mirror_final_static_{legacy,table}_{1,2,16}`. All eight MPI comparisons have 72 duplicate pairs and 214 logged copies per case. Every printed five-component vector matches serial exactly, including the original serial hydro reference. All seven compared fields agree exactly across thin layouts and between thick legacy/table cases. Thin swept volume and gas-volume change are zero.

**Qualification limits.** The isolated mirror fixtures omit `LipSource` at Tools/`synthetic_mirror_build/split_source.c:68`, unlike the original radial/static fixture. The axial before/after comparison already omits it on both sides. The old and corrected one-rank radial hydro probes agree exactly, but the final one-rank pressure fields differ by up to 1.5330e−5 in code units. Confirm the original radial static case with the production source call retained on the corrected build. Keep this distinction in the gate record.

The probe covers face 23, transverse 5–40, step 0 only. Both 15 and 16 **still cut 23 | 24**. Use a verified off-cut layout or translate the mask/probe together to move that stencil inside a rank, and compare all shared open-face copies to 1e−14, including 29 | 30. Retain the corrected-build saved-stencil, thick ≤1e−12, thin ≤1e−10, disabled identity, piston, restart and ledger evidence before promotion under [G-5](../../docs/PREREG_v0.md#L1540). The smooth figures near four are error ratios (order near two). Nothing in these face failures changes the slab classification.
