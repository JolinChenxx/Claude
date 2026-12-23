**PASS on “expected client close alone” for G1_661_TDM51 and G1_8341_TDM51. No rebuild or rerun for this item.** Preserve both raw FAILs, manifests and ended strings. This adjudicates the transport ending only. All other conditions of 1223-F stand. I fixed the rule without opening any G3 results.

# 1223-N | Windows close adjudication

## Reproduction on DESKTOP-109C162

I compiled minimal loopback Winsock clients with the gate compiler (ANSYS MinGW-5.1.0, gcc tdm64-1 5.1.0, -O3 -std=c11 -lws2_32). The unmodified 661e6a21 `src/lipsim/target/sync_server.py:192–249` served a stub session. Each client read the entire 112-byte HELLO reply before the following action. Five of five repeats per case gave the indicated result.

| Client action | Client rc | Server text |
|---|---:|---|
| Return with socket open | 0 | `[WinError 10054] 远程主机强迫关闭了一个现有的连接。` |
| closesocket then return, with or without WSACleanup | 0 | `client closed` |
| Terminate own process five bytes into the next header or five bytes into its payload | 37 | Same WinError 10054 |
| Orderly close at either partial position | 0 | `truncated message` |

Every test journal was the same length, 150 bytes, ending with HELLO's reply. Only complete requests are logged, and replies are logged **before** sendall. Neither EOF text nor a clean journal tail proves delivery. The gate client leaves the socket open. It reads synchronously, checks status, dimensions, index and all row data, and propagates errors to every rank before proceeding (`pluto/lip/lip_sync_io.c:49–60,78–145`, `lip_sync.c:18–42,110–117,143–172`, 661). A failed read, partial next request or failed FINAL acknowledgement cannot lead through that path to normal solver completion.

## Independent G1 checks

I decoded both `D:/sim_runs/SYNC_1223/G1_{661,8341}_TDM51/source/sync_journal.bin` files with their respective layouts. Each has 1,202 alternating request/reply pairs including HELLO, 1,201 sequential advances and no FINAL. Every frame has exact length, magic and index, all responses have status zero, all numeric row payloads are finite. All 10 fields × 24 rings × 1,202 rows including zero and the axes match archived it15 exactly. The saved source agrees.

| Build | Last request bytes | Last reply bytes | Exact journal EOF, bytes |
|---|---:|---:|---:|
| 661e6a21 | 21,108 | 1,960 | 27,847,044 |
| 8341fb54 | 18,096 | 1,960 | 24,229,632 |

Both end at row 1201 (60.05 ns look-ahead), with 188 columns covering feedback from 59.9495376741 to 59.9988871465 ns. No cut or trailing record. Each ledger matches all request indices, clocks, step/hold or sample fields and gas transfer sums at printed precision. Wall heat, PE and condensation totals agree with the **penultimate** budget, e.g. 16.2499898787 versus 16.249989879 µJ wall heat. 661 reports 46 steps in the last request and 29,856 overall. 8341's samples flag is Boolean. The last request precedes the clipped step (`lip_restart.29857.txt`), then dump 24 records step 29,857 at 60 ns. No 800 ns FINAL was due.

Both executables match their manifests. In each case all 16 rank logs end in Done without sync error, the MPI launcher returned 0 (`pluto_rc`, no separate per-rank exit codes recorded), and the replay server returned 1, incomplete as required. Each budget has the identical archived header and 121 data records plus exactly one finite 37-field terminal record at 60 ns. Both raw score files fail only the ending item.

## Prospective rule for both protocols

Apply the same conjunction to orderly EOF and the Windows reset equivalent. Interpret only the **ending** predicate at `2126881a:scripts/score_sync.py:373,749` and its launcher counterpart. Keep the original evidence and report the adjudication separately.

1. Verified Windows loopback client with the tested blocking, fail-on-error exchange and process-exit socket behaviour. Server log and metadata agree on the sole reason, exactly `client closed` or the native `[WinError 10054]` code with localised system text. Reject truncation, timeout, kill, protocol/model error, other exceptions or ambiguous evidence. No substring search through logs.
2. Correct version, inputs and switches. Exact HELLO and alternating, complete, ordered, finite, successful frames through the required last reply, no extra bytes. Reconcile journal, served source, ledger, row/step history, endpoint and independent budget. Require MPI rc 0, all ranks normally finished, no communication failure, complete terminal output after the final blocking receive. The server journal alone never suffices.
3. **Short G1 only.** 60 ns against the 800 ns replay server, rc 1, incomplete, no FINAL, 1,200 advances with at most one look-ahead. Require the exact archive and terminal checks above. Reconcile the unsent clipped tail separately.
4. **Live G3, S0/S1/S2.** Server rc 0, complete=true, final=true, replay null. Require exactly N=tstop/Δt advances, N+1 served rows and exactly one type-2 FINAL at N through tstop with its own ledger entry and successful 24-byte acknowledgement, no tail. Reconcile all steps including FINAL, bins and terminal gas state. A reset cannot excuse any missing acknowledgement, nonzero live exit or failed numerical gate.

If completion cannot be demonstrated, hold that member and rerun with explicit orderly teardown and receive-phase/byte-count logging. A generic relaxation to accept resets is unsafe.
