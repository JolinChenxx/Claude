# T107 report

Unscored engineering dry runs on 109C. Executor: Codex, 2026-12-17 (UTC+8).

## Windows load audit

At 19:59 +08:00, before launching T107, the Windows processor counter showed 39% busy and WSL vmstat showed 50% busy (32 of 64 visible CPUs). The table ranks busy Windows processes by CPU seconds accumulated across two CIM samples approximately five seconds apart. The idle process accrued 381.328 seconds. The measured interval is consistent with substantial spare logical CPU time despite the earlier T106 counter reading of 91%.

| Process | PID | Lifetime CPU s | Interval CPU s | Command line |
|---|---:|---:|---:|---|
| vmmemWSL | 30824 | 4414101.89 | 178.531 | Not exposed by CIM |
| comsolbatch.exe | 67492 | 5276.06 | 153.672 | Not exposed by CIM |
| System | 4 | 46452.88 | 1.062 | Not exposed by CIM |
| ProcessGovernor.exe | 13180 | 3298.70 | 0.812 | Not exposed by CIM |
| WmiPrvSE.exe | 73852 | 119.06 | 0.594 | Not exposed by CIM |
| ToDesk.exe | 7376 | 3005.78 | 0.438 | Not exposed by CIM |
| MsMpEng.exe | 6700 | 2895.66 | 0.422 | Not exposed by CIM |
| svchost.exe | 14812 | 44.70 | 0.234 | Not exposed by CIM |
| ProcessLasso.exe | 11188 | 2528.98 | 0.188 | Not exposed by CIM |

COMSOL Batch was the dominant native Windows workload. WSL accounted for most of the remaining process CPU. The audit cannot establish which job caused the earlier one-sample 91% reading. No existing workload was stopped or modified.
