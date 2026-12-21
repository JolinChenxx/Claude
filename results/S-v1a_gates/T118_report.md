# T118 H.1 replay clock

The specification SHA-256 matches the registered prefix `6681b94b8cecdbc7`.
The candidate has an initial passive capture of the full-step driver clock.
The independent rational checker core passed a Python smoke check of A→A,
A→B and B→A intersections, and a positive final share at the predecessor of 1.

The RPL2 stream, consumption transaction, checkpoint, audit integration and
full checker remain in progress. No candidate executable has been frozen or
run. The §4 table is pending and this smoke check supplies no gate credit.

### Archived ring-11 regression

Using the stored binary64 packet and overlap from frozen writer record 1479, ring 11, reader step 1480, the checker reproduced the frozen energy receipt bitwise. The relative error against the exact rational share was 6.5566938300824374e-12. Direct duration weighting on the same overlap gave relative errors of 5.569947551948778e-17 for mass, 3.57259870109998e-17 for energy and exactly zero for impulse. This is a Python arithmetic regression. The integrated candidate and the full §4 table remain pending.

### H.1 clock and RPL2 wire components

The candidate now has the binary64 interval validity, staged cursor intersection, direct duration share and terminal exhaustion helpers, plus the little-endian codec and an independent Python parser. The wire layout is 60 bytes for the header (`4s I 4s d d 6I Q`: magic, version, ns unit, span, rank, rank count, radial rank count, axial rank count, inclusive/exclusive owned ring bounds, fingerprint), 44 per record (`Q d d d d I`: step, a, b, dt, dt_SI, packet count), and 28 per packet (`I d d d`: ring, mass, energy, impulse). Doubles are binary64. Encoding uses no native structure padding.

The record-1479 Python regression was rerun successfully. The stream and cursor helpers still need integration with LipSource, seal verification, the commit/checkpoint path and the receipt audit. No H.1 candidate executable was built or run, and the registered test table is pending.

The C wire reader now decodes the fixed fields and distinguishes clean record-boundary EOF from a short read. The lane validator checks the expected header, ownership, interval sequence and exact terminal endpoint and stages validated records through a visitor. The solver still needs to call this reader and bind it to the seal and restart path before qualification.

The candidate driver now checks replay mode agreement, nearest rounding, positive represented progress, the declared first boundary for a new replay, consecutive full-step boundaries, and bitwise rank agreement on the latch. LipSource checks the original full-step time and dt and marks its successful commit. The driver checks that the real hydro update reached the latched endpoint. The driver keeps using its pre-existing time advance. Native checkpoint restoration must still validate and supply the first resumed boundary, and the replay transfer path is still being migrated off RPL1. No candidate executable was built.

The candidate writer and reader now use RPL2 binary64 endpoint records. The reader stages direct duration-weighted intersections, and the straddle log uses those staged values. The committed boundary advances to the latched right endpoint. The independent parser can check lane sizes, hashes, record counts, partition continuity, and matching rank clocks from a supplied seal manifest. Native replay restore deliberately fails closed until its versioned prefix and cursor validation is complete. Runtime seal enforcement, committed destination receipt verification, and the registered fixture table remain pending. No candidate executable was built or run.

The candidate now stages an actual receiving-cell density triple and volume, and writes one receipt row per owned ring, including zeros. Replay audit rows retain driver endpoints, physical source time and dt, staged cursor position, and each overlap's original record, ring and destination. Source commit and hydro completion are distinct rows. The independent checker parses committed transactions and compares shares, per-record reconstruction, ring/destination totals and cursor exhaustion. Its destination input still needs to be produced by the independent mask/straddle verifier. A Python smoke check accepted an exact one-ring delivery and rejected an incorrect destination. This is not a solver fixture result. Native replay checkpoints, seal enforcement and the full registered table remain pending.

The independent checker now derives the checkpoint record from the sealed writer partition and checks the exact saved partial position. Its Python smoke passed initial, interior, record-boundary and terminal positions and rejected five corrupt or out-of-span positions. Record 1479 still reproduces the frozen miss and the direct share passes. Native solver restoration and the registered fixture table remain pending.

The independent seal parser now cross-checks each eight-byte input sidecar against its lane header. The Python smoke accepted a matching sidecar and rejected mismatched and short sidecars even when their manifest hashes matched. Record 1479 still reproduces the frozen failure and the direct share passes. This supplies no integrated fixture credit.

Checkpoint staging now writes a 100-byte RPC2 prefix with fixed little-endian mode and ownership, span, committed boundary, next step, cursor or writer record count, 64-bit writer and receipt byte positions, and common-input fingerprint. The pre-existing parcel and budget payload is still native. This prefix is an intermediate format: stream or seal identity and audit validation during restore are pending, and the fail-closed native restore guard remains. No candidate was built or run.

