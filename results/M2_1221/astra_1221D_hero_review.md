# 1221-D · M2 hero v2 factual review

**Revise before delivery.** Reviewed [the rendered PNG](hero/hero_L13_v2.png) and [plotting script](../../scripts/hero_figure.py) at `2f9e199b` against the archived inputs. Keep the tier-2 result. The two highest-priority corrections are the “applied pressure” claim in (b) and the categorical evaporation claim in (e). Also identify the two clocks, the F grid, the clipped F curve and which channels actually affected the calculation. No figure, code, simulation or registration changes in this review.

## 1. Panel (e) and overall interpretation

**Suggested title** “Mode C one-way pressure forcing and separate coupling diagnostics”. Keep “it15 gas (one-way reference)” in (a). Add “Prescribed gas → liquid pressure. No VOF feedback to the gas shown.” The current “Two-way coupling” heading and solid “included” frame around heat can imply that heating drove the VOF or that a feedback loop ran. [W2 is post-processing](../../docs/PREREG_v0.md#L1216). Give heat its own “diagnostic only” label. Reserve “applied in VOF” for pressure. W7 and S-v1a are absent from the plotted fields. The existing it15 DROP source does not implement W7.

**Replacement copy** for [lines 226–245](../../scripts/hero_figure.py#L226). Put “W2 interval ≈108–528 ns solver time (≈80–500 ns experiment)” once above the figures.

| Channel | Suggested wording |
|---|---|
| Pressure | “All four VOF runs use mode C. X L13 leading-set excess-pressure impulse ≈0.054 Pa·s (W2 estimate).” |
| Heat — diagnostic | “X L13 maximum mean removal depth 0.045 µm (S_up), below both V/A proxies (0.081 µm). Individual fragments and heating before 108 solver ns remain unresolved.” |
| Cu — capacity only | “S_lo total capacity vs 1.53 ng plume Cu: X L13 0.51 ng (33%), F L11 1.74 ng (114%). Actual transfer unknown. W7 retained for future work.” |
| Geometry — unscored | “S-v1a X restart reached 90 ns. Changed-cut restart failed exact identity. H.2 registered, requalification pending. 800 ns pairs held.” |

I recomputed the trapezoids from the [X L13](../T114/w2/X_L13_mC/w2_budget.json) and [F L11](../T114/w2/F_L11_mC/w2_budget.json) W2 sample rows using the [registered calculation](../../scripts/w2_budget.py#L193). The time label **528 is solver time**. The gas samples span 107.4979–527.4929 ns, paired at the end to VOF 530 ns. The X impulse is 0.054411746 Pa·s, the time integral of leading-area mean signed `p − p_amb`. It is a sampled diagnostic, distinct from the total liquid momentum change or an integral of the actual mode-C accelerations.

The [W2 comparison](../T114/w2/W2_L13.md#L12) uses the generous 4.73 MJ/kg enthalpy. X L13 leading mean depths for K_up, S_lo and S_up are 0.001535, 0.013593 and 0.045136 µm. Both endpoint V/A proxies are 0.081100 µm. The other tested bounds are lower. “Cannot evaporate … under any bound at L13” overstates this screen. [M2 §3](DELIVERABLE_M2.md#L83) correctly leaves local removal and the plateau mechanism open. F L13 has no 528 ns comparison. X L12 even crosses its minimum proxy under S_up.

Total S_lo capacities 0.507303 and 1.743783 ng divided by the **same** 1.527590 ng it15 Cu inventory give 33.209% and 114.153%. The leading subsets are only 0.09986 and 0.61919 ng. A cumulative capacity can exceed an instantaneous inventory. Neither percentage measures the fraction of gas supplied by droplets.

## 2. Panels (a) and (d) — times, coordinates and fields

[Selection](../../scripts/hero_figure.py#L32) uses the nominal file suffix. I read the actual `t_ns` and `nfile` inside each [T100 snapshot](../T100/README.md) and checked the [X L13 facets, pieces and log](../T114/trigger-c/vof/X_L13_mC/crown.log). All times below are ns. All four liquid frames exist. The plotted detached-piece counts (26, 29, 37, 32 before mirroring) match the logs. Frames 620 and 660 are unused.

| Nominal experiment | Gas suffix / dump | Actual gas solver → experiment | VOF solver → experiment | H_any at nominal / at VOF frame (µm) |
|---:|---:|---:|---:|---:|
| 150 | 178 / 71 | 177.4948 → 149.4948 | 180 → 152 | 27.7812 / 28.0938 |
| 210, also (a)/(b) | 238 / 95 | 237.4876 → 209.4876 | 240 → 212 | 39.2812 / 39.6562 |
| 330 | 358 / 143 | 357.4910 → 329.4910 | 360 → 332 | 61.6562 / 62.0312 |
| 500 | 528 / 211 | 527.4929 → 499.4929 | 530 → 502 | 90.9062 / 91.2188 |

Use “Nominal experiment time. Gas ≈0.51 ns earlier, VOF 2 ns later.” Keep the dotted 210 ns line as a nominal guide. For a spatially registered overlay, use `z_P = z_V + D_P(t)` or shift the gas oppositely into the liquid frame. [Lines 70–75 and 113–143](../../scripts/hero_figure.py#L70) currently superpose the two native heights directly. The nearest [mode-C samples](../T114/trigger-c/vof/X_L13_mC/modeC.log) give shifts of about 4.49, 4.89, 5.32 and 5.61 µm. If keeping the image, label it “native-coordinate overlay, approximate alignment” and avoid interpreting contact locations.

* **Shock.** Replace “p = 1.3 p_amb” by “shock proxy — outermost sampled p ≥ 1.3 p_amb on each ray”. [Lines 99–110](../../scripts/hero_figure.py#L99) select the last hit with a finite next sample, without crossing interpolation. Ambient is 0.101325 MPa. On-axis picks are 364, 428, 524 and 632 µm. At 500 ns only 423/721 rays yield a pick in the window. The open sides are cropping, not evidence of a broken front.
* **Cold core.** At the arrow tip `(r,z) = (12,55) µm` the [238 snapshot](../T100/it15_snap_238.npz) interpolates to 200.12 K, Cu mass fraction ≈1, density 0.123 kg/m³ versus about 1.204 kg/m³ ambient. Use “Cu-rich gas near old table limit (≈200 K)”. Drop “dense” and avoid implying a measured condensation state or a particular floor repair. The temperature colour saturates below 251 K and above 39,811 K. The marker value comes from the data.
* **Other keys.** Cu contours 0.1/0.5/0.9 are correct. The right field is normalized, exponentially mapped `|∇log₁₀ρ|`. The natural-log scale factor cancels under the same percentile normalization. Each panel uses its own 98th percentile, so darkness is relative. The streamlines are instantaneous, masked to speed >0.03 km/s and `p > 1.02 p_amb`. Label cyan→magenta “0–4 km/s (saturates at 4)” since eligible speeds reach 4.93 km/s. The L13 minimum spacing 0.0625 µm belongs to the liquid only.

## 3. Panel (b) — pressure and symbols

**Do not call this the applied load.** [Lines 76–84 and 189–206](../../scripts/hero_figure.py#L189) bilinearly interpolate absolute it15 `prs` in MPa at unshifted VOF segment midpoints, using gas 237.4876 ns and liquid 240 ns. The background grid `P` is unused. The [actual mode-C operator](../../spatter/crown.c#L289) uses the face drive for cells touching or below the original face. Elsewhere it offsets the height by `D_P`, marches along the gas normal in 0.25 µm increments up to 8 µm, and uses a validity-masked, time-interpolated excess-pressure table with zero for invalid/far samples ([registration](../../docs/PREREG_v0.md#L1191)). The 239.9221 ns log has `D_P = 4.89384 µm` and nonzero face and invalid area.

For a text-only correction use “Liquid detail with reference gas pressure” and “Colour = absolute it15 p sampled at unshifted facet midpoints, illustrative only.” For a quantitative gas-side overlay, apply the coordinate shift, mask walls and exclude out-of-domain queries. Identify actual forcing only from the branch-aware load. Of 2,037 unmirrored segments, 1,748 have positive midpoint height. Those samples span about 0.1013–0.6220 MPa within the plotted 0.01–20 MPa log scale. The zoom hides the crater below zero. Unrestricted extrapolation even produces 40 nonpositive pressures on hidden segments. Do not extend the plot downward using those values.

* [Frame 240](../T114/trigger-c/vof/X_L13_mC/pieces_0240.dat) contains one pool and 29 detached axisymmetric pieces, consistent with the log. The two sides mirror the same pieces. Positions, mean velocity columns, signs and `a_eq = (3V/4π)^(1/3)` match the [export](../../spatter/crown.c#L560). These are equivalent-sphere symbols for rings, not physical cross sections. The largest centroid height 39.4624 µm plus radius 2.47669 µm exceeds the 39.6562 µm H_any. Read the top from the VOF field.
* The 0.4 µm display minimum is inactive at 240 ns (minimum 0.4995 µm). In the 150 ns strip it enlarges piece 11 from 0.05577 µm. Disclose the size minimum or omit enlarged symbols. Five frame-240 discs extend below the zoom.
* [Lines 90–95](../../scripts/hero_figure.py#L90) use displacement `0.04(±u_r,u_z)` µm for velocities in m/s, so 100 m/s corresponds to 4 µm before arrowhead shrink. The zoom stretches horizontal distances by a factor of **1.466** relative to vertical. Circles look elliptical and directions are distorted. Use equal physical aspect and a velocity key. Tips for pieces 28 and 30 land at |x| = 73.31 and 72.37 µm outside ±70, suppressing both mirrored arrows. Shorten the common scale (e.g. 0.02), or explicitly flag clipped arrows. Missing arrows must not imply stationary pieces.

## 4. Panel (c) and M2 synchronization

[Lines 210–221](../../scripts/hero_figure.py#L210) correctly plot column 3 against column 1 minus 28 ns. H_any is the highest non-solid liquid cell centre with `f > 0.5` above the face, detached pieces included ([definition](../../spatter/crown.c#L534)). The [digitized CSV](../../data/exp/paper/spatter_top_fig4e1.csv) already uses the experiment clock. I checked the 16 in-window black centres against the PNG. The 1,500 ns point is outside the window. Label “digitized Fig. 4e1” and note reading uncertainty about ±10 ns and ±5 µm in the caption.

| PNG curve and minimum liquid spacing | Last experiment ns | Last H_any (µm) |
|---|---:|---:|
| [Blue X L12, 0.125 µm](../T104/vof/X_mC/crown.log) | 772 | 106.812 |
| [Green X L13, 0.0625 µm](../T114/trigger-c/vof/X_L13_mC/crown.log) | 639 | 112.281 |
| [Red F L11, 0.25 µm](../T104/vof/F_L11_mC/crown.log) | 772 | 281.875 |
| [Purple F L13, 0.0625 µm](../T114/trigger-c/vof/F_L13_mC/crown.log) | 344 | 142.906 |

I checked the trace colours and visible endpoints against the rendered axes. L12 and L13 overlap in places. Keep the existing level labels and add the spacing key. F uses the F pressure on the X melt history ([scenario](../../docs/PREREG_v0.md#L1105)). The red curve exits the 200 µm axis between experiment 534 and 535 ns (199.875 → 200.375 µm). Show through 300 µm or label the continuation and endpoint. The L13 curves end at the [07:00 trigger-c snapshot](../T114/trigger-c/SNAPSHOT.txt). No extrapolation. X L13 is **one ns short** of the 640 ns metric endpoint.

[The M2 text](DELIVERABLE_M2.md#L24) explicitly reports trigger b (540/286 experiment ns). Date the hero separately “Curves updated 21 Dec 07:00 UTC+8. W2 uses the archived comparison.” Keep the earlier table dated or recompute its windows before replacing it. The separate trigger-c rendering handoff at `246fcd81` reports using F L13 solver 360 ns for the 330 ns composite, while trigger b used F L11. The 360 ns pair is absent from the committed F VOF directory at that revision. This does not affect the hero, which uses F only as a curve.

[H.2](../../docs/PREREG_v0.md#L1708) was registered at about 06:00. The hero's engineering status is substantively correct. [M2 §§5–7](DELIVERABLE_M2.md#L146) still describe the diagnosis and registration as future work. Suggested update for the affected sentences:

> 换划分续算未通过严格一致性检验。逐位复查显示，相爆源归一化的分区求和顺序改变了注入量，差异经流场传播至时间步选择。H.2 已登记，仍待与 H.1 合并后重新验收。X 在原冻结版本上从断点续算至 90 ns。800 ns 成对算例未放行，运动壁不计入 M2。

## 5. Addendum · Trigger-c update at `607e2350`

**The new endpoint numbers check out.** I joined the four logs in §4 above by identical integer solver ns, subtracted 28 ns, included both endpoints and used the coarser height as the percentage denominator. Rechecked the retained claims at `1da27f6e`. That revision supersedes the original v2 caption and H.2 comments above. See [1221-E](astra_1221E_final_check.md) for v3.

**§§0–1.** The [snapshot](../T114/trigger-c/SNAPSHOT.txt) at 07:00:12 records solver 667/372 ns, hence experiment 639/344 ns for X/F. The [X composite](../T114/trigger-c/fig/X_L13_mC/composite_4e2.png), [F composite](../T114/trigger-c/fig/F_L13_mC/composite_4e2.png) and [six-run ladder](../T114/trigger-c/fig/height_vs_4e1_L11L12L13.png) match the new frame and fallback descriptions, including F 330 nominal (VOF 332 experiment, 360 solver). The 760 ns columns use 762 ns VOF and 740 ns emission on the experiment clock.

Keep the dated [trigger-b metrics](../T114/trigger-b/metrics.md) and [mode-C ledger](../T114/trigger-b/ledger.md). The [full-window rule](../../handoff/to_codex/T114-M2-tier2-assets.md#L19) leaves X L13 one sample short of 640 ns and F L13 short of 440 and 640 ns. No new complete height window opens. This does **not** set the ledger date. [W2](../T114/w2/W2_L13.md) uses its own archived samples through solver 574/316 ns of available X/F logs, distinct from trigger b's 568/314 ns.

> 第 1、4 节使用 12-21 07:00 的 trigger c 快照。第 2 节和第 3 节的 mode C 面积统计保留 12-20 12:00 的 trigger b 结果，W2 沿用单独归档的配对样本。X_L13 的实验时间止于 639 ns，缺少 640 ns 端点，因此不报告该网格的全窗 RMSE、平台斜率和平台残差，也不外推。

**X, §4.** The 331 samples at 0–330 ns give mean absolute difference 0.78201 µm and maximum 2.5937 µm. The three differences at nominal 150, 210 and 330 ns are 0.4063, 0.6563 and 0.5937 µm in magnitude. At 400/500/540 ns the increases are 3.718/8.302/10.312%. At 600 ns, 94.0625 → 106.531 µm is +13.2555%. At 639 ns, 97.4375 → 112.281 µm is +15.2339%. The reported rounded numbers are correct. The gap dips at 407, 420 and 440 ns. “总体扩大” is accurate. A growing discrepancy over **time** between two levels demonstrates grid sensitivity. It cannot determine the continuum error or an order of convergence.

> 在实验时间 400–639 ns，X 的 L13 高度始终高于 L12，相对差距总体由 3.7% 扩大到 15.2%。后段高度仍对网格敏感，现有结果尚未证明网格收敛。

**Replace the old inference about the missing endpoint.** The earlier 540 ns snapshot left 100 samples unknown. At 639 ns the sign of both signed plateau differences is already constrained. Let `h = H_L13(640) ≥ 0` in µm. From the logged sums and [metric definitions](../../scripts/spatter_metrics.py#L36), the L13 minus L12 signed residual is `(1537.9371 + h)/161` µm. The OLS slope difference is `29.40741 + 80000 h/347760` m/s (mean time 560 ns). Both are positive for any admissible last sample. These are algebraic bounds only. Leave both registered cells n/a. RMSE direction and continuum bias remain undetermined.

> 按完整时间窗规则，两级网格目前可直接报告并比较的登记指标为上升速度，L12 为 170.7 m/s，L13 为 183.6 m/s。其余全窗指标待补齐 640 ns 数据后计算。

**F, §4.** The [L12 log](../T104/vof/F_mC_crashed/crown.log) ends at solver 262 ns. L13 reaches 372 ns, 110 ns later. The L12/L13 maximum absolute difference over experiment 0–234 ns is 3.5937 µm. The L11/L13 comparison uses 345 samples over 0–344 ns. All L13 values are higher, with mean absolute gap 5.08941 µm and maximum 11.156 µm at 342 ns. At 150 ns the increase is 9.8023%. Over 210–344 ns the exact range is 6.7448% at 220 ns to 8.5242% at 342 ns. Avoid applying a percentage range to the whole record because L11 starts at zero.

> L11 与 L13 在实验时间 0–344 ns 的逐点绝对差均值为 5.09 µm，最大为 11.16 µm。L13 始终高于 L11，150 ns 高 9.8%，210–344 ns 高约 6.7%–8.5%。

Carry the same trigger-c endpoints into the grid summary in §6. Keep the F resolution-sensitivity caveat in §4.

The earlier F render-input archive gap is closed at `5828efb5`, which adds the [360 ns facets](../T114/trigger-c/vof/F_L13_mC/facets_0360.dat) and [pieces](../T114/trigger-c/vof/F_L13_mC/pieces_0360.dat).
