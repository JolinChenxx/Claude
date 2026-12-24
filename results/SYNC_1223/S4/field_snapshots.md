# S4 field snapshots

The S4 export contains the 11 native outputs nearest the T100 requests at 108, 178, 188, 208, 228, 238, 278, 328, 358, 528, and 788 ns. Each requested time is recorded in the filename. The scalar `t_ns` records the actual native solver time and `nfile` records the PLUTO output number.

The arrays were checked against the corresponding T100 files. All keys, array shapes, and `r_um`/`z_um` grid values match. The exporter uses the T100 fields and units, including the EOS-interpolated electron density `ne` in m^-3. `rho`, velocity fields, `prs`, tracers, and `T` retain the PLUTO snapshot conventions documented in `results/T100/README.md`. The `wall` array is the same all-zero placeholder used by T100 because these PLUTO runs do not contain a dynamic VOF wall mask.

The reusable exporter is `scripts/export_run_fields.py`. For a completed run with `dbl.out`, `grid.out`, and `lip_tables/eos.bin` in its run directory, use `python scripts/export_run_fields.py RUN_DIR --label LABEL --out OUTPUT_DIR`. For example, S4r can use label `S4r` and its own result directory. It refuses to write a requested snapshot when the run has not reached the corresponding T100 time.

| File | Actual solver time (ns) | Output | Bytes | SHA-256 |
|---|---:|---:|---:|---|
| S4_snap_108.npz | 107.4994 | 43 | 2,060,938 | `6e40f2cfd76cc11886386892e92eb4d2acd825e17f6d7fd4fc59b3fb571454b5` |
| S4_snap_178.npz | 177.4885 | 71 | 2,343,301 | `3705e3148a96464735076bd93ddbdad355f276131c8e243b9629132ce4e0856d` |
| S4_snap_188.npz | 187.4816 | 75 | 2,367,056 | `113071c94562a6ea216550a958352aa68160a5e348e139ea36f371ac8faab555` |
| S4_snap_208.npz | 207.4932 | 83 | 2,442,177 | `9635f8bb0b7258a0e523e04037200047d96972009e7ed46b7cb12e84fbebc2f6` |
| S4_snap_228.npz | 227.4789 | 91 | 2,487,871 | `1f6c2add8897bde680e40cea3252c27783b2700dd449c5a41d51278a72cef29b` |
| S4_snap_238.npz | 237.4825 | 95 | 2,511,239 | `28b4737fb830a1049742d71c9eccf137b615a692e13004a3aae2028ee1593e73` |
| S4_snap_278.npz | 277.4990 | 111 | 2,598,854 | `628287e81c69fecf62cfe9ca0dc02f8ef7ca3bce8c8d3134bd8e59297a80369a` |
| S4_snap_328.npz | 327.4802 | 131 | 2,673,486 | `c8bf6a5144a99fbacdbe4678811566430aef6db1b6d8e77a9e7a10ae00b4c725` |
| S4_snap_358.npz | 357.4906 | 143 | 2,704,873 | `0f9e88177c703e7d720680f36c2062eaf204745c6be57f7bdd02b3532efea52c` |
| S4_snap_528.npz | 527.4896 | 211 | 2,842,115 | `e7f8c727fdc522f9122c73548bc3040b94183348053d7a702f75b8eca0db67ef` |
| S4_snap_788.npz | 787.4900 | 315 | 2,939,341 | `a9ff297de7b732c9867f85b6951ddb01a29723a2a3b008c512db17ffc6f6a9b0` |
