# 109C storage incident, 2026-12-20 17:04–17:07 +08:00

Both M2-critical L13 workers were alive. Their working directories and open Linux root storage are on C: via the Ubuntu VHDX. D: exhaustion blocked the Windows T117 source audits. The L13 workers have no observed dependency on D: for their current run writes. Windows exports or copies targeting D: remain constrained.

## L13 run evidence

| Worker | PID | State on both checks | Last solver time | Earlier verified time |
|---|---:|---|---:|---:|
| X_L13_mC | 6980 | Rl | 595 ns | 574 ns at about 13:06 |
| F_L13_mC | 6982 | Rl | 325 ns | 316 ns at about 13:06 |

X advanced from 594 to 595 ns during the incident checks. F stayed at its last complete 325 ns row during those checks, while its CPU time increased from 28d 05:39:10 to 28d 05:59:38. F's log advanced 9 ns since the earlier W2 snapshot. Neither worker had an exit to report.

```text
X_L13_mC  595 1265.81 101.531 10.1264 31 0.84375 6.69319 10.6562 1626.08 0.00247521 24.6562
F_L13_mC  325 1231.22 121.156 9.84977 58 1.84375 8.46265 10.4062 1499.76 0.00526792 18.8438
```

Both process working directories are under `/home/linuxuser/runs/T095`. The backing filesystem for `/home/linuxuser/runs` is ext4 `/dev/sdb`, mounted at `/`. The registered Ubuntu-24.04 VHDX is `C:\Users\jun\AppData\Local\Packages\CanonicalGroupLimited.Ubuntu24.04LTS_79rhkp1fndgsc\LocalState\ext4.vhdx`, currently 6,829,375,488 bytes. Host C: free space is the tighter physical limit.

## Volume inventory

| Volume | Filesystem | Total bytes | Free or available bytes |
|---|---|---:|---:|
| C: | NTFS | 499,657,994,240 | 67,070,939,136 |
| D: | NTFS | 4,000,768,323,584 | 6,184,960 |
| EFI, no drive letter | FAT | 314,400,768 | 263,946,240 |
| Ubuntu root /dev/sdb, backed by C: | ext4 | 269,490,393,088 | 249,153,359,872 |

The two Microsoft Reserved partitions have no mounted filesystem. The two installed physical disks are allocated. No other Windows data volume was visible.

## Largest 25 directories on D:

Sizes are decimal GB of accessible logical file lengths. Descendants appear within their ancestor totals, so rows overlap and cannot be added. The scan covered 61,670 directories, skipped reparse points and encountered 18 access errors. Volume allocation can differ from file lengths. Live use is based on process command lines, Task Scheduler, and known run paths. This was not an exhaustive kernel open-handle scan.

