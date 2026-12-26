# T081 — P2-SR A3 seed and trial input verification

Rechecked at ws `e34f1471` using the restored T078 it15 v1x9 feedback archive (SHA256 `0cc082007e3be21cb3842118cde406cfc03e456964712df870f8529f2c229277`). Seed merit used the exact full path from the convergence record and exited 0 without changing the archive. Seed Phi = 0.04903996956255102; ledger PASS, Cu closure 6.7421201611e-06, zero unplaced PE mass/energy and no missing evidence.

| Trial | Alpha | Max abs transmission error | Max abs pressure error (Pa) | Nodes outside tolerance (trans / pwall) | Result |
|---|---:|---:|---:|---:|---|
| T078 r3 it16 | 0.25 | 1.110e-16 | 5.960e-08 | 0 / 0 | PASS |
| T081_a050_r2 | 0.5 | 1.110e-16 | 1.192e-07 | 0 / 0 | PASS |
| T081_a0125_r2 | 0.125 | 1.110e-16 | 5.960e-08 | 0 / 0 | PASS |

Target axes match exactly. Per-node tolerances: transmission 1e-12; pressure 1e-3 Pa + 1e-9 times absolute expected pressure.
