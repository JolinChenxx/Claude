# T119 H.2 verification

## H.2-a item 9 checker

The checker validates the restored seed separately, including the parent phase-2 row immediately before phase 0, the restart phase-0/phase-1 sequence, and the seed DBL hash. It compares the evolved epoch rows in file order against the frozen analysis schedule. The incremental ledger baseline is each arm's seed phase-1 row. The checker preserves intermediate DBL hashes and requires terminal DBL identity.

The JSON plan pins parent_epochs_sha256, parent_dbl_index_sha256, seed_sha256, seed_dump, seed_step, seed_epoch_hex, switch_step, switch_frames, switch_side, terminal_step and later_analysis_steps. Prepare and freeze it before the registered comparison. The last analysis step is the terminal step. Invoke check_item9.py with parent directory, restart directory and plan JSON.

The six negative controls passed, including a missing analysis row shared by both inputs. As a read-only diagnostic regression, the historical after-switch arm matched 13,868 rows with zero ledger differences and identical terminal bytes. The historical changed-cut arm still rejected step 7861, phase 1, timestamp column 1 (0x1.2a89abab80867p+5 vs 0x1.2a89abab80868p+5). No H.2 trajectory or restart qualification was run.

## Shadow archive and admission verification stop

On both gated Step 3b traces, the independent checker verified the 126 source-call clocks, all 23,436 paired PE ring terms against the frozen table and geometry, all recorded local running sums, both frozen MPI outputs, the target numerator and the normalized quotients. It uses a rational sum rounded to binary64 at each addition for the canonical fold. The first different old denominator is 7684 (3e4ff839853a9d20 vs 3e4ff839853a9d21); the canonical word is 3e4ff839853a9d21 for both. The first different quotient is 7687. There are 27 different old sums and 17 different old quotients. The cap never binds in the captured window, and the two layouts have no launched parcels there. The captured Knight and PE density operands reproduce the observed bottom packet merges. The tables preserve each layout independently.

Independent admission stops at step 7682, ring 5, on both layouts. The oracle and frozen trace agree on zero admitted Knight mass and flux. The independent Knight enthalpy word is 414af2380670d659 and the native word is 414af2380670d658. This is a one-ULP reconstruction mismatch shared by both layouts, not an observed layout difference. The library/transcendental contribution to the mismatch is unverified. The checker deliberately exits 1 after archiving the PE table and first mismatch. No independent combined-packet pass is claimed past that point.

The [summary](T119/shadow/pe_shadow_summary.json) includes raw input hashes. The compressed per-call tables contain old and serial words and captured operands. Reproduce with check_pe_shadow.py, passing the gated Step 3b raw directory and an output directory. T119 is stopped at the shadow review boundary. No H.2 solver diff, build or trajectory was started.

### 1221-J corrected offline oracle

Both frozen layouts pass 126 calls and 23,436 terms each. The independent grid and phase-1 wall reconstruction matches all owners and eligible and excluded rings. Each layout passes 6,678 Knight admissions, 500 PE admissions and 1,008 bottom merges, including zero-flow enthalpies. The rank clocks, observed operator order and commits match. The failed archive remains in shadow/.

The standalone GCC 5.1.0 helper was built with -O3 -std=c11 -fno-builtin. GCC executable SHA-256 is e94eeb97ebb8e04cfc3c0aabceeb373be1bdbd2f356f01ddce9fb25032a59fa2. Its startup x87 control word was 037f, MXCSR was 00001f80, and rounding was FE_TONEAREST. The independently derived sonic rr1 and tr1 words 3fd3b8a567355908 and 3fe56966e71a8c17 match the two frozen executable constants. Both EOS hashes match the 1221-J value. The summary includes source, executable and input hashes. The two rounding forms are stored separately, with the writer result labeled as a replay-off prediction.

The corrected checker, native helper source, both compressed tables and first-difference checks are in [shadow_1221J](T119/shadow_1221J/pe_shadow_summary.json). The frozen grouping still splits at 7684 and the quotient at 7687. The canonical reductions and quotients agree across all 126 equal operand sets. No H.2 implementation or solver run was started.

### H.2 step 3 build evidence

The staged derivatives use the frozen T117 source and frozen H.1 source on D:. The H.2 slots are explicit eligibility bytes and binary64 payloads. The MPI exchange gathers bytes into radial-key order and folds each physical term once. PE, multirow release, both parcel-weight lanes and accepted evaporation use the same assembly. Knight and reporting-only reductions retain their existing paths. The H.2-only passive observer accumulates the writer-order extensive packet at its source sites and records committed owner rows with replay off.