The RPC2 payload now encodes the existing redirect and parcel counts as little-endian u32 and the existing droplet progress, parcel arrays, budgets and redirected totals as binary64. The reader checks the header before decoding the payload, rejects short values and out-of-range counts, and requires EOF after the payload. This serialization change passed git diff --check. Record 1479 still reproduces the frozen receipt miss and passes with direct weighting. Native replay restore and candidate builds remain pending.

The C wire validator can now validate a writer checkpoint prefix to an exact committed boundary while checking the original full-span header. It rejects records beyond that boundary and still requires exact EOF coverage. The complete-lane path calls the same validator at the registered stop. GCC syntax checking with -Wall -Wextra -Werror passed for the header, and record 1479 still reproduces the frozen miss and passes with direct weighting. Prefix identity, audit validation and native restore wiring remain pending. No candidate solver was built or run.

The independent receipt parser now checks physical clock bits, finite overlap triples, owner bounds, and the distinction between an omitted ring and a committed destination with positive volume. The parser smoke accepted two well-formed rows and rejected three malformed destination or component rows. The record-1479 regression still reproduces the frozen miss and passes with direct weighting. Independent geometry generation, runtime seal enforcement and the registered solver tests remain pending.

The current T118 main.c and lip_glue.c translation units passed a combined MPI-configured syntax check using gcc.exe (Rev7, Built by MSYS2 project) 16.2.0 with the frozen T117 MPI include directories, compatibility header, and production preprocessor flags. The command used -fsyntax-only, -O3, -std=c11, -Wno-implicit-function-declaration, -DMSMPI_NO_SAL and -DPARALLEL. No solver binary was produced and this supplies no registered fixture credit.

The staged checkpoint payload also preserves the cumulative covered-source counter as a little-endian u64 with a checked conversion to the solver count type. The MPI translation unit passes syntax checking and the record-1479 arithmetic regression is unchanged. Native restore is still gated.

### H.1 sealed lane loading and native restore integration

The runtime now opens the writer seal at replay.seal and requires its lowercase SHA-256 in LIP_REPLAY_SEAL_SHA256. The RPS2 format is a 32-byte header (`4s I 4s I d d`: magic, version, ns unit, writer rank count, span) followed in writer rank order by 96-byte entries (`Q Q Q Q 32s 32s`: first step, record count, lane length, sidecar length, lane SHA-256, sidecar SHA-256). The independent checker writes this seal exclusively after validating the writer's committed hydro/source clock and reconciling its ring receipts. Each reader validates lane bytes, sidecars, exact clocks and writer ownership, then retains only packets in the reader's owned rings in record order. The existing table fingerprint now covers the global grid, while lane headers bind the cut separately. Windows uses the system SHA-256 implementation. A non-Windows build needs the LIP_REPLAY_OPENSSL backend and libcrypto for replay hashing.

RPC2 restore checks the stored hydro clock, owner range, stream or seal identity, and receipt and straddle audit hashes and lengths before permitting append. A resumed writer revalidates the exact stream prefix through its checkpoint and a resumed reader derives its unique cursor from the sealed endpoints. The new 244-byte header retains the earlier 100-byte fields, then stores the first step, writer SHA-256, receipt SHA-256, straddle byte length and SHA-256, and reader seal SHA-256. An independent nonzero hydro seed requires explicit LIP_REPLAY_SEED=1 together with LIP_REPLAY_START_NS. The driver verifies replay exhaustion again after hydro, and the receipt log uses round-tripping decimal output to avoid the MinGW short %a representation.

The frozen MPI compiler configuration passed syntax checking for LipSource and the driver. Record 1479 reproduced the frozen receipt miss and passed direct duration weighting. A Python seal smoke accepted a completed committed synthetic packet and rejected a receipt mismatch and exclusive-create collision. Candidate solver builds and the registered integrated/native fixtures have not run yet. Nothing was run at 46 ns.

### T118 isolated H.1 build freeze

The isolated candidate loads solver source from commit `9f9153f6353335dca472a987317f759e518b4a86`, tree `c102ef3080810e5b78fcac67f1b9f1b8e52a9342`, on the T117 base. The [H.1-only diff](T118/H1_isolated/H1.diff) has SHA-256 `3281b312fe07ca6047eefacc23946a5cb66bb1d465ca785ddcf41db84dd5b848`. Task Scheduler compiled with the frozen MinGW-W64 GCC 5.1.0 configuration. The [compiler flags and link commands](T118/H1_isolated/compiler_flags.txt) and [build manifest](T118/H1_isolated/build.json) are archived.

