# 周一 12-28 14:00 交付清单

12-26 17:20 起草。图文件都在 `results/PAPER_1228/`，每张图给 PDF 和 PNG。状态写"已定"的不再改数据，只按用户或导师意见改版式。

## 1. 正文图
| 图 | 内容 | 文件 | 数据 | 状态 |
|---|---|---|---|---|
| 1 | 问题和计算框架 | `fig1_framework` | 示意图，无数据 | 已定 |
| 2 | 羽流和冲击波对实验（主图） | `fig2_plume_S4r` | `results/SYNC_1223/S4r/`，`data/exp/` | 已定 |
| 3 | 气体导热与变暗 | `fig_hotcore` | `fig_hotcore_volumes.csv`，`emission_by_temperature*.csv` | 已定，面板 d 为高温和低温气体分列的绝对带内功率 |
| 4 | 光能、气体能量和铜的收支（8 列） | `fig3_attribution_S4W` | `results/SYNC_1223/<算例>/budget.csv`（第一列 it15 在 `results/T078/pe2_thin_G0wr_v1x9_r3/it15/`，图像在 `results/T101/C0/`）；面板 d 用 `results/SP1_1225/` | 已定 |
| 5 | 熔池和飞溅的物理场 | `fig4_liquid_fields_S4r` | `results/SP1_1225/S4r_L12_mC*` | 已定，0.125 µm 网格 |
| 6 | 飞溅高度对实验 | `fig5_spatter_height_S4r` | `results/SP1_1225/{S4r,S5r}_{L11,L12}_mC.tar.gz` | 已定，两档网格 |
| 7 | 羽流、冲击波、飞溅合成总图 | `fig6_composite_S4r` | `results/SYNC_1223/S4r/`，`results/SP1_1225/` | 已定 |

图 2c 阴影为 14 个算例的范围，空心方块为计算时段外的测量值。图 4 的第一个逐步耦合算例为 0.05 ns，其余为 0.00625 ns。图注：`docs/PAPER_FIGURE_CAPTIONS.md`。

同一目录里的 `fig2_plume`、`fig2_plume_S4`、`fig3_attribution`、`fig3_attribution_S4r`、`fig4_liquid_fields`、`fig5_spatter_height` 是旧版或中间版，不交。

## 2. SI
| 内容 | 文件 | 状态 |
|---|---|---|
| 方法和局限性 | `docs/SI_METHODS.md`（表 S1–S4，第 1、2 节方法，第 3 节局限性） | 修订稿；0.0625 µm 飞溅算例 12-27 05:40 中断（340/331 ns），不续算、不采用，文字已更新；Word 和 PDF 周一随终稿重新生成 |
| 参数表 S13–S19 | `docs/SI_PARAMETERS.md` | 用 `scripts/paper_param_table.py` 按物理量生成，保留来源核对标记，不改参数注册表。模型公式见方法部分 |
| 观测量和敏感性比较 | `docs/SI_COMPARISONS.md`，表 S5–S11 对应 `results/PAPER_1228/tables/` 中七张 CSV 表 | 算例、时钟、前沿判据和逐点位置、带内功率、飞溅拟合和可见高度。时钟、位置和可见高度印刷版节选，完整 CSV 保留 |
| 铜数据敏感性（表 S12） | `docs/SI_COPPER_DATA.md` | 完成 |
| 时间步比较 | `docs/SI_METHODS.md` 第 3.1 节表 S3 | 完成 |
| 界面能量差 | `docs/SI_METHODS.md` 第 3.2 节表 S4 | 完成 |
| 能量和铜的账目 | `docs/SI_LEDGER.md` | 完成 |
| 羽流图像（依次为图 S1–S6） | `plume_sheet`、`plume_sheet_S3W`、`plume_sheet_S4r`、`plume_sheet_S4W`、`plume_sheet_S5`、`plume_sheet_S5r` | 完成 |
| 软件版本（表 S20） | `docs/SI_SOFTWARE.md` | 完成 |

## 2b. 正文和文献
| 内容 | 文件 | 状态 |
|---|---|---|
| 英文正文修订稿（5867 词，含摘要 187 词） | `docs/MANUSCRIPT_DRAFT.md` | 按审稿意见修订，图号和补充表已核对 |
| 数字出处、审稿意见处理和待作者回答的问题 | `docs/MANUSCRIPT_NOTES.md` | 完成 |
| 文献（含新增铜物性和热适应系数资料）和候选期刊 | `docs/REFERENCES_1226.md`、`docs/references_1226.bib` | 完成 |

正文和补充材料的 Word 与 PDF 在 `docs/word/`，用 `scripts/paper_docx.py` 生成 Word 后导出 PDF。

## 3. 数据
| 数据 | 位置 |
|---|---|
| 羽流算例的能量账、冲击波、亮度、图像 | 仓库 `results/SYNC_1223/<算例>/` |
| 铜数据敏感性 | 仓库 `results/PARAM2_1225/` |
| 飞溅算例 | 仓库 `results/SP1_1225/` |
| 原始算例（体积大，不进仓库） | 109C `D:\sim_runs\SYNC_1223`、`D:\sim_runs\PARAM2_1225` |
| 程序和输入参数 | 仓库；冻结的源码副本在 109C `D:\sim_tools` |

## 4. 必须随结果一起说明的几点
1. 双向耦合没有证明对时间步收敛：最细两档壁面压力差 0.127，限值 0.10。
2. 靶和羽流之间能量不守恒：论文算例里气体多得约 11.2 µJ（相爆 10.2，蒸发 1.0），所以能量去向是现有模型的结果，不是整个系统守恒的分配；换成守恒的界面后，冲击波的吻合也可能改变。
3. 主图没有达到"不比 it15 差"：全程亮度偏差 0.489，it15 为 0.314；it15 的气体导热没有生效。
4. 200 ns 前过亮，原因未确定。
5. 飞溅约 160 µm 的平台没有复现，液体网格也没有证明收敛。
6. 换用另外两套铜数据，冲击波和三项定性关系保持，多数能量数值变化超过 5%。

## 5. 等用户和导师定
- 图 5 的液体剖面和图 7 的合成图暂留正文，最终位置由作者决定。
- 目标期刊。
- 署名、经费、图像许可、数据存档和缺失的资料来源。
