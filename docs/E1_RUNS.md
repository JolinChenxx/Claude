# E1 members: how to start and score them, and the first coupled run

    powershell -File scripts\win\start_sync.ps1 -Mode E1a -Tstop 60 ...     0.05 ns; E1b 0.025 ns; E1c 0.0125 ns; without -Tstop to 800 ns
    powershell -File scripts\win\start_sync.ps1 -Mode E1replay -From <run>  gas from the served packets, receipts through the target alone
    python scripts/score_sync.py e1 RUN | e1-pair E1a E1b [--finer E1c] | e1-replay REPLAY RUN

The launcher refuses a build whose `build_provenance.json` does not say `test_hooks: false`, or whose sources differ from it. Hashes of the
executable, the build record, `src/lipsim`, the registry, the case, the scripts and every input table are in `run_manifest.json`. Server output
is in `source/`, compiled caches in `cache/` of the same run. `--unregistered-tables` is for tests; the scorer fails such a run.
The items are in `scripts/score_e1.py`; its header lists the readings of the specification.

Not covered: the bisected depth cells of specification section 5 (a run of the target side), and the 800 ns comparison with observations.

## First coupled run of both sides (2026-12-23, a test, not a result)

e1-gas 9a92fac0 merged with e1-target 98f4794c; 2 um cells (30 columns instead of 188), low-resolution tables, no parcels, 60 ns, one rank.

| | E1a | E1b | E1c |
|---|---|---|---|
| first law, abs(R_E)/L_t | 3.8e-13 | 2.4e-13 | 2.5e-13 |
| lag defect (limit 0.01) | **0.0221** | **0.0234** | **0.0223** |

Replay of E1a: receipts byte for byte the same, target inventories identical.

E1a against E1b fails four limits (pressure 0.142, gas absorption 0.064, target absorption 0.098, recession 0.136). E1b against E1c fails one
(target absorption 0.054 against 0.05).

**The lag defect does not shrink with the interval, so it is not a time lag.** On emitting rings the measured Knight energy exceeds the predicted
one by 1.8e-7, 2.4e-7, 2.4e-7 J for the three intervals (nearly all Knight energy there); the defect is 3.1e-7, 3.9e-7, 4.0e-7 J. The mismatch of the
wall heat and of the absorbed light does shrink. During phase explosion the target puts Ts = Tlim at the ring's mean pressure and so expects no
Knight flux. The gas evaluates it per cell, as specified: cells below the ring's mean pressure evaporate, cells above it do not compensate. At
44.5 ns the two columns under ring 7 (7.8 to 9.0 um) are at 3.5e8 and 2.3e8 Pa. The rings that straddle two columns there (5, 7, 8)
carry 85 % of the Knight mismatch of E1c; ring 6 between them lies in one column and has none.

The cause is the pressure gradient inside a ring at the crater shoulder. Finer columns do not remove that gradient; how large the defect is on the 188
columns has not been measured. A rollback that feeds back the measured Knight receipt (specification 3.7), or a predictor that carries the Knight rate
of the previous interval as it does for W and C, would address it. Either is a change to the registered E1 and is not made here.