| Executable | Compiler task PID | SHA-256 |
|---|---:|---|
| Serial candidate with built-in receipt audit | 70952 | `41df0f7def61becda3a10a7a2abc7d0618d7f4a44b8318bd64b31cce9ac88e2d` |
| MPI candidate with built-in receipt audit | 68540 | `574d56e5f4392bee6e2083bbff1f30cfe617b10ea74a7d0077be93eb40cfde88` |
| Production wire and cursor fixture | 72356 | `355406ee633123b918f2ca7ff12fe4245c754ef98467eee427a039a945da4409` |

No separate solver audit derivative is needed for RPL2 receipts. No isolated solver test has run yet. The 46 ns review hold applies.

### H.1 isolated aligned and shifted clocks

All six standalone cases passed using the production wire and overlap helpers with the exact-rational checker. Each partition was tested at both offsets.

| Writer to reader | Calls (writer / reader) | Overlaps per lane | Largest relative residual |
|---|---:|---:|---:|
| A → A | 5 / 5 | 5 | 0 |
| A → B | 5 / 7 | 10 | 0 |
| B → A | 7 / 5 | 10 | 5.551115123125783e-17 |

Record 1479, ring 11 reproduced the frozen receipt residual of 6.556693830082437e-12. The direct duration-weighted residuals were 5.569947551948778e-17 for mass, 3.57259870109998e-17 for energy and zero for axial impulse. The per-case evidence is in H1_isolated/aligned.json. Integrated solver checks are pending.

### H.1 isolated rounding and end cases

The three standalone cases passed. One step versus ten gave a maximum relative residual of 9.25185853854297e-17. Ten versus one gave zero. The predecessor split gave 8.635067969306774e-17 and retained a positive final share. The archived endpoint reconstruction tiled all 13,994 calls per side with 27,790 intersections in each direction. That check carries no certification of the frozen stream. See H1_isolated/rounding.json.

### H.1 independent negative controls

The independent checker rejected all 20 injected faults. See H1_isolated/negative.jsonl. Production fatal-path and exclusive-create collision tests are still pending.

The frozen H.1 serial binary rejected a pre-existing replay_0.bin in the independent collision fixture. PID 12348 exited 1 with errno 17 (File exists), preserved the sentinel byte for byte and flushed a terminal replay-init audit row. See H1_isolated/exclusive_create_terminal.csv and exclusive_create_outcome.json.

### Short serial sealed-stream smoke

At 0.002 ns, writer PID 72872 and reader PID 47120 exited 0. The independent checker sealed the writer lanes and receipts. The first seal attempt used a different binary64 unit expression in the fixture runner. With the compiled SI conversion expression, seal creation and reader verification passed. The reader and writer dump index and all DBLs matched bitwise. This smoke does not establish the full active G-6C, shifted read or native split gates.

The sealed-reader corruption control added one trailing byte to a copy of the writer lane while keeping the authentic seal. PID 73628 exited 1 and flushed the terminal validate sealed writer header row at the combined length/digest/header check, before source commit. The fixture wrapper initially expected the literal word lane in that row and raised an assertion after the solver had correctly rejected the stream. The solver outcome and exact row are archived.

### Active matched MPI pair

The two-rank writer (MPI PID 43488) and matched reader (MPI PID 4788) exited 0 over the short remap fixture. The initial launch omitted the explicit nonzero start and was rejected at the initial checkpoint. With the declared start taken from remap.txt, the run sealed 65 active packets and matched the dump index and every DBL bitwise. Exact overlap and committed receipt reconciliation passed for both owned lanes, including the empty lane and zero ring receipts. The matched control had no new cover, so the expected open destination is axial index 3. Shifted reads, straddle and retry cases, and native splits remain open.

The shifted active reader (two ranks, MPI PID 46244) exited 0. It consumed all five writer records in two reader calls. The exact checker reconciled 78 active shares on rank 0 and the empty rank-1 lane, with maximum relative component error below 1.34e-16 and zero axial impulse residual. The active straddle and retry cases and native splits remain open.

The two-rank legal-straddle fixture passed from the same remapped start to 42.499792 ns. MPI writer 37712 and reader 40212 exited 0. The writer sealed 52 active packets. The reader redirected three shares at global ring 9 to axial index 4. The independent checker used the reader epoch, table onset and wall mask to verify the first open receiver, the open writer and the strict one-writer-step onset condition for each share. All receipts reconciled with maximum relative error below 1.48e-16. See H1_isolated/legal_straddle.log and legal_straddle_receipts.csv.

