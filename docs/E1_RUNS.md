# E1 members: how to build, start and score them, and the first coupled runs

Not covered: the bisected depth cells of specification section 5 (a run of the target side), and the 800 ns comparison with observations.

## One commit for both sides

Runs start from a merge commit of the two branches: `git merge --no-ff e1-target` on top of `e1-gas` (branch `e1-deploy`). Nothing is copied by hand, both
histories stay visible, and `src/lipsim/target/e1_wire.py` is the same file on both. After a change on either side: merge again, build again if `pluto/`
changed, and never mix members of two commits in a pair (the scorer refuses it).

## 60 ns pair on 109C: 188 columns, production tables

Not run on Windows yet. PowerShell, from the checkout; nothing is written to C:.

    # 1. sources: any clone of the repository, in a folder of their own
    git -C <clone> fetch origin
    git -C <clone> worktree add --detach D:\sim_tools\E1_src <e1-deploy commit>
    cd D:\sim_tools\E1_src

    # 2. compiler of the gates (TDM GCC 5.1.0) and its MPI import library, both found by hash
    $env:PATH = 'C:\Program Files\ANSYS Inc\v261\SCADE Rapid Prototyper\contrib\Msys64\mingw64\bin;' + $env:PATH
    New-Item -ItemType Directory -Force D:\sim_tools\E1_build\tmp | Out-Null; $env:TMP = $env:TEMP = 'D:\sim_tools\E1_build\tmp'
    Get-Command gcc, mingw32-make, objdump                    # all three must be found; MSYS make does not resolve the include path
    (Get-FileHash (Get-Command gcc).Source).Hash              # 9F2DE2EFBADBEA1F2A17E140E7C5C1DD8C97438B72C8042E62EE2C2592A85D24
    $lib = Get-ChildItem D:\sim_tools -Recurse -Filter libmsmpi.a | Where-Object { (Get-FileHash $_.FullName).Hash -eq '35C2FCCA5AE7EBA2351517532738543445206F70F381DDDE5C7100C477442153' } | Select-Object -First 1

    # 3. production build: no --test-hooks
    .\scripts\win\run_lipsim.ps1 scripts\build_pluto.py --problem pluto/lip --out D:\sim_tools\E1_build\mpi --platform windows --mpi --mpi-lib $lib.FullName --eos pvte --tc --extra-obj lip_tables.o lip_physics.o lip_glue.o --jobs 8

    # 4. members, each a one-shot task E1_<folder> of 16x1 ranks and one server
    $A = 'D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15'; $X = 'D:\sim_tools\E1_build\mpi\pluto.exe'
    .\scripts\win\start_sync.ps1 -Mode E1a -Archive $A -Exe $X -Out D:\sim_runs\E1\smoke_23 -Tstop 23      # first, about 2 minutes; see below
    .\scripts\win\start_sync.ps1 -Mode E1a -Archive $A -Exe $X -Out D:\sim_runs\E1\E1a_60 -Tstop 60
    .\scripts\win\start_sync.ps1 -Mode E1b -Archive $A -Exe $X -Out D:\sim_runs\E1\E1b_60 -Tstop 60
    .\scripts\win\start_sync.ps1 -Mode E1replay -Archive $A -Exe $X -Out D:\sim_runs\E1\E1a_60_replay -From D:\sim_runs\E1\E1a_60    # after E1a

    # 5. verdicts; every launcher has already scored its own member (score.json, run_manifest.json, <Out>.launch.log)
    .\scripts\win\run_lipsim.ps1 scripts\score_sync.py e1-pair D:\sim_runs\E1\E1a_60 D:\sim_runs\E1\E1b_60 --commit <e1-deploy commit> --out D:\sim_runs\E1\pair_60.json
    .\scripts\win\run_lipsim.ps1 scripts\score_sync.py e1-replay D:\sim_runs\E1\E1a_60_replay D:\sim_runs\E1\E1a_60 --out D:\sim_runs\E1\replay_60.json

After step 3, `build_provenance.json` must say `make_returncode` 0, `test_hooks` false, `lip_T_from_prim_read_as` double, and the two hashes above under `compiler` and
`mpi_lib_sha256`. After step 4 the smoke run must fail on "registered end time" and nothing else, as it does on Linux; it shows the ending, the rank logs and
the production tables on Windows before hours are spent. E1c: `-Mode E1c`, then `e1-pair E1a E1b --finer E1c`. 800 ns: the same without `-Tstop`.
Expect 1.5 to 2 h per 60 ns member (the 0.05 ns run of 1223-O took 5,544 s with 28,983 steps).

