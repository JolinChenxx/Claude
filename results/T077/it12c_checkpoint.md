# T077 it12c checkpoint

- Solver completion: rc 0, final budget 800 ns; image quick-look: 29 unique SA metric frames (0?740 ns).
- Imaging metadata: strict Stark match, subpix 1, +28 ns, tables v1d_kz, source revision ca5b57c5.
- Frame comparisons: `results/figures/frames_T077it12c_early.png` and `_late.png`; T060, T075 it10 and it12c aligned to experiment at 300 ns.
- Scorecard: `results/T077/scorecard_it12c.md`; shock log-RMSE 0.066 (21 points).
- Convergence check: FAIL; target-vs-PLUTO absorbed-energy mismatch +15.062%, source-mass change ?59.794%, pwall relative L2 0.742943, transmission relative L2 0.083932. `E_gas_abs/E_inc=0.367822`; PE target/PLUTO mass = 1.44836015e?12 / 1.44856202e?12 kg.
- Numerical continuation it13c has not yet started in this report; it is authorized by the pending handoff and will use 16 ranks, v1x7, relax 0.25 from this completed seed.