| Rank | D: directory | GB | Live use observed | Status |
|---:|---|---:|---|---|
| 1 | sim_runs | 2243.844 | None identified among T117 MPI jobs | Mixed project runs, includes sealed inputs and evidence. Keep as a group. |
| 2 | sim_runs/T117 | 1090.866 | No T117 solver PID live | Mixed frozen evidence, sealed stream, completed and aborted runs. Keep as a group. |
| 3 | sim_runs/T117/amendment_h | 703.915 | No T117 solver PID live | Mixed sealed writer, reader, completed restart and aborted restarts. Keep as a group. |
| 4 | junlin | 680.632 | Unknown, mixed user projects | Ownership and retention require review. |
| 5 | COMSOL | 653.892 | No COMSOL/JVM process identified | Mixed application and temporary data, ownership review required. |
| 6 | COMSOL/Temp | 652.728 | No COMSOL/JVM process identified | Temporary-tree candidate subject to owner confirmation. |
| 7 | junlin/PlasmaOnLIPSS | 388.334 | Unknown | User project and outputs, status unverified. |
| 8 | junlin/PlasmaOnLIPSS/runs | 382.738 | Unknown | Mixed historical runs, individual completion unverified. |
| 9 | sim_runs/T117/gate1_pvte_v2 | 357.653 | No T117 solver PID live | Mixed diagnostic and retained qualification evidence. |
| 10 | sim_runs/T117/gate1_pvte_v2/legacy_control | 352.424 | No, completed diagnostic | Superseded as H control, historical failed diagnostic evidence. Copy candidate. |
| 11 | sim_runs/T117/amendment_h/switch_before | 350.468 | No, exited 0 | Completed qualifying restart evidence. Lower-priority copy candidate if retained paths are resolved. |
| 12 | COMSOL/Temp/csjavabridge65886 | 326.462 | No COMSOL/JVM process identified | Historical Nov 8 temporary tree. Completion and retention unverified. |
| 13 | COMSOL/Temp/csjavabridge14258 | 326.240 | No COMSOL/JVM process identified | Historical Nov 8 temporary tree. Completion and retention unverified. |
| 14 | junlin/PlasmaPlume | 228.243 | Unknown | Mixed user project, status unverified. |
| 15 | sim_runs/psTi | 209.902 | No solver identified | Historical project subtree, individual completion unverified. |
| 16 | backup | 180.241 | Unknown | Backups and installers, retain pending owner review. |
| 17 | sim_runs/T117/amendment_h/switch_after_parallel | 178.522 | No, PID 34452 exited | D:-full aborted diagnostic. Copy candidate. |
| 18 | sim_runs/T117/amendment_h/cut_before_parallel | 172.397 | No, PID 25860 exited | D:-full aborted diagnostic. Copy candidate. |
| 19 | sim_runs/T077 | 145.678 | No solver identified | Historical run set, may be a reference dependency. |
| 20 | sim_runs/psTi/T002 | 122.426 | No solver identified | Historical project outputs, completion unverified. |
| 21 | FHY | 106.527 | Unknown | User project, status unverified. |
| 22 | sim_runs/T078 | 99.805 | No solver identified | Historical run set and referenced common inputs. Retain. |
| 23 | sim_runs/T078/pe2_thin_G0wr_v1x9_r3 | 99.449 | No solver identified | Referenced common-input tree. Retain. |
| 24 | backup/Ansys.2026.R1.Products.Win64-SSQ | 93.070 | No direct use identified | Installer backup, retention requires owner confirmation. |
| 25 | sim_runs/psTi/T003 | 87.135 | No solver identified | Historical project outputs, completion unverified. |

## Copy proposal, pending approval

1. Provide a separate archive volume. C: has only 67.06 GB available and hosts the live WSL VHDX. Neither it nor the other visible volumes can accept a 300 GB migration. Use a new external or network data volume with at least 800 GB free for the preferred set below.
2. Copy the completed, superseded `legacy_control` tree (352.424 GB) first. This alone meets the 300 GB objective **after** separately authorized source retirement. Also copy the two aborted restart trees (178.522 and 172.397 GB), bringing the proposed total to **703.343 GB**. Keep the accepted switch-before tree, sealed writer/reader, frozen binaries and inputs in place.
3. Verify a source/destination manifest with file counts, sizes and SHA-256 hashes. Record the new paths before any approved source retirement. Copying alone releases no space on D:. No copy, move, compression, deletion or relaunch was performed in this survey.

## T117 relaunch audit sizing

Measured bytes include each run's `source_audit`, `source_cell_audit`, `source_ledger`, `floor_audit`, `floor_pair_audit`, and `g_audit` CSVs. The projected size uses measured bytes divided by elapsed solver ns, measured from zero for item 7 and from the actual checkpoint clock for item 9. The aborted rows can include part of the final failed transaction. Logs, fields and extra observer tables are outside these audit totals.

| Job | Start → last epoch (ns) | Audit bytes | Audit GB/ns | Projected audit GB to 46 ns |
|---|---|---:|---:|---:|
| F16 frozen, PID 37892 | 0 → 44.494387 | 3,640,273,788 | 0.08181 | 3.763 |
| F15 frozen, PID 37824 | 0 → 43.864707 | 3,235,336,385 | 0.07376 | 3.393 |
| After-switch, PID 34452 | 17.38506 → 36.719508 | 178,209,742,758 | 9.217 | 263.750 |
| Changed-cut, PID 25860 | 14.91538 → 36.235095 | 172,083,507,820 | 8.072 | 250.902 |

