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

## Lstar

```json
{
  "physical_gates_pass": false,
  "qualified": false,
  "close": {
    "run": "D:\\sim_runs\\PARAM2_1225\\Lstar",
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
        "reason": "live gas, source, journal and bins: PASS  Lstar      solver exit code 0                            0\nPASS  Lstar      end time                                    800            expected 800\nPASS  Lstar      started from zero\nPASS  Lstar      lip_tables complete\nFAIL  Lstar      input hashes = manifest\nPASS  Lstar      crown is zero\nPASS  Lstar      budget from 0 to end time                   800\nPASS  Lstar      droplets.csv agrees with budget            1602\nPASS  Lstar      column axis = pluto.ini                     188\nPASS  Lstar      column count                                188            expected 188\nPASS  Lstar      bin width 0.5 ns                            0.5\nPASS  Lstar      bin count                                  1600            expected 1600\nPASS  Lstar      bin edges exact\nPASS  Lstar      bins fully covered\nPASS  Lstar      bin fields physical\nPASS  Lstar      server exit code 0                            0\nFAIL  Lstar      server complete                                            [WinError 10054] \u8fdc\u7a0b\u4e3b\u673a\u5f3a\u8feb\u5173\u95ed\u4e86\u4e00\u4e2a\u73b0\u6709\u7684\u8fde\u63a5\u3002\nPASS  Lstar      advances                                 128000            expected 128000\nPASS  Lstar      interval and options agree              0.00625\nPASS  Lstar      case                                                       v1rsxgpe2_pr_high\nPASS  Lstar      ring axis = case                             24\nPASS  Lstar      ring count                                   24            expected 24\nPASS  Lstar      time axis\nPASS  Lstar      source fields finite\nPASS  Lstar      row 0 is zero\nPASS  Lstar      target_source.bin = npz\nPASS  Lstar      rings and crater knots agree\nPASS  Lstar      journal: hello\nPASS  Lstar      journal: request order\nPASS  Lstar      journal: columns owned once\nPASS  Lstar      journal: intervals contiguous\nPASS  Lstar      journal: empty intervals carry nothing\nPASS  Lstar      journal: messages physical\nPASS  Lstar      journal: feedback used = feedback sent\nPASS  Lstar      journal: advances and one FINAL          128001\nPASS  Lstar      journal: served rows = source\nPASS  Lstar      journal: steps = sync_ledger.csv          89653\nPASS  Lstar      journal: steps = gas bins                 91252\nPASS  Lstar      journal: time integrals = gas bins    1.63425e-14   < 1e-08\nPASS  Lstar      journal: totals = source_meta.json\nPASS  Lstar      journal: totals = sync_ledger.csv\nPASS  Lstar      ring identity G = P + C + out       4.52155e-17   < 1e-09  largest ring, of the gas transfer\nPASS  Lstar      settlement = G(u) - P(u) - C        4.52155e-17   < 1e-09  largest row and ring\nPASS  Lstar      beyond the last ring               -2.18685e-31\ninfo  Lstar      Knight outstanding, signed kg       1.14812e-22\ninfo  Lstar      Knight outstanding, absolute kg      2.9723e-21\ninfo  Lstar      settlement per area, min/max kg/m2 -1.298e-07/2.663e-07\ninfo  Lstar      settlement sign changes, worst ring          19515"
      },
      "3": {
        "pass": null,
        "reason": "not applicable"
      }
    }
  },
  "ledger_gates": {
    "mass_interface": {
      "value": 8.777296928456614e-11,
      "limit": 0.01,
      "pass": true
    },
    "mass_cu_gas": {
      "value": 1.1248497409353821e-05,
      "limit": 0.01,
      "pass": true
    },
    "energy_target": {
      "value": 8.3858383537234e-12,
      "limit": 0.01,
      "pass": true
    },
    "energy_gas": {
      "value": 7.125744077727238e-06,
      "limit": 0.01,
      "pass": true
    },
    "laser_split": {
      "value": 1.7785775960793286e-11,
      "limit": 0.01,
      "pass": true
    },
    "target_absorption": {
      "value": 0.006166668172157206,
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
      "value": 0.07508237838927166,
      "limit": 0.05,
      "pass": false
    },
    "drop_a0": {
      "value": 0.09690421254411707,
      "limit": 0.05,
      "pass": false
    }
  },
  "droplets_used_rebuilt": {
    "DROP_M": [
      5.4504582014974125e-12,
      5.85969156657715e-12
    ],
    "DROP_A0": [
      4.539518230337442e-06,
      4.979416669777955e-06
    ]
  }
}
```

