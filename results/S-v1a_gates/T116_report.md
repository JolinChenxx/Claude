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

## §5 case list — stopped at first accuracy failure

**Blocked:** the condensation sign-crossing case exceeds the frozen maximum scaled error of 1e−3. The independent midpoint reference itself converged. No retry with altered parameters or thresholds.

| Case | Accepted/rejected | Maximum scaled error | Result |
|---|---:|---:|---|
| Mixed wall heating | 42/0 | 2.521053e−5 | Within limit |
| Mixed wall cooling | 22/0 | 9.529163e−4 | Within limit |
| Nearly pure Cu, positive removal | 1/0 | 8.016267e−7 | Within limit |
| Hot/high kinetic | 3/0 | 3.005619e−5 | Within limit |
| Cold gas, radiation limiting | 1/0 | 0 | Within limit; zero debit, two stage limits |
| Warm unbounded radiation | 1/0 | 1.005048e−10 | Within limit |
| Evaporation veto | 1/0 | 5.645902e−16 | Within limit; exact zero removal |
| Condensation sign crossing | 60/0 | **1.142399349e−3** | **FAIL** |

At the failing point (ρ = 0.00064997309404 kg/m³, Y = 0.5, T₀ = 900 K, Ts = 1800 K, H = 2.960427142e−13 s), the raw removal rate switches from zero to positive. The last two midpoint max changes were 5.704147e−6 and 4.989631e−7 (N=512/1024). Heun thermal/total condensation energy is 0.0003649621431 J/m³ versus 0.0003645456864 J/m³; kinetic removal is exactly zero. Mass removal is within the limit (9.880246e−4 scaled); energy is not. No stage was rejected.

[Rate-case transcript](T116_rate_cases.txt). Task Scheduler build PID 72460, fixture PID 72720 (exit 1). The supported >half-Cu case, refinement/order, closure/failure injection, pair exercise and all trajectories were not run. T115 X was left running. No scoring, threshold changes or G-6C trajectory launch.
