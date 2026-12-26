# 109C · PlasmaPlume storage cleanup, 1220-E

**D: gained 1,843.274 GB of free space and now has 2,484.479 GB free.** The cleanup removed 99,581 file names and 635 empty directories. The original in-scope inventory retained 488,980 files, 211.804 GB. The post-scan found every retained file at its inventoried size, no deleted path still present and no unexpected additions outside the cleanup workspace.

The cleanup wrote its staging, manifests, temporary files and logs to D:. C: free space increased by 11.4 MB. No WSL or VHDX access, solver launches or job changes. The last independent D: monitor entry reported both L13 workers live. Their individual Linux PIDs could not be rechecked from Windows without entering WSL.

## Measured capacity

Local time on 2026-12-20, UTC+8. GB means 10⁹ bytes. Volumes use measured free space, file inventories use logical lengths.

| Volume | 20:06:07 used GB | 20:06:07 free GB | 20:24:02 used GB | 20:24:02 free GB | Free change GB |
|---|---:|---:|---:|---:|---:|
| D: | 3,359.563 | 641.205 | 1,516.289 | 2,484.479 | +1,843.274 |
| C: | 433.706 | 65.952 | 433.695 | 65.963 | +0.011 |

D: free bytes went from 641,205,456,896 to 2,484,479,430,656. C: went from 65,951,907,840 to 65,963,311,104. The [17:04 incident survey](109C_storage_1220.md) predates this operation. In particular, COMSOL Temp contained only 561,226 bytes at first inventory. No earlier recovery is attributed to this cleanup.

## What was deleted

| Output category | Logical GB removed |
|---|---:|
| T117 retired legacy-control audits | 352.082 |
| T117 completed before-switch audits | 350.000 |
| T117 two disk-full restarts, audits and rank logs | 350.268 |
| T117 other completed fixture audits | 11.264 |
| Superseded earlier PLUTO rank logs | 387.748 |
| Intermediate DBL and FLT field dumps | 331.257 |
| Superseded VOF field windows | 33.135 |
| Earlier completed source, floor and G audits | 9.766 |
| Completed observer traces | 7.907 |
| Old transmission samples | 5.723 |
| COMSOL temporary files | 0.000517 |
| **Total** | **1,839.151** |

[Directory breakdown](109C_cleanup_1220_dirs.csv) covers all 92 affected directory groups without double counting nested rows. The largest were T117 legacy_control (352.082 GB), switch_before (350.000), switch_after_parallel (178.196), cut_before_parallel (172.072) and T077 (142.555). The four T117 directories still contain inputs, smaller records or fields. Use clean output paths for relaunches. No failed run receives qualification credit.

The sum of deleted file lengths was 1,839,150,939,802 bytes. It counts both links to 250 old T061 dumps. Counting each released dump once gives 1,837,811,739,802 bytes. NTFS allocation, metadata, the cleanup workspace and concurrent volume activity can make this differ from the measured free-space gain.

## What remains

| Retained category, mutually exclusive | Logical GB |
|---|---:|
| T078, including the complete r3 it15 reference and common-input tree | 99.805 |
| Other inputs, tables, drives, archives and unclassified common files | 51.842 |
| T117 H writer, matched reader, observers and X/F qualification parents | 12.373 |
| Other T117 evidence, terminal fields and inputs | 14.880 |
| Tools, environments and builds | 14.086 |
| Working repositories within the inventory | 2.926 |
| Other it15 archive fields | 5.198 |
| Terminal fields outside the above groups | 4.176 |
| Restart ancestry and seeds | 3.032 |
| Summaries, smaller logs and other records | 3.481 |
| Protected T061 alias and COMSOL log | 0.0054 |
| **Total** | **211.804** |

This comprises 194.791 GB of in-scope sim_runs, 17.012 GB of pre-existing sim_tools and 44,412 bytes of COMSOL Temp. The new audit workspace adds about 0.186 GB. Other projects and the main Git checkout are outside these figures.

- Preserved all T078 files, common wall and material tables, G-4, optics, transport, melt histories, drive and rendering inputs. No build or environment tree was pruned. T117 MPI and serial executable SHA-256 values matched `freeze.json` and [the frozen record](../S-v1a_gates/T117_report.md#L3). All 32 sealed H files matched length and SHA-256. Selected ring-11 audit and ledger inputs remain present. The [original failure](../S-v1a_gates/astra_1220C_review.md) remains documented.
- Rechecked X dumps 33–36, T109 X parent 33, T109 F 17, T112 F 25, T116 F 17/25 and H writer 6/7. The highest indexed dump of each retained series was protected. One T061 alias of a retained terminal dump remains. Its removal would free no data blocks.
- Windows denied deletion of `D:/COMSOL/Temp/install_vcredist_x64.exe.html` (44,412 bytes) and the empty `hsperfdata_admin` directory. Their parent remains. No permission or ownership changes were made.

## Excluded, measured only

| Path | Logical GB |
|---|---:|
| D:/junlin | 680.632 |
| D:/sim_runs/psTi | 209.902 |
| D:/backup | 180.241 |
| D:/FHY | 106.527 |

Within D:/junlin, the principal subtrees are PlasmaOnLIPSS (388.334 GB), PlasmaPlume (228.243), PlasmaPlumeHighInfluence (45.320), 铜羽流仿真_工作站工作汇总_20261106 (15.507), Codex-Windows11-x64-26.1029.7803.0 (1.052) and PlasmaPlume-psTi (0.778). These sizes are included in the parent. None was a deletion target.

## Safeguards and audit trail

The first manifest was written before any deletion. All tool shells set TEMP, TMP and TMPDIR on D:. The cleaner checked Windows process names and available command lines, executable paths and working directories. Other accounts and protected processes restrict visibility. Each target directory had a handle check. Each file required exclusive access, the original resolved path, attributes, size and modification time, with deletion by that same handle. Reparse points and repositories were excluded. No running COMSOL/JVM or PLUTO process was detected during the deletion passes.

The first scan during deletion flagged the reviewer's own PowerShell command containing the paths. Those entries were skipped. After that PID exited, a new manifest selected only skipped entries for a fresh guarded pass. A final manifest allowed T061 hard links only when both names were disposable and the file identity and link counts matched. The cleaner processed largest files first within each pass.

Local evidence in `D:/sim_tools/cleanup_1220/` includes `inventory.csv`, `manifest_1220.csv` (SHA-256 prefix `e881ec584da15b94`), `deletions.csv`, `manifest_1220_retry.csv`, `retry.csv`, `manifest_1220_linkpairs.csv`, `pairs.csv`, `process_checks.jsonl`, `by_directory.csv` and `totals.json`. The last file records full hashes. The Git summary omits raw per-file lists.

The [earlier PID check](109C_storage_1220.md#L5) identified X_L13_mC 6980 and F_L13_mC 6982. The 20:02:18 entry on `codex-status` at `f0b46c3f` reported both live at 610 and 335 ns respectively. Windows still showed the same vmmemWSL and three wslhost processes after deletion. This host-level check cannot certify guest PIDs. No interaction with the guest was attempted.