## T_r2

```json
{
  "qualified": true,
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
      "value": 4.752472711675418e-10,
      "limit": 0.01,
      "pass": true
    },
    "mass_cu_gas": {
      "value": 1.3803164879981378e-06,
      "limit": 0.01,
      "pass": true
    },
    "energy_target": {
      "value": 6.144805698062409e-12,
      "limit": 0.01,
      "pass": true
    },
    "energy_gas": {
      "value": 4.452060267361519e-06,
      "limit": 0.01,
      "pass": true
    },
    "laser_split": {
      "value": 1.5242564877659107e-11,
      "limit": 0.01,
      "pass": true
    },
    "target_absorption": {
      "value": 0.0031155811304156207,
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
      "value": 0.00031167446429228323,
      "limit": 0.05,
      "pass": true
    },
    "drop_a0": {
      "value": 0.0,
      "limit": 0.05,
      "pass": true
    }
  },
  "droplets_used_rebuilt": {
    "DROP_M": [
      5.1713773859758816e-12,
      5.169765599699454e-12
    ],
    "DROP_A0": [
      4.910637212583642e-06,
      4.910637212583642e-06
    ]
  }
}
```

## Lstar_check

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
      "value": 8.777296928456614e-11,
      "limit": 0.01,
      "pass": true
    },
    "mass_cu_gas": {
      "value": 1.1248497409353821e-05,
      "limit": 0.01,
      "pass": true
    },
    "energy_target": {
      "value": 8.3858383537234e-12,
      "limit": 0.01,
      "pass": true
    },
    "energy_gas": {
      "value": 7.125744077727238e-06,
      "limit": 0.01,
      "pass": true
    },
    "laser_split": {
      "value": 1.7785775960793286e-11,
      "limit": 0.01,
      "pass": true
    },
    "target_absorption": {
      "value": 0.006166668172157206,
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
      "value": 0.07508237838927166,
      "limit": 0.05,
      "pass": false
    },
    "drop_a0": {
      "value": 0.09690421254411707,
      "limit": 0.05,
      "pass": false
    }
  },
  "droplets_used_rebuilt": {
    "DROP_M": [
      5.4504582014974125e-12,
      5.85969156657715e-12
    ],
    "DROP_A0": [
      4.539518230337442e-06,
      4.979416669777955e-06
    ]
  }
}
```

## Lstar_r2

```json
{
  "qualified": true,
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
      "value": 1.0968408026884845e-10,
      "limit": 0.01,
      "pass": true
    },
    "mass_cu_gas": {
      "value": 1.1266585549420886e-05,
      "limit": 0.01,
      "pass": true
    },
    "energy_target": {
      "value": 8.290047417231204e-12,
      "limit": 0.01,
      "pass": true
    },
    "energy_gas": {
      "value": 7.084070515320893e-06,
      "limit": 0.01,
      "pass": true
    },
    "laser_split": {
      "value": 2.54079606076067e-12,
      "limit": 0.01,
      "pass": true
    },
    "target_absorption": {
      "value": 0.006163890617493989,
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
      "value": 4.883179508651202e-05,
      "limit": 0.05,
      "pass": true
    },
    "drop_a0": {
      "value": 0.0,
      "limit": 0.05,
      "pass": true
    }
  },
  "droplets_used_rebuilt": {
    "DROP_M": [
      5.85969156657715e-12,
      5.859405427319301e-12
    ],
    "DROP_A0": [
      4.979416669777955e-06,
      4.979416669777955e-06
    ]
  }
}
```