The otherwise matched covered-column control had no open receiver. MPI PID 42576 exited 1 as expected, flushed the terminal G-6C row at ring 9, and left no source or hydro commit in either receipt file.

The fifth-cover control committed redirects on four consecutive calls (steps 1–4). MPI PID 44536 exited 1 at step 5, flushed the covered-packet terminal row, and recorded no rejected-call source or hydro commit on either rank. Multiple shares within step 3 counted as one redirected call.

The existing matched MPI fixture also exercises the laser and an evaporating parcel. RPC2 terminal ledgers give bitwise-identical beam, gas absorption, target absorption and escape terms across writer and matched reader. The normalized beam residual was 4.626e-16 in each. The global launch and evaporation inventories agree bitwise across arms and owner copies (1.052833218540726e-14 kg launched, 1.887852763862379e-22 kg evaporated). The forced retry and native split comparisons remain pending.

The isolated MPI forced-retry derivative was built by PID 68032 with the same compiler and flags. The sole source diff adds the fixture validation hook at rank 0, step 0, ring 9. SHA-256 ee1ec5b4fcf8dfa4c2a1ec8e1bf35174491cf955fc0afd2f07b5ec9c36a8b40c. The source diff and build record are archived before the run.

Active MPI forced-retry PID 39928 exited 0 with one injected second-stage rejection. The outer dump clock and both complete receipt files matched the unforced reader bitwise. Packet mass and parcel launch were identical, evaporation matched the gas drop credit exactly in each arm, and both beam residuals were 4.626e-16. The forced run changed the local integration partition relative to the unforced run; evolved DBLs differ, with largest terminal field difference 3.099e-13 relative to the field peak (qrad). This pair does not substitute for the required clean-identical-partition local rollback comparison. See H1_isolated/forced_retry_pair.json.

The isolated local transaction derivative reuses the T116 fixed-partition and fatal-case hooks with the H.1 staged cursor and audit. It exercises both fatal exits through an unchanged-state test hook. Build PID 75508 completed with SHA-256 1e5f940a1a45dca6396f6ca9ccd59c93b4566bf5742f20004ce5c8546b839112. The test diff and runner are frozen before execution. An earlier fixture assembly hit the locale decoder and an intermediate build was superseded before solver launch to instrument both terminal branches.

The identical-partition local transaction checks passed. Clean PID 70660 and retry PID 75316 accepted identical four-step partitions. Committed gas, budgets, clock, replay cursor, parcel state, physical source ledger, and receipt bytes matched bitwise. The largest normalized gross closure residual was 8.297e-28. Nonprogress (75152), exhausted retries (45376), invalid entry (34240), and missing replay interval (46040) each exited 1 with the expected flushed terminal reason, unchanged gas/budget/clock/replay/parcel state, empty receipt files, and no source ledger. See H1_isolated/local_transaction_results.json.

The short active native split cases passed on two ranks. Writer split PIDs 59464/56040 and tied reader PIDs 41072/17560 restored record 2 at step 2. The split inside an active record used PIDs 61116/9520 with uninterrupted control 24060, restoring record 3 at step 2. Each matched its own continuous terminal fields, clocks, owner ledgers, receipt files and RPC2 state bitwise; the resumed writer streams were also identical. The separate registered T117 native-production split repeat remains pending.

The registered short replay-off production native split repeat passed on the frozen H.1 MPI binary. Continuous and split PIDs 75112 and 53588 exited 0 at 45.15 ns. Restarting checkpoint 19, step 15260, preserved terminal evolved fields and every post-restart owner source ledger bitwise, with zero terminal epoch difference. See H1_isolated/production_native.log. The H.1 candidate remains held before the 46 ns requalification work.

### 1221-J isolated owner-ledger checker

The offline checker joins sealed writer packets and independent exact reader shares to both signs of the five owner-ledger components on both arms. It derives the owner ranges from the actual per-rank grid logs, checks within-arm clocks, and verifies active writer and reader destinations against the independent fixture floor. It checks the supplied manifest SHA-256 before and after reading and rechecks the sealed lane and sidecar hashes.

All seven stored comparisons passed, including the matched, shifted, forced-retry, legal straddle and native checkpoint histories. Maximum ledger discrepancy was 1.74148e-16 of gross, with exact closure at zero. The checker rejected a positive but wrong writer destination, a changed owner ledger with receipts held intact, and a modified manifest.

[Checker](T118/check_owner_ledgers.py) and [results](T118/H1_isolated/owner_ledger_1221J.json). The automated floor reconstruction covers the isolated fixtures. A real H parent still needs the registered phase-1 geometry and per-ring onset, streak and reset evidence. No solver changes or new trajectories were used.
