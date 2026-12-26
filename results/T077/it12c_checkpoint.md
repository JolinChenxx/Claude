# T077 it12c checkpoint

- Solver completion: rc 0, final budget 800 ns; image quick-look: 29 unique SA metric frames (0?740 ns).
- Imaging metadata: strict Stark match, subpix 1, +28 ns, tables v1d_kz, source revision ca5b57c5.
- Frame comparisons: `results/figures/frames_T077it12c_early.png` and `_late.png`; T060, T075 it10 and it12c aligned to experiment at 300 ns; production high-fluence defocus is 500 ?m (disk radius 218 ?m).
- Scorecard: `results/T077/scorecard_it12c.md`; shock log-RMSE 0.066 (21 points).
- Convergence check: FAIL; target-vs-PLUTO absorbed-energy mismatch +15.062%, source-mass change ?59.794%, pwall relative L2 0.742943, transmission relative L2 0.083932. `E_gas_abs/E_inc=0.367822`; PE target/PLUTO mass = 1.44836015e?12 / 1.44856202e?12 kg.
- Numerical continuation it13c has not yet started in this report; it is authorized by the pending handoff and will use 16 ranks, v1x7, relax 0.25 from this completed seed.

## Continuation launch record (2026-12-11, UTC+8)

- Verified prior source archive at `D:/sim_runs/T077/pe2_thin_G0wr_r36/it12/source/target_source.npz` (SHA256 `43f5132de63677637918798e307bd33cc149c1ca2cb7fe10c473170c4b849089`; NPZ opens and contains the expected source arrays). The continuation driver uses this completed iteration as `prev_run` and regenerates the next source with shielding.
- First attempt (`T077_it13c`) failed before MPI during target-source generation with Windows status `0xc06d007f`; verified LAPACK failure was due to the environment PATH omitting the environment `Library/bin` DLL directory. No solver ranks were launched by that attempt; its partial directory was preserved.
- Retried in a distinct clean chain directory `pe2_thin_G0wr_r36_retry1/it13`, using the approved v1x7 executable, 16 ranks, 800 ns, relaxation 0.25, and adding `D:/sim_tools/envs/lipsim/Library/bin` to PATH. Job ID `T077_it13c_retry1` is running in the background; at the last check the iteration was still in source-generation preflight and had not yet created `budget.csv`.

- Retry progress: first valid `budget.csv` rows are present in `D:/sim_runs/T077/pe2_thin_G0wr_r36_retry1/it13`; last observed t_ns=24.4995 with 16 solver ranks active.
- Workstation load at check: 48 PLUTO ranks (three 16-rank jobs) plus 16 A/B imaging workers = 64/64 allocated cores. A/B has emitted the T077 it12b legacy/subpix1 metrics; strict/subpix1 is now running. The low-priority 1210-H diagnostics wait for capacity.

- Figure-generation note: direct Matplotlib `savefig` exits with the environment delay-load error (0xc06d007f); frames were rendered from the same archived radiance arrays using `camera.blur`, `gain_for_reference`, `to_8bit`, and a Pillow compositor. The high-fluence 500 ?m defocus used by the production frame comparison is applied.
