# T106 report

## Workstation load

Snapshot at 2026-12-17 19:18 +08:00, before either T106 build.

| Environment | Sample | Busy CPU equivalents |
|---|---|---|
| Windows host | Windows processor counter reported 91% busy | About 69.2 on the requested 76-core scale. Windows enumerated 64 physical cores and 128 logical processors, so 76 is a reporting denominator. |
| WSL | Two one-second interval samples from vmstat both reported 50% busy | About 32 of 64 visible CPUs |

WSL's four leading CPU consumers were the continuing T103 VOF members: X_L13 (PID 1201), F_L13 (1202), X_L13_mC (6980), and F_L13_mC (6982). Each averaged approximately eight CPU equivalents since launch. They were observed through process statistics.
