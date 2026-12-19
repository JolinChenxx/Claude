# T116: conservative floor-source integration

**Implementation checkpoint, not an acceptance result.** The frozen spec SHA-256 is `2a3e7acf1d3df42cb82faf42502578c7c55b00e68cef3bd6f9def9cee5c5ffb0`.

- Added the local SI Heun kernel and PVTE/material adapter. The existing G-1 conversion checks have a side-effect-free status entry point; accounting for existing conversion callers is unchanged.
- The local kernel stages trial and transfer vectors, rejects without publishing, uses the frozen controller/work bounds, and exposes trial/terminal records to the caller. It is not yet connected to `LipSource`.
- Task Scheduler MPI/PVTE **syntax check only** exited 0 (compiler PID 70452; wrapper 30968; projected 54.40/128 logical CPUs). No T116 solver launched.
- Remaining before §5: wire the outer transaction, staged packet/admission, replay/restart and parcel bookkeeping, cross-rank commit, extended audit and ledger output. §5 items 1–4 have not run; no astra handoff or trajectory is authorized yet.
- T115 X was still running under MPI PID 58132, last checked at 84.149713 ns (step 47740). T114 retains priority. No change to hydro CFL, the RKL cap, G-6A/B, or registered thresholds.

## §5 item 1 — dump-17 local fixture

The paired thin/local NEC floor path is wired into `LipSource`. The changes stage gas, diagnostics, parcel histories and budget values; defer publication behind an owner-wide success check; and add replay coverage checks, a common-input fingerprint, same-position checkpoint sidecars, and source transfer/audit output. No trajectory, paired replay or checkpoint exercise has been run. NEC 2/3 column integration is outside the requested pair and explicitly rejects rather than substituting local NEC.

| Gate | 16- and 15-rank audit inputs, evaluated in separate serial fixtures |
|---|---|
| Reconstructed historical internal energy | −46.50272035093 J/m³; target −46.50272035 ± 1e−5 |
| Recomputed historical thin radiation | 0.238697924356738 J/m³; target 0.23869792435673709 |
| New final / minimum internal energy | 650.141427 / 645.952256 J/m³ (positive) |
| New final / minimum temperature | 1521.107394 / 1511.376114 K |
| Integrated condensation / largest stage fraction | 4.037388e−6 kg/m³ / 5.960658e−6 |
| Coverage and trials | Full 1.2484685305492883e−12 s; 615 accepted, zero rejected |
| Midpoint comparison | Settled by N=16384; max scaled difference 7.319574e−5 < 1e−3 |
| Closure and layout | Raw vectors and transfer records identical; maximum energy residual 1.75e−10 J/m³, other residuals in the linked log |

[Fixture transcript](T116_dump17_local.txt). Task Scheduler build PID 34464, fixture PIDs 49260 and 60300, all exited 0. Earlier reconstruction-only fixture PIDs 28776 and 71768 also exited 0. Items 2–4 and the astra handoff are pending.
