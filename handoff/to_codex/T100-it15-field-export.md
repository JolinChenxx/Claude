# T100: export the it15 native gas fields (owner: codex) — status: ready
For panel 1216 (docs/analysis_1216_synthesis.md, W0). Read-only on the run. Source: the T078 r3 it15 run directory (pe2_thin_G0wr_v1x9_r3/it15); dbl every 2.5 ns, 321 files; grid in results/T078/it15_setup/grid.out.

1. **Snapshots.** Write `results/T100/it15_snap_<tns>.npz` at solver t = 108, 178, 188, 208, 228, 238, 278, 328, 358, 528 and 788 ns. These are the S4 frames + 28 ns, plus the S14 times 178/238/358, plus 528.
   - Variables: all primitive variables (rho, vx1, vx2, prs, Cu tracer and any others), T and n_e as computed by the existing export path (export_plume.py or lipsim, as used for imaging), the wall flag, and the cell-centre r and z.
   - Compress with numpy savez_compressed. Keep the full grid.
2. **Pressure drive for VOF mode B.** For every dbl (0–800 ns), extract the gas pressure prs and the wall flag on the window r ≤ 200 µm, z ≤ 400 µm. Write `results/T100/it15_p_window.npz` containing t (ns), r, z, p (Pa, float32, [t][z][r]) and wall (uint8, same shape).
   - If it exceeds 200 MB compressed, keep it on the workstation, push only a README with its path and sha256, and copy it to bvrop8c at C:\Users\admin\T095\ (`scp` via Tailscale host desktop-bvrop8c, user admin).
3. **README.** `results/T100/README.md` gives the units, the frame (z = 0 at the original surface; walls flagged) and the script used. Commit the script as `scripts/export_it15_fields.py`.
4. **Handoff.** Push, and write `handoff/to_claude/T100.md` with the file list and sizes.