The launcher takes `pluto.ini`, `eos.bin`, `opt.bin` and `crown.txt` from the archive and checks both tables against their registered hashes. It refuses a build whose
`build_provenance.json` does not say `test_hooks: false`, or whose sources differ from it. Hashes of the executable, the build record, `src/lipsim`, the registry,
the case, the scripts and every input table are in `run_manifest.json`. Server output is in `source/`, compiled caches in `cache/` of the same run.
`--unregistered-tables` is for tests; the scorer fails such a run. The items are in `scripts/score_e1.py`; its header lists the readings of the specification.

**Laser parameters.** The archived `pluto.ini` holds ten digits, so T_PEAK was 7.6e-11 below the target's value and the light of the two sides differed by 1e-10
to 3e-10. For E1 members the launcher writes E_PULSE, D_BEAM, FWHM and T_PEAK in full from the case, after checking that they agree with the archive to 1e-9; the
scorer requires equality with the target's case. All other modes keep the archived bytes. An E1 member and an S1 member therefore differ by 7.6e-11 in T_PEAK.

**How a run must end.** All of these are items of the scorer, and one failure fails the member:

| item | evidence |
|---|---|
| solver exit code 0 | `pluto_rc` in the manifest. The wire does not carry it; the server says so. Any other value also makes the launcher end with 1 |
| every rank finished | each `run/pluto.<rank>.log` holds "terminal state confirmed" and ends with "> Done"; mpiexec gives one code for all ranks |
| connection closed by both sides | the gas stops sending after the confirmed terminal message, waits until the server has closed too, then closes the socket. Its log line gives the bytes sent and received, which must be the sizes of `e1_receipts.bin` and `e1_served.bin` |
| both journals identical | length and SHA-256 of every request, and every reply, in the server's journal against the two gas files |

A process that ends with the socket open gives `[WinError 10054]` on Windows, like a crash (`results/SYNC_1223/astra_1223N_close.md`). E1 no longer does that. The server
accepts a reset after the confirmation and does not record which ending it saw, so the evidence is the line of the gas. "WITHOUT an answer" there, or no
line, holds the member. After a failure rank 0 logs the phase (hello, settle, terminal; sending or receiving) and the bytes so far. Without `e1.txt` nothing of this
is executed. S0, S1 and S2 still end with an open socket.

**Record sizes.** 188 columns, 80 overlaps, 24 rings: 5,764 bytes per source segment and 3,140 per interval in `e1_receipts.bin`. Segments are at most steps plus
intervals.

| | steps | segments, E1a / E1b / E1c | `e1_receipts.bin`, GB | server journal, MB | `e1_rows.bin`, MB |
|---|---|---|---|---|---|
| 60 ns | 29,000 to 30,000, counted in the G3 runs | 30,000 / 32,000 / 35,000 | 0.18 / 0.19 / 0.22 | 1.7 / 3.4 / 6.9 | 22 / 44 / 88 |
| 800 ns | about 67,000, not counted | 83,000 / 99,000 / 131,000 | 0.5 / 0.7 / 1.0 | 23 / 46 / 92 | 294 / 588 / 1,177 |

The 800 ns count is the CFL limit of the stored C1 fields (100 steps per ns at 107 ns, 16 to 26 from 177 ns on). Source limits on the step are not in it. If all 800 ns
steps of C1 had cost what its first 26 ns did, there would be 170,000, which gives 1.1 / 1.3 / 1.5 GB. `e1_rows.bin` has 18,384 bytes per interval, 2,880 of them for the surface root and the raw residual
of every ring (184 MB of E1c at 800 ns). `e1_roots.jsonl` takes about 1.2 kB for a search with several roots: 65 / 90 / 127 of them in the coarse 60 ns members. `e1_served.bin` is as large as the journal; `e1_states.bin` takes 63 kB per ns.

**Surface root and residual (review 1224-A).** `root` in `e1_rows.bin`: for the packet of every ring and interval the saved trace, the piece of the search path that
holds the root taken, its switches, end residuals and direction, and the root; `solutions` is their number. `face_raw` and `face_left`: surface residual before and after
the 64 eps (packet, settlement). The limit 1e-9 applies to both; a raw value above it is excused only below 4 eps of the conductivity integrals (`face_resolved`).
`scripts/e1_retained.py` forms the retained energy, its fluxes and the duties of cap, block and veto from these files.

