# T116: conservative floor-source integration

**Implementation checkpoint, not an acceptance result.** The frozen spec SHA-256 is `2a3e7acf1d3df42cb82faf42502578c7c55b00e68cef3bd6f9def9cee5c5ffb0`.

- Added the local SI Heun kernel and PVTE/material adapter. The existing G-1 conversion checks have a side-effect-free status entry point; accounting for existing conversion callers is unchanged.
- The local kernel stages trial and transfer vectors, rejects without publishing, uses the frozen controller/work bounds, and exposes trial/terminal records to the caller. It is not yet connected to `LipSource`.
- Task Scheduler MPI/PVTE **syntax check only** exited 0 (compiler PID 70452; wrapper 30968; projected 54.40/128 logical CPUs). No T116 solver launched.
- Remaining before §5: wire the outer transaction, staged packet/admission, replay/restart and parcel bookkeeping, cross-rank commit, extended audit and ledger output. §5 items 1–4 have not run; no astra handoff or trajectory is authorized yet.
- T115 X was still running under MPI PID 58132, last checked at 84.149713 ns (step 47740). T114 retains priority. No change to hydro CFL, the RKL cap, G-6A/B, or registered thresholds.
