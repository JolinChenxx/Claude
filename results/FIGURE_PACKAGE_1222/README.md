# 图件包（2026-12-22）：按提出顺序整理

这里收录了 12-20 至 12-22 你让我画的全部图。每张图依次给出：
- **用途**：当时为什么要画这张图；
- **英文图注**：可以直接用在论文里；
- **中文解释**：图怎么读，以及有哪些需要注意的局限。

数字和措辞都经过 astra 核对（核对记录的编号写在每节末尾）。

所有图的时间都是实验时钟（求解器时间 − 28 ns），除非另有说明。图注英文原稿另存在 `docs/PAPER_FIGURE_CAPTIONS.md`（draft 1，已按 astra 1222-B 修订）。

| 序号 | 文件 | 对应的要求 | 日期 |
|---|---|---|---|
| 01（新） | `01_overview_v7_X.png`（主）、`01_overview_v7_F_alternate.png`（F 工况备选） | 总图 v7：近轴区不再空白，熔池内有温度场，飞溅画成连续液冠加液滴。(c) 是**示意性三维重建**，方位向形状不是算出来的；英文图注与说明见 `01_overview_v7_caption.md` | 12-22 |
| 01（旧） | `01_M2_hero_overview_v6.png` | M2 总图：信息量全的一张物理场图，涵盖飞溅、羽流耦合和冲击波；(b) 改用 VOF 场画液体，并加上晚时刻对比 | 12-20 提出，12-21 定稿 |
| 02a–c | `02a/02b/02c_M2_*.png` | M2 正式稿配图：Fig. 4e2 型叠加图（X、F）和高度对比图 | 12-21 |
| 03 | `03_paper_Fig1_schematic.*` | 论文 Fig. 1 示意图 | 12-21 |
| 04 | `04_paper_Fig2_plume_shock.*` | 论文 Fig. 2：羽流与冲击波验证 | 12-21 |
| 05 | `05_paper_Fig3_liquid_fields.*` | 论文 Fig. 3：VOF 液体场 | 12-21 |
| 06 | `06_paper_Fig4_spatter_vs_exp.*` | 论文 Fig. 4：飞溅与实验的定量比较 | 12-21 |
| 07 | `07_paper_Fig5_coupling_diagnostics.*` | 论文 Fig. 5：耦合诊断 | 12-21 |
| 08a | `08a_low_fluence_shock_spatter.*` | 低通量补算：冲击波和飞溅 | 12-22 |
| 08b | `08b_low_fluence_frames_exp_it0_it1_it2.png` | 低通量补算：发光帧四行对比 | 12-22 |
| 08c | `08c_low_fluence_imaged_X.png`（主）、`08c_low_fluence_imaged_F_alternate.png` | 低通量成像图（与高通量同一成像链）：相机帧（对焦 / 150 µm / 500 µm 离焦）、合成阴影、阴影叠加发光；离焦取值依据见 `08c_low_fluence_imaged_caption.md` | 12-22 |

需要 PDF 矢量版的图（03–08a）都附了 `.pdf`。生成每张图的脚本见各节末尾。

---

## 01 M2 总图（hero overview，v6 定稿）

**用途**：交 M2 时用的一页总览图。按你的要求，(b) 不用手画圆圈，直接用 VOF 场画液体；后来又加了一个晚时刻做对比。

**English caption**

ns-laser Cu ablation: spatter, plasma plume and shock wave (M2, mode C).

(a) Mirrored it15 field at nominal t = 200 ns (gas 199.5 ns, liquid 202 ns).
- Left half: log₁₀T with Cu mass-fraction contours.
- Right half: normalised numerical schlieren with gas streamlines.
- Dashed curve: outermost p ≥ 1.3 p_amb per ray, a 2D proxy for the shock.
- The liquid is the VOF f ≥ 0.5 region from the X L13 field snapshot, overlaid in native coordinates without the D_P ≈ 5 µm offset.

(b) VOF liquid in the r–z section at 202 ns and 502 ns, in an identical view.
- Opacity encodes f; colour encodes |u|; arrows mark f > 0.9.
- The background is the illustrative absolute it15 pressure, shifted by D_P.
- At 502 ns, 10 sampled regions lie outside the crop; the highest is at z ≈ 91 µm, r ≈ 123 µm.

(c) H_any compared with digitised Fig. 4e1.

(d) Time strip at 150, 210, 330 and 500 ns.

(e) Status of the coupling channels: only the plume-to-liquid pressure is applied, one-way in mode C. Heating and the Cu capacity are diagnostics. The moving-wall geometry is not part of these fields.