**Ineligible members.** If the target scheme of a member failed its own gate (`open_gates` of `source/e1_summary.json`), or the summary does not say,
the member, every pair with it and its replay end as `ineligible - inherited PE profile FAIL`, exit code 1. All other items are still formed and
shown. This holds for every member made before E1-r1.

## Wire 2 and the gas half of the checks of PREREG E1-r2

The scorer reads version 2 of `docs/E1_WIRE.md` only. From the served packets and the segment records it forms Knight mass, energy, kinetic energy and
absorbed light once more, with its own kinetic law and table reader (`scripts/e1_channels.py`), and requires 1e-9 of the throughput of each
channel. The lag report of a member (`detail.lag`, not gated) gives the Knight energy per ring at the served Ts in three readings on the
columns that stay open: ring-centre pressure, own pressure of each overlap in the same segment, own pressure one interval earlier. Their
differences are the spatial part and the delay; changes of the mask are listed apart. The PE solves of check 2 belong to the target side.

`tests/test_e1_gas.py`, scripted server, columns of 2 and of 0.5 um, coarse tables:

| case | result |
|---|---|
| prescribed pressure uniform, 350/230 MPa split at 8 um, reversed; hot and cold rings under one column; rim that covers and reopens; Ts changing | Knight and light rebuilt to 4e-15 of the throughput |
| p = p*(Ts); choked rings | no flux, exactly; included above |
| cutting columns of equal pressure into four | Knight, PE and exposure receipts equal to 1e-9 |
| the same packet, pressure and mask in successive intervals | the same Knight receipt to 1e-9 |
| half-available-Cu limit and energy limit acting (test-only sticking factor and wall temperature) | records add up to the receipts to 1e-12 |
| registered example, ring 7 | centre 267.83 MPa, 7420 K, no flux; overlap 2.005e4 kg/m^2/s over the ring |
| one rank against three | same masks and segments, records equal to 1e-9 |

## Coupled runs on wire 2 (2026-12-23, tests, not results)

Coarse case of the next section, target of e1-target 9a2ad1ef, through the launcher. E1a and E1b were run again at this commit, E1c is from the target side.

| | E1a | E1b | E1c |
|---|---|---|---|
| first law, abs(R_E)/L_t | 2.8e-13 | 3.8e-13 | 5e-13 |
| lag defect (limit 0.01) | **0.0145** | 0.0061 | 0.0028 |
| absorbed light, target against segment records | 6.7e-16 | 6.6e-16 | |

The lag now falls with the interval, but **E1a fails its limit** on these columns. **E1a against E1b still fails four limits**: pressure 0.124 (0.1), gas absorption
0.059 (0.05), target absorption 0.091 (0.05), recession 0.134 (0.1). Whether the 188 columns behave the same is what the 60 ns pair has to show; plan for E1c.

**188 columns with the production tables**, E1a, 2 ranks on Linux, stopped at 27 ns (3,326 segments, phase explosion under way): all items pass except the registered
end time. First law 1.1e-14 of L_t, lag defect 0.0052, light 6.7e-16. The same run stopped at 23 ns gives the reference for the smoke run on Windows. The times of
highest pressure and the moving rim come later, so this says nothing about the lag at 60 ns.

A parallel run of 3 ns whose mpiexec was made to return 3 after a normal end: manifest `pluto_rc` 3, launcher exit code 1, "solver exit code 0" failed.

## First coupled run of both sides, wire 1 (2026-12-23, a test, not a result)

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
wall heat and of the absorbed light does shrink. During phase explosion the target puts Ts = Tlim at the pressure interpolated to the ring centre and so expects no
Knight flux. The gas evaluates it per cell, as specified: cells below that pressure evaporate, cells above it do not compensate. At
44.5 ns the two columns under ring 7 (7.8 to 9.0 um) are at 3.5e8 and 2.3e8 Pa. The rings that straddle two columns there (5, 7, 8)
carry 85 % of the Knight mismatch of E1c; ring 6 between them lies in one column and has none.

The mechanism is the pressure gradient inside a ring at the crater shoulder. Its share of the lag defect is not established: the Knight mismatch is
signed and the defect is a sum of magnitudes (review `astra_1223L_lag.md`). Finer columns do not remove the gradient; the size on the 188 columns has
not been measured. The remedy is registered as PREREG E1-r2: the target evaluates Knight on the gas's own overlaps, with wire 2. These three members
are ineligible and were read with wire 1.
