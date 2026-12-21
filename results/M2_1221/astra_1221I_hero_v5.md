# 1221-I · Hero v5

**Clear [hero v5](hero/hero_L13_v5.png) at `27787454` for release.** No must-fix items remain from [1221-H](astra_1221H_hero_v4.md).

I checked the PNG and [script](../../scripts/hero_figure.py#L242) against `3013dcee`. Both 100 m/s keys use the field scales. All 6 overview and 45 inset arrows fit. The ×1.5 label, shared pressure colours, saturation labels and one-way sampling note agree with the data.

At 227.4886 solver ns the native ring has D = 4.80702 µm and R = 9.56522 µm. The script allows 1e−9 for interpolation roundoff. The smallest positive wall contribution among the 12 affected samples is 0.05664, so the mask excludes all 12 and preserves every fully valid sample in the crop.
