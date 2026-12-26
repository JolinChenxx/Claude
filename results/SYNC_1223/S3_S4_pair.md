# S3/S4 time-refinement comparison

S3 (0.0125 ns) was compared with the finer S4 (0.00625 ns) using the unchanged 2126881a scorer functions `compare`, `to_rings`, and `norms`. The prefix rows use the first 0.5 ns gas-bin intervals and matching budget and cumulative target-ledger prefixes. The raw values and method are in `S3_S4_pair.json`. Scorer SHA-256 is `1c394905bdae6db1a7ecf9f2cc9a0f9a071efecca229f76f758d795a74a9f3dc`.

| Solver horizon | pwall L2 / 0.10 | Transmission RMS / 0.05 | Ring impulse / 0.10 | Vapour mass / 0.10 (gas, target signed) | Gas absorption / 0.05 (signed) |
|---:|---:|---:|---:|---:|---:|
| 60 ns | 0.057416 PASS | 0.005195 PASS | 0.035090 PASS | 0.033622 PASS (+3.3622%, +3.3510%) | +3.1821% PASS |
| 200 ns | 0.097625 PASS | 0.007531 PASS | 0.011207 PASS | 0.051672 PASS (-5.1672%, -5.1670%) | +1.8760% PASS |
| 400 ns | 0.097832 PASS | 0.005338 PASS | 0.012172 PASS | 0.058510 PASS (-5.8510%, -5.8510%) | +1.8760% PASS |
| 800 ns | 0.097837 PASS | 0.003775 PASS | 0.012420 PASS | 0.059763 PASS (-5.9763%, -5.9763%) | +1.8760% PASS |

The registered 800 ns comparison passes all five limits. Pwall L2 is above the limit/1.5 margin threshold, so the PREREG_v0 S3/S4 rule records a pass without margin because S4 is the finest planned member.

S4 member score raw status is FAIL only for the server-complete item carrying the Windows `WinError 10054` close text. The registered `check_close.py` adjudication passes, with applicable parts 1, 2, and 4 passing.