All five compilation jobs exited successfully via Task Scheduler. Their PIDs were 70088 (reference serial), 48192 (reference MPI), 66404 (passive reference MPI), 40840 (combined serial) and 20220 (combined MPI). The [manifest](T119/H2/build.json) records source-file checksums, aggregate source-manifest hashes, binary SHA-256 and compiler and makefile hashes. The separate patches under that directory capture the H.2 change on each base and the optional passive observation. These are build artifacts pending physical qualification. T120 takes priority over the heavy tests. No dump-14 discrimination, late-source solver fixture, combined H.1 solver suite, item 9 restart, 46 ns or 800 ns comparison was launched.

The isolated slot arithmetic fixture passed serial, 16×1, 15×1, reversed owner order on both layouts, and all three splits through the four-ring support. It reproduced the frozen subtotal difference and the canonical word 3e4ff839853a9d21. The missing, duplicate and out-of-range ownership, duplicate term, nonfinite term and inconsistent metadata controls all rejected. The first fixture compile needed the existing Windows MPI compatibility header before mpi.h. The production binaries were already built with it. [Fixture evidence](T119/H2/light_results.json). This check does not cover the integrated source gates, which are deferred behind T120.

### Step 4 resumed on the combined build

Rechecked all five staged binary SHA-256 values against the step 3 build manifest. The fresh combined H.1 active two-rank pair passed with 65 active packets, a verified seal and byte-identical writer/reader DBLs. Writer MPI PID 46660, reader MPI PID 65368. The native write/read split check was then queued against the fresh combined writer. The remaining integrated arithmetic and late-source cases, dump-14 discrimination and other H.1 checks are pending.

### Pause checkpoint

The combined native split check completed before the pause. Writer, tied reader and partial-interval reader restarts all passed, with byte identity against their fresh combined continuous arms. MPI PIDs 41504, 74564, 50576, 64568, 70560, 64384 and 32712 all exited 0. No T119 work is in flight. Resume at the remaining Step 4 integrated arithmetic, late-source, dump-14 and H.1 isolated checks after the user lifts the pause. Keep the first-miss stop and the 46 ns and 800 ns holds.

### T123 combined H.1 checks

The reverse shifted reader passed on both ranks. The combined legal straddle passed with three redirected shares at ring 9 (writer MPI 12984, reader 70048). The no-receiver control rejected with the expected terminal G-6C audit (MPI 77796). The short production native split passed on MPI 38872 and 41700 at 45.15 ns. Checkpoint 19, step 15260 preserved terminal fields and post-restart owner ledgers bitwise, with zero epoch difference. The remaining H.1 and H.2 Step 4 gates are still open.

The fifth-cover negative control rejected at step 5 with the expected terminal audit (MPI 74820). Fresh replay-off active v1r smoke on H.2-only and combined builds matched across serial, 16×1 and 15×1 in all five saved DBLs and index rows. The registered forced retry preserved receipts and dump clocks even though it changed the local partition. The separate identical-partition transaction fixture passed both positive cases and all four terminal controls on a combined derivative. Derivative diffs, build hashes, PIDs and checkers are included under T119/H2. The integrated fold observer and dump-14 check remain in progress.

The combined serial H.1 writer used exclusive creation (collision PID 67900). The fresh sealed writer and reader, PIDs 13688 and 17820, matched native fields and the dump index. A corrupted sealed lane was rejected by PID 29084 before source commit. The read-only fold observer verified global-key slot records and each RN64 addition against the independent checker on serial, 16×1 and 15×1 for v1j, v1q, v1r and covered v1r. The v1r observer also matched its uninstrumented fields. These fixtures exercise all four integrated sum sites. Full late-source edge-case coverage and dump-14 qualification remain open.

All four uninstrumented dump-14 cases matched on the exact phase-1 gate columns through step 7870 (combined MPI 77928 and 34148, reference MPI 40444 and 72116). The combined observed pair (MPI 37984 and 39260) matched its uninstrumented phase clocks and matched across cuts on the globally keyed physical comparison. The observer recorded all 270 cells in the former winning column over 189 calls and reproduced the offline PE words at 7684. The first checker version compared conservative face scratch copies across rank ownership. That diagnostic is preserved as checker_scratch_mismatch.json. The corrected offline comparison uses reconstructed primitives, flags, face pressure and flux, and checks owned U and synchronized halo primitives on their own records. No solver was rerun to repair the checker. The reference observer wrapper initially checked for terminal evidence too early; it did not launch any solver. Its retry waits for the evidence and is running both cuts.
