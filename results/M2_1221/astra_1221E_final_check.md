# 1221-E · Final M2 check

**Clear [hero v3](hero/hero_L13_v3.png) at `1da27f6e` for delivery.** The rendered panels, [script](../../scripts/hero_figure.py) and [§1 hero description](DELIVERABLE_M2.md#L27) agree. The one-way interpretation, W2 limits and [§§5–7 H.2 status](DELIVERABLE_M2.md#L155) are correct. No new figure required.

I verified the 4.89384 µm offset at solver 239.9221 ns, 1,748 positive-height segment midpoints, equal aspect and all 29 mirrored pairs of velocity endpoints inside the zoom. The illustrative 0.1–1 MPa scale saturates on six unmirrored segments (maximum 1.299 MPa). The revised caption correctly distinguishes these samples from applied load.

**Remaining text corrections before release** follow from the [1221-D trigger-c check](astra_1221D_hero_review.md#L70).

* [§1, line 25](DELIVERABLE_M2.md#L25) — Restrict trigger b to the height table and mode-C area ledger. W2 uses its own archived pairs. The missing 640 ns sample governs the full-window height metrics only.
* [§4, lines 111–112 and 118](DELIVERABLE_M2.md#L111) — Use “后段高度仍对网格敏感，现有结果尚未证明网格收敛。按完整时间窗规则，暂不报告 L13 的 RMSE、平台斜率和平台残差。” Remove the claim that both plateau difference directions are unknowable. For F at 210–344 ns use “高约 6.7%–8.5%”.
* [§6, line 169](DELIVERABLE_M2.md#L169) — Synchronize with §§0/4. “F 的 L13 到求解器时间 372 ns 仍未复现 L12 在约 262 ns 的失稳。X 的 L13 高度在实验时间 639 ns 比 L12 高 15.2%。”