**中文解释**
- 一张图里放了羽流温度和铜蒸气、冲击波、VOF 液面与液滴、飞溅高度对实验的比较，以及四条耦合通道的现状。
- (b) 的两格视窗和色标完全相同。502 ns 那一格看起来液体少，是因为大部分液体已经飞出视窗，不能据此推断蒸发或减速。
- 气体用的是 it15 单向参考解，图里没有 VOF 对气体的反馈。
- 核对：astra 1221-D、E、H、I、K。脚本：`scripts/hero_figure.py`。

---

## 02 M2 叠加图与高度对比

**用途**：M2 正式稿第 1 节的配图（12-21 07:00 的数据）。

**English caption**

(02a, 02b) Synthetic Fig. 4e2-style composites for X_L13_mC and F_L13_mC.
- Rows: shadowgraph proxy, band-b emission, composite and liquid zoom.
- Columns: 150, 210, 330, 500 and 760 ns.
- Panels that fall back to coarser grids are labelled: X at 760 ns uses L12; F at 500 and 760 ns uses L11. The 760 ns emission frame is at 740 ns.
- The liquid uses branch R, in which each detached ring is realised as Rayleigh–Plateau drops. This is a synthetic assumption.

(02c) H_any for six runs, X and F at L11, L12 and L13, compared with digitised Fig. 4e1.

**中文解释**
- 这几张是 M2 交付时就有的图，形式和原文 Fig. 4e2 对应。
- 液滴的 R 分支是成像时的合成假设，astra 建议论文主图改用 T 分支，或者明确注明 R 是假设。
- 数据：`results/T114/trigger-c/`。

---

## 03 论文 Fig. 1：示意图

**English caption**

Figure 1. Problem, computational chain and coupling channels (schematic, not to scale).

(a) A 1064 nm, 60 ns pump pulse (modelled as a Gaussian of 60 ns FWHM) irradiates a Cu target, forming a melt pool and crater, a Cu plasma plume, a shock wave and molten-Cu spatter. In the axisymmetric model, off-axis detached pieces are rings; the marks are schematic sections through them. The experiment records side-view plume emission with a 10 ns gate and, separately, pump–probe shadowgraphy with a 515 nm probe.

(b) The target model (temperature-dependent absorptance, 1D conduction per ring, Knight-layer evaporation and phase explosion, melt and crater history) is iterated with PLUTO 2D r–z radiation hydrodynamics (LTE Cu–air EOS). The iteration exchanges the wall pressure and the laser transmission. The high-fluence reference used here is Picard iterate it15, for which the pressure and energy convergence criteria are not met.

Two branches follow from it15:
- synthetic imaging (band-b emission over a 10 ns gate; an Abel-projected Gladstone–Dale shadow proxy);
- Basilisk VOF spatter simulations at three grid levels, forced in mode C.

In mode C, X uses the it15 input wall pressure and F its projected feedback; both use the X melt history. The selected face drive is applied below the original face, and the shifted, masked gas pressure above it. The VOF surface evolves without returning mass, energy or geometry to it15.

The comparisons with ref. [Chen 2025] are: Fig. S4 tests the synthetic emission, Fig. 3d the gas shock track, Fig. 4e1 the VOF spatter top and Fig. 4e2 the composite images.

(c) Exchange with the resolved VOF liquid:
- pressure is the only channel applied from plume to liquid (one-way, mode C);
- heating (W2) and the Cu evaporation capacity are diagnostics;
- moving liquid geometry is not included, and no VOF mass, energy or geometry feeds back to it15.

**中文解释**
- 这是矢量画的示意图，标注了"不按比例"，不含任何计算数据。
- 用来交代三件事：实验装置、计算流程，以及"哪些耦合真正算了、哪些只是诊断"。
- 核对：astra 1221-O。脚本：`scripts/paper_fig1.py`。

---

## 04 论文 Fig. 2：羽流与冲击波

**English caption**

Figure 2. High-fluence plume and shock wave: model fields and validation.

(a) it15 fields at 79.5, 149.5, 299.5, 499.5 and 759.5 ns, mirrored about the axis.
- Left half: log₁₀T, with the colour saturating below 2.4 and above 4.6, and Cu mass-fraction contours at 0.1, 0.5 and 0.9.
- Right half: per-frame normalised numerical schlieren.
- Dashed curve on both halves: outermost p ≥ 1.3 p_amb along each ray, a 2D proxy for the shock.

(b) Experimental Fig. S4 frames (8-bit levels recovered by inverting the published jet colour map) compared with synthetic it15 frames: band b, self-absorbed, unmasked camera, a defocus disk of radius 218 µm (500 µm defocus, set from the 0, 20 and 30 ns frames) and a single series gain fixed at 300 ns. The target surface is placed at the bottom of the frame because the crop origin of S4 is not stated. The number of model pixels at ≥250/255 is given for each shown time.

(c) Axial shock radius (near-axis p > 1.2 p_out) compared with digitised Fig. 3d (high fluence). log-RMSE = 0.096 over the 21 of 23 points that fall within the simulated 772 ns; the 840 and 937 ns points lie after the end of the run.

