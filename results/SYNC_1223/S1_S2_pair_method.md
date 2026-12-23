# S1/S2 pair scoring notes

The registered `2126881a` scorer source is unchanged (SHA-256 `1c394905bdae6db1a7ecf9f2cc9a0f9a071efecca229f76f758d795a74a9f3dc`). A direct CLI invocation on this workstation terminated inside NumPy 2.4.6 `np.linalg.norm` with Windows fatal exception `0xc06d007f` on the scorer's 1600×24 pressure-difference array. The same call crashes for a flattened vector of length 4096 or greater, while NumPy elementwise reduction succeeds.

To preserve the required result, the scorer source was run unchanged with a process-local replacement for that single Frobenius L2 call, using `sqrt(math.fsum(x*x))` on the flattened float64 values. This is mathematically the same L2 quantity, with a different summation order. The score JSON records this environment workaround. The values are far from any norm limit except as shown in the table. No run, model input, or scorer file was changed.

The pair fails at 800 ns. `pwall_rel_l2=0.207050` exceeds 0.10. S1 also fails its independent DROP checks, with `drop_m=0.0816980` and `drop_a0=0.244205` against 0.05. S1/S2's raw server-close text is still `WinError 10054`; the registered 1223-N close adjudication passes both runs because they have rc 0, complete 16-rank outputs and exactly one acknowledged FINAL. The pair's vapour metric at 800 ns is 0.0925246, which is below 0.10 and at or above 0.10/1.5, so the registered third-member margin remains pending in addition to the independent failures.

See `S1_S2_pair.json` for itemized outputs, limits, the 60/200/400/800 ns prefix metrics, signed gas and target vapour changes, and scorer/runtime provenance.