Item 7 needs about 14.313 GB in this audit family for two frozen parents and two observers if they emit the same audit volume. The observers also need full-domain balance output. Item 9 needs about 514.652 GB with the aborted launcher's broad detailed audit scope. Combined projection is **528.964 GB** of audit CSVs. A 20% margin gives roughly **635 GB**, before separately checking field and observer output estimates and other active allocations. These are sizing estimates from observed prefixes, not upper bounds. The dominant item 9 outputs were all-cell source audit and source-cell audit files. Any narrower observation scope needs confirmation against the registered evidence requirements before a launch.

## Read-only compression sample, 17:10–17:23 +08:00

No read-only LZX estimator or zstd executable was found on the workstation tool path. The fallback used gzip level 1 via Python zlib, with the compressed byte stream written only to the NUL device. For each tree the sampler drew 80 independent 64,000,000-byte windows, choosing among files at least that large with probability proportional to file size and then choosing a uniform valid offset. Each window had its own gzip stream. Seeds were 12202026, 12202027 and 12202028 in table order. Every selected window was in a CSV. Files below the sampling cutoff receive zero projected savings.

| Candidate | Distinct sampled files | Input bytes | Gzip output bytes | Output/input | Wall seconds | Proxy space freed (GB) |
|---|---:|---:|---:|---:|---:|---:|
| legacy_control | 29 | 5,120,000,000 | 758,886,550 | 14.822% | 253.72 | 299.263 |
| switch_after_parallel | 33 | 5,120,000,000 | 675,686,744 | 13.197% | 248.21 | 154.107 |
| cut_before_parallel | 30 | 5,120,000,000 | 576,159,659 | 11.253% | 244.84 | 152.151 |
| Total | 92 | 15,360,000,000 | 2,010,732,953 | 13.091% | 746.77 | **605.521** |

The conditional LZX planning estimate is **about 606 GB freed if LZX achieves the sampled gzip ratios** over the 700.319 GB of files eligible for sampling. This is not an observed NTFS allocation change. WOF LZX uses 32 KiB chunks, while the gzip experiment retained its dictionary across each window. Codec differences, per-chunk metadata, cluster allocation, and file-level eligibility can change reclaimed space. The projection exceeds the 300 GB objective, but falls short of the prior 635 GB audit provisioning target before other outputs. D: remained NTFS with 4,096-byte clusters and 5,517,312 bytes free at the end of the sample. [Microsoft WOF compression format](https://learn.microsoft.com/en-us/windows/win32/api/wofapi/ns-wofapi-wof_file_compression_info_v1)

No candidate files were flagged sparse, encrypted, reparse-backed, or NTFS-compressed in the read-only inventory. CSV, DBL, BIN and log extensions are not exclusions by themselves. WOF may leave an incompressible file unchanged when compression saves no space, and later modification can restore the uncompressed allocation. No savings were assigned to already compressed payloads or unsampled small files. Compatibility and allocation on the actual host were not tested. The three trees contain 32, 28 and 25 files larger than 4 GiB, totaling 641.505 GB. Those files dominate the projection, so a separately approved pilot would need to verify representative large files and have enough working space before the full operation. [Microsoft compact command](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/compact) · [Microsoft WOF behavior](https://learn.microsoft.com/en-us/windows/win32/api/wofapi/nf-wofapi-wofsetfiledatalocation)

The gzip/NUL sample processed 20.2–20.9 MB/s. Extrapolating at each tree's measured input rate gives 4.84 h, 2.39 h and 2.28 h, roughly **9.5 h serial** as a planning baseline. Actual in-place LZX time is unmeasured and includes writes and filesystem work that were absent from the sample. For illustration, 10–50 MB/s effective input throughput would take about 19.5–3.9 h on the sampled population. No disk compression, file relocation or deletion was performed. T118 builds and all relaunches remain on hold.