(d) Image-moment widths σx and σz and the masked 8-bit summed signal L normalised at 300 ns. Lines: model it15; symbols: measurements on the S4 frames.

The it15 run uses an EOS table with a temperature floor near 200 K, which issued repeated threshold warnings (Methods).

**中文解释**
- 高通量的模型全部来自 T078 r3 it15，即第 15 次 Picard 迭代。图中的"unmasked camera"指成像时不加飞溅边缘遮挡（原先叫 C0），和迭代次数无关。
- 冲击波与实验吻合得很好（0.096）。羽流后期衰减偏慢（L730/L300：模型 0.204，实验 0.107），σz 早期偏小、后期偏大，这些在图里都如实画出。
- 核对：astra 1221-N。脚本：`scripts/paper_fig2.py`；数据说明：`results/paper/fig2.notes.md`。

---

## 05 论文 Fig. 3：VOF 液体场

**English caption**

Figure 3. Liquid fields from the VOF simulations (r–z sections).

(a) Case X at the finest grid (L13) at 202, 302 and 502 ns, all in the same view. Opacity encodes the volume fraction f; colour encodes the liquid speed |u|. The outline is the f = 0.5 contour, arrows mark f > 0.9 and grey is solid.
- The background is the illustrative absolute it15 pressure. The liquid frames at 202, 302 and 502 ns use the gas pressure at 199.5, 299.5 and 499.5 ns, sampled at z_P = z_V + D_P with D_P = 4.83, 5.25 and 5.61 µm; the 302 ns pairing applies to both X and F. The gas does not see the liquid. White indicates no gas sample, including the it15 ring-wall stencils.
- "+N outside view" counts connected f > 0.5 regions that lie wholly outside the view within each export window. At 502 ns the highest visible liquid is at 39.6 µm, while the full-sample top (91.2 µm, r ≈ 123 µm) lies off the panel.

(b) Crown-rim magnification at 202 and 302 ns.

(c) Case F at 302 ns, shown in a taller view. Above z = 112 µm only 0.5 µm far-field samples exist: the raster top at f > 0.5 is 111.8 µm, whereas the native H_any is 123.5 µm.

The panels use Basilisk full-field snapshots with 0.125 µm near-field sampling, displayed on a 0.0625 µm nearest-cell raster. X and F share the X melt pool. Off-axis detached pieces are axisymmetric rings shown in true section.

**中文解释**
- 这张图是总图 (b) 的扩展版：画出冠状液膜从翻起、断裂到飞散的过程，以及 F 工况的轴向射流。
- F 的射流顶端在 112 µm 以上只有 0.5 µm 的粗采样，所以图里的射流比实际矮了约 12 µm，图上已注明。
- 原计划的面驱动时空图 (d) 这一版没做。
- 核对：astra 1221-N。脚本：`scripts/paper_fig3.py`；数据说明：`results/paper/fig3.notes.md`。

---

## 06 论文 Fig. 4：飞溅与实验比较

**English caption**

Figure 4. Spatter top compared with the experiment.

(a) Spatter top H_any versus digitised Fig. 4e1 for the X and F cases at grid levels L11, L12 and L13 (dotted, dashed and solid lines).
- F L12 became unstable at 234 ns, and the archived F L13 log ends at 344 ns.
- H_any is the unsmoothed maximum height of liquid cells with f > 0.5, including detached pieces. In X L11 it switches intermittently between height branches; the height trace alone cannot establish physical breakup or disappearance.

(b) Registered metrics:
- rise speed, from an OLS fit over 130–440 ns;
- RMSE, against the Fig. 4e1 heights over 90–640 ns;
- plateau slope over 480–640 ns;
- plateau residual, the mean H_any over 480–640 ns minus 160 µm.

n/a marks a registered window that the run does not cover. The vertical references apply only to the rise speed: the digitised OLS value of 293.3 m/s and the published value of 344 m/s. The late X heights remain sensitive to the grid.

**中文解释**
- 实验点落在 X 和 F 之间：X 偏低，F 偏高。
- X 的 L13 比 L12 高，而且差距随时间增大，说明后段高度还没有网格收敛。
- 所有指标都是事先登记过的，没有覆盖到登记时间窗的格子标 n/a。
- 核对：astra 1221-G、N。脚本：`scripts/paper_fig4.py`。

---

## 07 论文 Fig. 5：耦合诊断

**English caption**

Figure 5. Coupling diagnostics.

The leading set comprises the valid facet midpoints above 0.5 µm and within 10.72 µm of H_any. Gas times run from 79.5 ns (VOF 82 ns); the common comparison time is gas 499.5 ns / VOF 502 ns.

