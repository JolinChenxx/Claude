# S2/S3 refinement comparison

The 2126881a registered scorer accepts S1/S2 as its primary pair and S3 through `--finer`. The raw scorer output at `S2_S3_pair.json` therefore retains the S1/S2 primary comparison and the S2/S3 results under `detail.finer_comparison`. The prefix table below uses that registered scorer's unchanged `to_rings` and `norms` functions on the first 0.5 ns bins, with the matching budget and target-ledger prefixes. The prefix calculations are in `S2_S3_prefixes.json`.

Scorer SHA-256 is `1c394905bdae6db1a7ecf9f2cc9a0f9a071efecca229f76f758d795a74a9f3dc`. The registered limits are pwall L2 0.10, transmission RMS 0.05, ring impulse 0.10, vapour mass 0.10, and gas absorption 0.05.

| Solver horizon | pwall L2 | Transmission RMS | Ring impulse | Vapour mass (gas, target signed) | Gas absorption (signed) |
|---:|---:|---:|---:|---:|---:|
| 60 ns | 0.110888 FAIL | 0.009503 PASS | 0.055609 PASS | 0.052166 PASS (+5.2166%, +5.2166%) | +4.7713% PASS |
| 200 ns | 0.186472 FAIL | 0.013354 PASS | 0.024623 PASS | 0.106313 FAIL (-10.6308%, -10.6313%) | +3.0191% PASS |
| 400 ns | 0.186848 FAIL | 0.009466 PASS | 0.027687 PASS | 0.118309 FAIL (-11.8308%, -11.8309%) | +3.0191% PASS |
| 800 ns | 0.186854 FAIL | 0.006694 PASS | 0.027196 PASS | 0.120291 FAIL (-12.0291%, -12.0291%) | +3.0191% PASS |

The registered S2/S3 comparison fails pwall L2 at all four horizons and vapour mass at 200, 400 and 800 ns. The 800 ns row matches `detail.finer_comparison` in the raw scorer output. The complete `pair` command status is FAIL, including the S1/S2 primary pair, which remains preserved in the JSON.
