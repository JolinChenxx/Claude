# PARAM-2 status

Control passed with the full 800 ns protocol: 1602 journal records, 800 ledger rows and 12 budget rows through 5.438423 ns matched S4r.

## T

```json
{
  "physical_gates_pass": false,
  "qualified": false,
  "close": {
    "run": "D:\\sim_runs\\PARAM2_1225\\T",
    "mode": "live",
    "pass": false,
    "items": {
      "1": {
        "pass": true,
        "build": "83b49f23",
        "exe_sha256": "4d1f83268951398d3507cda2a4cf63033ea3461f98720b847f2249c3cb864227",
        "ended": "[WinError 10054] \u8fdc\u7a0b\u4e3b\u673a\u5f3a\u8feb\u5173\u95ed\u4e86\u4e00\u4e2a\u73b0\u6709\u7684\u8fde\u63a5\u3002",
        "rank_placement_options": true
      },
      "2": {
        "pass": true,
        "ranks_done": 16,
        "pluto_rc": 0,
        "journal_bytes": 2955031508
      },
      "4": {
        "pass": false,
        "reason": "live gas, source, journal and bins: PASS  T          solver exit code 0                            0\nPASS  T          end time                                    800            expected 800\nPASS  T          started from zero\nPASS  T          lip_tables complete\nFAIL  T          input hashes = manifest\nPASS  T          crown is zero\nPASS  T          budget from 0 to end time                   800\nPASS  T          droplets.csv agrees with budget            1602\nPASS  T          column axis = pluto.ini                     188\nPASS  T          column count                                188            expected 188\nPASS  T          bin width 0.5 ns                            0.5\nPASS  T          bin count                                  1600            expected 1600\nPASS  T          bin edges exact\nPASS  T          bins fully covered\nPASS  T          bin fields physical\nPASS  T          server exit code 0                            0\nFAIL  T          server complete                                            [WinError 10054] \u8fdc\u7a0b\u4e3b\u673a\u5f3a\u8feb\u5173\u95ed\u4e86\u4e00\u4e2a\u73b0\u6709\u7684\u8fde\u63a5\u3002\nPASS  T          advances                                 128000            expected 128000\nPASS  T          interval and options agree              0.00625\nPASS  T          case                                                       v1rsxgpe2_pr_high\nPASS  T          ring axis = case                             24\nPASS  T          ring count                                   24            expected 24\nPASS  T          time axis\nPASS  T          source fields finite\nPASS  T          row 0 is zero\nPASS  T          target_source.bin = npz\nPASS  T          rings and crater knots agree\nPASS  T          journal: hello\nPASS  T          journal: request order\nPASS  T          journal: columns owned once\nPASS  T          journal: intervals contiguous\nPASS  T          journal: empty intervals carry nothing\nPASS  T          journal: messages physical\nPASS  T          journal: feedback used = feedback sent\nPASS  T          journal: advances and one FINAL          128001\nPASS  T          journal: served rows = source\nPASS  T          journal: steps = sync_ledger.csv          93454\nPASS  T          journal: steps = gas bins                 95053\nPASS  T          journal: time integrals = gas bins     1.5774e-14   < 1e-08\nPASS  T          journal: totals = source_meta.json\nPASS  T          journal: totals = sync_ledger.csv\nPASS  T          ring identity G = P + C + out       2.91268e-17   < 1e-09  largest ring, of the gas transfer\nPASS  T          settlement = G(u) - P(u) - C        2.91268e-17   < 1e-09  largest row and ring\nPASS  T          beyond the last ring               -8.19904e-32\ninfo  T          Knight outstanding, signed kg        1.3059e-20\ninfo  T          Knight outstanding, absolute kg     2.45225e-20\ninfo  T          settlement per area, min/max kg/m2 -1.237e-07/2.592e-07\ninfo  T          settlement sign changes, worst ring          25580"
      },
      "3": {
        "pass": null,
        "reason": "not applicable"
      }
    }
  },
  "ledger_gates": {
    "mass_interface": {
      "value": 6.540505941375171e-09,
      "limit": 0.01,
      "pass": true
    },
    "mass_cu_gas": {
      "value": 1.3802022333305551e-06,
      "limit": 0.01,
      "pass": true
    },
    "energy_target": {
      "value": 6.20148909338992e-12,
      "limit": 0.01,
      "pass": true
    },
    "energy_gas": {
      "value": 4.5034731892386695e-06,
      "limit": 0.01,
      "pass": true
    },
    "laser_split": {
      "value": 1.5242560430367702e-11,
      "limit": 0.01,
      "pass": true
    },
    "target_absorption": {
      "value": 0.003113066576950067,
      "limit": 0.05,
      "pass": true
    },
    "pe_mass_unplaced": {
      "value": 0.0,
      "limit": 0.01,
      "pass": true
    },
    "pe_ekin_unplaced": {
      "value": 0.0,
      "limit": 0.01,
      "pass": true
    },
    "drop_m": {
      "value": 0.051203184246942514,
      "limit": 0.05,
      "pass": false
    },
    "drop_a0": {
      "value": 0.08175294456711844,
      "limit": 0.05,
      "pass": false
    }
  },
  "droplets_used_rebuilt": {
    "DROP_M": [
      5.4504582014974125e-12,
      5.1713773859758816e-12
    ],
    "DROP_A0": [
      4.539518230337442e-06,
      4.910637212583642e-06
    ]
  }
}
```

## T_check

```json
{
  "qualified": false,
  "physical_gates_pass": true,
  "close": {
    "pass": true,
    "stages": {
      "1": true,
      "2": true,
      "4": true,
      "3": null
    },
    "ended": "[WinError 10054] \u8fdc\u7a0b\u4e3b\u673a\u5f3a\u8feb\u5173\u95ed\u4e86\u4e00\u4e2a\u73b0\u6709\u7684\u8fde\u63a5\u3002",
    "last_exchange_ns": 800.0000000000002,
    "errors": []
  },
  "ledger_gates": {
    "mass_interface": {
      "value": 6.540505941375171e-09,
      "limit": 0.01,
      "pass": true
    },
    "mass_cu_gas": {
      "value": 1.3802022333305551e-06,
      "limit": 0.01,
      "pass": true
    },
    "energy_target": {
      "value": 6.20148909338992e-12,
      "limit": 0.01,
      "pass": true
    },
    "energy_gas": {
      "value": 4.5034731892386695e-06,
      "limit": 0.01,
      "pass": true
    },
    "laser_split": {
      "value": 1.5242560430367702e-11,
      "limit": 0.01,
      "pass": true
    },
    "target_absorption": {
      "value": 0.003113066576950067,
      "limit": 0.05,
      "pass": true
    },
    "pe_mass_unplaced": {
      "value": 0.0,
      "limit": 0.01,
      "pass": true
    },
    "pe_ekin_unplaced": {
      "value": 0.0,
      "limit": 0.01,
      "pass": true
    },
    "drop_m": {
      "value": 0.051203184246942514,
      "limit": 0.05,
      "pass": false
    },
    "drop_a0": {
      "value": 0.08175294456711844,
      "limit": 0.05,
      "pass": false
    }
  },
  "droplets_used_rebuilt": {
    "DROP_M": [
      5.4504582014974125e-12,
      5.1713773859758816e-12
    ],
    "DROP_A0": [
      4.539518230337442e-06,
      4.910637212583642e-06
    ]
  }
}
```