(a) Area-mean signed (p − p_amb) over the leading set (W2), shown as dots on the left axis, and its running time integral, shown as pale lines on the right axis. The integral reaches 0.0544 Pa·s for X L13 and 0.2169 Pa·s for F L11 at the comparison time. This is not the clipped load that mode C applies.

(b) Equivalent removal depth, obtained by integrating the leading set's area-mean heat flux for the K_up, S_lo, S_up and S_up(no radiation) branches (enthalpy 4.73 MJ/kg). It is compared with the instantaneous minimum leading-set V/A proxy. The minimum can differ from the top piece and includes an assigned 0.125 µm attached-edge proxy. Heating before 80 ns and the removal of individual fragments are not resolved.

(c) Cu evaporation capacity, obtained by integrating S_lo over the whole sampled interface above 0.5 µm and assuming that all of that energy evaporates Cu at 4.73 MJ/kg. It is compared with the it15 gas Cu inventory: 0.507 ng (33%) for X L13 and 1.744 ng (114%) for F L11 at the comparison time. These are upper bounds, not transferred masses.

(d) Detached pieces of X L13 (pool = 0): volume-equivalent radius against the magnitude of the piece-mean velocity, one point per piece. Labels are not tracked between frames.

**中文解释**
- 这张图回答"羽流对液体做了什么"，分压力、受热、铜源三个方面，(d) 补充脱离液环的统计。
- 结论：
  - 受热不足以把前沿液体蒸发掉；
  - 铜源只能给出上限，X 约为羽流中铜的 1/3，F 超过羽流中的铜总量，但都不是实际输运量。
- 核对：astra 1221-N、1222-B。脚本：`scripts/paper_fig5.py`。

---

## 08 低通量补算（42 J/cm²）

**用途**：12-21 你决定补的一组低通量模拟，12-22 交付。完整汇总见 `results/T120/LOW_FLUENCE_SUMMARY_1222.md`。

**English caption (proposed SI figure)**

Low fluence (42 J/cm², 0.32 mJ): L-1 diagnostic Picard sequence.

(08a-a) Axial shock radius for it0, it1 (α = 1/2) and it2 (α = 1/4) compared with digitised Fig. 3d (low); log-RMSE is 0.575, 0.637 and 0.630.

(08a-b) L12 spatter top, with the model OLS rise over 130–440 ns (L-1) in the legend. The digitised Fig. 4d1 points (post hoc OLS 174 m/s) were added after the model results; they are a descriptive overlay only, with no registered score. The gas parcel model retains the high-fluence 344 m/s input. The published ≈190 m/s edge speed has an unspecified fit window and was used only for comparison.

(08b) Low-series frames: experiment and model it0, it1 and it2. Each model row is calibrated with its own single gain, from the 280 ns model frame to the experimental L interpolated at 300 ns.

"Accepted" means that a trial satisfied the diagnostic step rule; it does not mean the sequence has converged. For it2, the energy mismatch is +5.87% and the relative wall-pressure residual is 0.436.

**中文解释**
- 低通量用完全相同的模型和设置，只换激光参数。按登记规则从 it0 独立起算，迭代了三次：it0 → it1 → it2。
- 能量偏差从 −55% 收窄到 +3–6%，但还没有收敛。
- 实验 10 ns 时冲击波半径 39 µm，模拟只有 3 µm，早期膨胀明显不足，原因尚未分离。后期 it1、it2 的冲击波半径约为实验的 0.82–0.84。
- it2 后期羽流的纵向宽度接近实验，但半径偏小。
- 飞溅上升速度和数字化的实验曲线同一量级：实验 174 m/s，it1 为 164/169 m/s（F/X）。但末段偏低：480 ns 时实验约 94 µm，it1 的 F、X 约 74、79 µm。
- Fig. 4d1 是看到结果之后才数字化的，只作描述性对比，不算登记评分。
- 放论文正文还是 SI，等你和老师商量后再定。
- 核对：astra 1222-A、B。脚本：`scripts/t120_low_summary_fig.py`。

---

## 计算与自动化状态（12-22 约 07:40）

- **已完成**：
  - 低通量 T120 的三次迭代及全部 12 组飞溅；
  - Fig. 4d1 数字化（T121）；
  - X_L13_mC 已跑到 800 ns。
- **仍在 109C 上运行**（长时间、无需看护的求解器，未中止）：

  | 进程 | 内容 | 进度 | 预计还需 |
  |---|---|---|---|
  | PID 1202 | F_L13 mode A | 640 ns | 约 34 小时 |
  | PID 6982 | F_L13_mC mode C | 454 ns | 约 67 小时 |

- **已暂停**：
  - 运动壁 H.2（T119）停在单独测试的中途，已通过的测试和代码哈希都已存档，续做点有记录；
  - Codex 的 6 个定时任务和 1 个 Windows 触发任务已关闭；
  - 我这边的整点汇报、4 小时例行检查和交接监视也已停止。
