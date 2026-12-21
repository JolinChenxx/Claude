# 1221-J · T119 shadow stop and T118 isolated review

**T119 stays at step 2 until the corrected independent archive passes. Resume offline checker work now. No H.2-b is needed.** The first miss is in the oracle. Keep the bitwise test, including zero-flow enthalpies. **T118 may contribute its frozen H.1 diff to composition once T119 clears that boundary.** No H.1 solver change required by this review. Complete the checker items below before qualifying the combined build. No H.1-only 46 ns work, combined-run credit or 800 ns release.

## A. T119

I verified the 41 listed [input hashes](T119/shadow/pe_shadow_summary.json) and the Step 3b observer executable SHA-256 `5abe5daddc25d5b74be75c6d0dec063aee5a390a6716c771ac66259578e87fef`. The two cuts put 13–14 versus 13–15 on rank 0. The [old split at 7684 and quotient split at 7687](T119_report.md#shadow-archive-and-admission-verification-stop) stand. Both canonical denominators at 7684 are `3e4ff839853a9d21`.

### First unequal operation

[Knight](../../pluto/lip/lip_physics.c#L41) uses the sonic ratios even when back pressure later selects Mach zero. GCC folded the sonic branch. At `0x4482c5/0x4482cd` the observer loads `rr1/tr1` from `0x475bb0/0x475bb8`. The [Python oracle](T119/shadow/check_pe_shadow.py#L277) evaluates the transcendental functions at runtime. For `m = 3fed363d1848dcbf` I independently summed the erf series at 80 decimal digits and rounded erfc to binary64. The rounded exponential agrees. The following words explain step 7682, I=5 on both layouts.

| Quantity | Archived oracle | Independent reconstruction matching native |
|---|---|---|
| erfc(m) | `3fc92da630c025d1` | `3fc92da630c025d0` |
| sonic rr1 | `3fd3b8a567355909` | `3fd3b8a567355908` |
| exit density | `4074b465bb0b3b29` | `4074b465bb0b3b2a` |
| p / density | `412f4e8b08ab75af` | `412f4e8b08ab75ae` |
| hv | `414af2380670d659` | `414af2380670d658` |

The erfc word is a reconstruction of the fold. The binary directly confirms the ratio. Both paths give `tr1=3fe56966e71a8c17` and identical EOS e and p. A separate native point check confirmed the density and enthalpy. [The final expression](../../pluto/lip/lip_physics.c#L33) uses scalar SSE division and additions at `0x448157–0x448176`. There is no FMA there. Neither changing EOS pow nor dropping an inactive result resolves the underlying sonic discrepancy.

**Active counterexample.** With only the sonic computation corrected, Python next misses at 7682, I=15. Knight flux ends `bd04` versus native `bd05`, and admitted density ends `5e19` versus `5e1a`. The same mapping feeds active admissions. [§1](astra_1221B_final.md#L13) requires bitwise native values. There is no independent reason to exclude zero-flow enthalpy here.

### How to close the stop

1. Keep the failed archive. Freeze a corrected checker, primitive helper, compiler flags, floating environment and hashes. Derive the sonic pair independently as above and verify both compiled constants. Use the frozen MinGW-W64 GCC 5.1.0 math implementations for runtime exp, erfc, sqrt, log10 and pow, including EOS table preprocessing and the PE capacity calculation. Keep the quadrature, interpolation, bisection, branch decisions and packet arithmetic independent of solver code. The observer imports log10 from MSVCRT but links its own pow, exp and erfc. A generic Windows DLL alone is insufficient.
2. Prefer a standalone helper with the native startup environment. My isolated GCC probe read x87 control word `037f`, whereas the Python host read `027f`. Check that environment and nearest rounding explicitly. In a temporary diagnostic using the independently derived sonic pair and native primitives, [the admission loop](T119/shadow/check_pe_shadow.py#L306) returned no mismatch on either archived table, covering 6,678 Knight and 500 PE admitted rows per layout. This tests the repair route on stored inputs. It supplies no replacement archive or changed-path evidence.
3. Regenerate both raw-to-shadow tables, 126 calls and 23,436 terms each. Hash **eos.bin** as well (both copies `9c1d07ff811d3106ed6580ffdac6ccc12f7ef2c119a8f7608a75d8cf4626d1bd`). Independently verify ownership, each eligible and excluded ring, geometry, operator order, clocks and commits. Derive branch presence from inputs before consulting recorded admitted rows. [Lines 323–359](T119/shadow/check_pe_shadow.py#L323) currently condition on their presence. Retain words for old and canonical channel and merged results, first differences, and the two grouping controls. Check all 1,008 observed bottom merges per layout including 7774 and 7796. Keep the later states separate.
4. Distinguish `RN((dmK + dmPE) * V)` at the merged gas ledger from `RN(RN(dmK * V) + RN(dmPE * V))` at a writer. Likewise for energy with each `dm * h` rounded first. [Line 234](T119/shadow/check_pe_shadow.py#L234) only derives the former. Label replay-off predictions separately from observed words. Preserve Cu and VMOM-off zeros. Commit the complete passing archive before H.2 implementation. Stop again on any unexplained word. This repairs verification under the [existing rule](../../docs/PREREG_v0.md#L1712), with no change to its scope.

## B. T118

I verified the [H.1 diff](T118/H1_isolated/H1.diff) hash `3281b312fe07ca60…` against the [freeze](T118_report.md#L56). The [driver](../../pluto/lip/main.c#L193) preserves physical dt and checks the represented advance. [RPL2](../../pluto/lip/lip_replay_wire.h#L142), [direct shares and ties](../../pluto/lip/lip_replay_clock.h#L36), [RPC2](../../pluto/lip/lip_glue.c#L808), [staged fetch](../../pluto/lip/lip_glue.c#L935), the two admission bypasses, first-open carry, rejection vote and source/hydro markers implement the intended §§2–3 path.

The [isolated evidence](T118_report.md#L66) supports the six aligned/shifted variants, rounding and thin-tail tests, both archived tilings, 20 checker negatives, exclusive creation and corrupt-lane rejection. The [clean-partition comparison](T118/H1_isolated/local_transaction_results.json) supplies rollback identity. The forced MPI pair changed partition and proves receipt stability only for that comparison. The [legal straddle](T118/H1_isolated/legal_straddle.py#L73) has an always-open writer and three shares in one redirected call. Fifth-call and no-receiver failures, [tied and partial RPC2 splits](T118/H1_isolated/native_split.log) and the [45.15 ns replay-off split](T118/H1_isolated/production_native.log) have their respective isolated scope.

**Independent ledger verification.** I joined the raw RPL2 rational shares to physical owner rows under `D:/sim_runs/T118/H1` for the active writer/matched reader, shifted reader, forced reader, legal writer/reader and four native-split histories. Across 78 rank-call rows, both signs of mass, Cu, radial and axial momentum and energy agreed to at most **1.742e−16 of gross**, exact at zero. The reader clocks agreed across ranks. This closes the numerical question for those files.

**Required checker work before combined acceptance.** [reconcile_reader and write_verified_seal](T118/replay_exact.py#L304) currently stop at receipt totals. Automate the owner-ledger join above for both arms and require identical within-arm clocks across ranks. Bind owners to the independently supplied grid, verify active writer destinations against the open floor (line 383 accepts any nonnegative index), and reject a wrong positive writer destination or changed ledger with intact receipts. For the real H parent use actual phase-1 histories, individual onset windows, streaks and resets. Bind the external manifest and verify all hashes before and after reading. A synthetic always-open writer and a lane seal alone cannot supply that evidence.

Follow [1221-C §2](astra_1221C_review.md#L38) and [H.2 repeat scope](../../docs/PREREG_v0.md#L1713). Freeze the H.2-only reference and combined candidate on the common T117 base. Repeat the isolated suite and full common-build matrix, then obtain review before any 46 ns campaign.
