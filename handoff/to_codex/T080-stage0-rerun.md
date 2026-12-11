
## Update 08:05: binary mismatch on Mpe_cum
- Pull ws. The binding error now lists every differing field with max |diff|, max rel and the node count. There is a new option, `--allow-rederived a,b`, which permits the named fields to differ and lists them in the report.
1. Run once WITHOUT the option and save the full error into the report.
2. If the ONLY fields that differ are `Mpe_cum` and/or `Kpe_cum`, these are the PE cumulatives the v1x9 re-export re-derives; they do not enter x_p.
   - Rerun with `--allow-rederived Mpe_cum,Kpe_cum`.
   - In the report, say how the deployed bin was produced. Find the script or log that made `T079_source_v1x9/target_source.bin` from the it14 NPZ, and compare its sha256 with the replay's `lip_tables/target_source.bin`.
3. If any other field differs (mdot, Tv, rhov, uv, Ts, A, mdot_pe, T_pe), STOP and hand off; do not use the option.
- Hand off `T080-stage0.md` with the trigger verdict line and the table.
