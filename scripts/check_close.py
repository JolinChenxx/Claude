"""Read-only 1223-N close adjudication for the qualified Windows builds.

Use --scorer with the untouched 2126881a scripts/score_sync.py, or that of
4b847d22 for the members with the wall temperature jump. JSON goes to stdout. Exit 0 only when every applicable part of the rule passes.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import struct
import sys
from pathlib import Path

import numpy as np


# Verified Windows loopback clients, from gates_G1_G2.md and 1223-F/N.
BUILDS = {
    "8341fb54": "8c00e8738ab4e9b1bfa8bb697fab582ff2f16378b07eda9b7b16979c76eb72e1",
    "661e6a21": "a7d7fdf6a5f01b62dd3386f69142884f767f1d8501458a1681dd358f43d31013",
    "83b49f23": "4d1f83268951398d3507cda2a4cf63033ea3461f98720b847f2249c3cb864227",
}
# Members with the wall jump: solver of 4b847d22, launcher and target server of f7a530dd (src/ and configs/ identical in both).
WALL_BUILDS = {"f7a530dd": "1cbfffe66c55cdd3e7993c2681ea06fce9971baa9243346b293a5d09cdcbd1bf"}
SCORERS = {"1c394905bdae6db1a7ecf9f2cc9a0f9a071efecca229f76f758d795a74a9f3dc": "2126881a",
           "7ae1d2f39108cda47b7cb0940c1368cc3216e6c7247e3880b5bc26ef78e8573b": "4b847d22"}
# MPI options that only place the ranks on cores (rebuilt members S3r, S4r). Any other spelling is refused.
PLACEMENT = ["-affinity_auto", "-affinity_layout", "sequential:p"]
RESET = {
    "[WinError 10054] 远程主机强迫关闭了一个现有的连接。",
    "[WinError 10054] An existing connection was forcibly closed by the remote host",
    "[WinError 10054] An existing connection was forcibly closed by the remote host.",
}
OLD_COLS = ("trans", "pwall", "blocked", "I_surf", "I_top", "knight_kg",
            "pe_kg", "wall_J", "cond_kg", "cond_J", "area")
GAS_TOTALS = {"knight_kg": "gas_knight_kg", "pe_kg": "gas_pe_kg",
              "wall_J": "gas_to_wall_J", "cond_kg": "cond_kg"}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def record(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_scorer(path):
    sys.dont_write_bytecode = True
    require(hashlib.sha256(path.read_bytes()).hexdigest() in SCORERS,
            "unmodified 2126881a or 4b847d22 scorer SHA-256")
    spec = importlib.util.spec_from_file_location("qualified_score_sync", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def identify(out, man, sync, scorer):
    version = man["commit"][:8]
    command = list(man["pluto_command"])
    placed = command[1:4] == PLACEMENT
    if placed:
        del command[1:4]
    wall = man.get("wall_jump_alpha") is not None
    require(wall == hasattr(scorer, "WALL_TABLES"), "scorer of 4b847d22 exactly for members with the wall jump")
    builds = WALL_BUILDS if wall else BUILDS
    exe = Path(command[3])
    require(sys.platform == "win32" and Path(command[0]).name.lower() == "mpiexec.exe"
            and command[1:3] == ["-n", "16"] and command[4:] == ["-dec", "16", "1"]
            and man["procs"] == 16, "qualified Windows 16x1 fresh-start command")
    require(scorer.sha(exe) == man["exe_sha256"] == builds[version],
            "verified Windows loopback executable SHA-256")
    require(man["server_command"][1:3] == ["-m", "lipsim.target.sync_server"],
            "expected loopback server module")
    log = record(out / "server.log")
    require(all(log[k] == sync[k] for k in ("complete", "rows", "rows_total", "ended")),
            "single server ending record agrees with source metadata")
    require(log["ended"] == "client closed" or log["ended"] in RESET,
            "exact registered Windows close reason")
    return {"build": version, "exe_sha256": builds[version], "ended": log["ended"], "rank_placement_options": placed}


def normal_terminal(out, man, scorer):
    run = out / "run"
    require(man["pluto_rc"] == 0, "MPI exit code zero")
    logs = sorted(run.glob("pluto.*.log"))
    require({p.name for p in logs} == {f"pluto.{i}.log" for i in range(16)},
            "exactly 16 rank logs")
    for path in logs:
        log = path.read_text(encoding="utf-8", errors="replace")
        require(log.strip().endswith("> Done") and not
                re.search(r"(?im)^\s*!\s*lip[_ ]sync\b|MPI_ABORT|connection reset|truncated message", log),
                f"{path.name} normal completion without communication failure")
    dump = (run / "dbl.out").read_text().splitlines()[-1].split()
    step = int(dump[3])
    require(float(dump[1]) == man["tstop_ns"] and
            (run / f"data.{int(dump[0]):04d}.dbl").stat().st_size > 0,
            "terminal double-precision field and catalogue")
    restart = (run / f"lip_restart.{step}.txt").read_text().splitlines()[0].split()
    require(restart[0] == "LIPRST1" and float(restart[2]) == man["tstop_ns"],
            "terminal restart sidecar")
    budget = scorer.table(run / "budget.csv")
    require(len(budget.dtype.names) == 37 and budget["t_ns"][0] == 0
            and budget["t_ns"][-1] == man["tstop_ns"]
            and np.all(np.diff(budget["t_ns"]) > 0), "finite 37-field terminal budget")
    return step, float(restart[3]), budget


def wire(out, sync, old, live, scorer):
    source = out / "source"
    cols = OLD_COLS if old else scorer.COLS
    ncol, nr, nf = 188, 24, 10
    n = sync["rows"]
    dt = sync["dt_ns"] * 1e-9
    options = dict(line.split() for line in
                   (out / "run/lip_tables/sync.txt").read_text().splitlines())
    port = record(out / "port.json")
    total = sync["rows_total"] + 1
    flags = int(sync["wall_heat"]) + 2 * int(sync.get("knight_settle", False))
    require(int(options["rows"]) == port["rows"] == total and
            int(options["port"]) == port["port"] and
            math.isclose(float(options["dt_s"]), dt, rel_tol=1e-12) and
            float(options["dt_s"]) == port["dt_s"] and
            int(options["wall_heat"]) + 2 * int(options.get("knight_settle", 0)) == flags and
            int(options.get("crater_table", 0)) == int(not live), "port, interval and switches")
    frames = iter(scorer.journal(source / "sync_journal.bin"))

    def frame(side, size):
        item = next(frames, None)
        require(item is not None and item[0] == side and len(item[1]) == size,
                f"expected {side.decode()} frame of {size + 8} bytes")
        return item[1]

    kind, rows, mask, interval = struct.unpack("<3id", frame(b"C", 20))
    require((kind, rows, mask) == (0, total, flags) and math.isclose(interval, dt, rel_tol=1e-12),
            "HELLO request")
    row_size = 8 * (2 + nf * nr)
    hello = frame(b"S", 24 + 8 * (total + nr) + 16 * nf + row_size)
    require(struct.unpack_from("<4i", hello) == (0, total, nr, nf)
            and math.isfinite(struct.unpack_from("<d", hello, 16)[0]), "HELLO reply")
    axes = np.frombuffer(hello, "<f8", count=total + nr, offset=24)
    names = hello[24 + axes.nbytes:24 + axes.nbytes + 16 * nf]
    expected = ("mdot", "Tv", "rhov", "uv", "Ts", "A", "mdot_pe", "T_pe", "Mpe_cum", "Kpe_cum")
    require(tuple(names[i:i + 16].rstrip(b"\0").decode() for i in range(0, len(names), 16)) == expected
            and np.isfinite(axes).all() and np.isfinite(np.frombuffer(hello, "<f8", offset=len(hello) - row_size)).all(),
            "all expected HELLO fields and finite axes and row zero")
    led = scorer.table(source / "sync_ledger.csv")
    require(len(led) == n + int(live), "ledger row count")
    header = struct.Struct("<4i3d" if old else "<5i3d")
    steps = 0
    end = 0.0
    for k, entry in enumerate(led, 1):
        raw = frame(b"C", header.size + 8 * (1 + len(cols)) * ncol)
        kind, index, nc, count, *rest = header.unpack_from(raw)
        held, clocks = (0, rest) if old else (rest[0], rest[1:])
        final = k > n
        row = min(k, n)
        require((kind, index, nc) == (2 if final else 1, row, ncol),
                f"request type, index and columns at pair {k}")
        values = np.frombuffer(raw, "<f8", offset=header.size).reshape(-1, nc)
        require(np.isfinite(values).all() and np.isfinite(clocks).all()
                and ((count in (0, 1)) if old else (count >= 0 and held in (0, 1))),
                f"finite request and valid count at pair {k}")
        t_row, t_from, t_to = clocks
        require(t_from == end and t_to >= t_from and t_row == axes[row] and
                ((count == 1 or t_to == t_from) if old else (count > 0) == (t_to > t_from)),
                f"contiguous completed gas history at pair {k}")
        require(entry["row"] == row and entry["samples" if old else "steps"] == count and
                (old or entry["held"] == held) and
                np.allclose([entry[x] for x in ("t_row_ns", "t_from_ns", "t_to_ns")],
                            np.array(clocks) * 1e9, rtol=1e-9, atol=1e-13),
                f"ledger clocks and counts at pair {k}")
        transfers = dict(GAS_TOTALS)
        if not old:
            transfers = scorer.TOTALS
        for name, col in transfers.items():
            require(math.isclose(float(values[1 + cols.index(name)].sum()), float(entry[col]),
                                 rel_tol=1e-8, abs_tol=1e-36), f"ledger {col} at pair {k}")
        reply = frame(b"S", 16 if final else 16 + row_size)
        status, index, rr, ff = struct.unpack_from("<4i", reply)
        require((status, index, rr, ff) == (0, row, nr, nf)
                and np.isfinite(np.frombuffer(reply, "<f8", offset=16)).all(),
                f"reply status, index, dimensions and finite data at pair {k}")
        end = t_to
        steps += count
    require(next(frames, None) is None, "exact journal EOF after last reply")
    return led, steps, end * 1e9


def short_g1(out, man, sync, terminal, decoded, scorer):
    archive = Path(man["archive"])
    old = man["commit"].startswith("8341fb54")
    require(man["mode"] == "G1" and man["conduction_fix"] is False and man["tstop_ns"] == 60
            and man["server_rc"] == 1 and sync["complete"] is False
            and not sync.get("final", False) and sync["rows_total"] == 16000
            and sync["dt_ns"] == 0.05 and sync["rows"] in (1200, 1201)
            and not sync["wall_heat"] and not sync.get("knight_settle", False)
            and Path(sync["replay"]).resolve() == (archive / "source/target_source.npz").resolve(),
            "short G1 against 800 ns replay with switches off and no FINAL")
    items = scorer.Items(out.name)
    scorer.gate_folder(items, out, archive, 60, True)
    require(all(x["pass"] is not False or x["item"] == "server ended as expected" for x in items.rows),
            f"independent archive and replay checks: {items.text()}")
    require(next(x["value"] for x in items.rows if x["item"] == "header and archived records") == 121,
            "exactly 121 archived records")
    step, restart, budget = terminal
    ledger, steps, end = decoded
    require(math.isclose(end, restart, rel_tol=1e-12)
            and math.isclose(end, float(budget["t_ns"][-2]), rel_tol=1e-6)
            and (old or steps == step - 1), "unsent clipped step follows last served exchange")
    for name, column in (("gas_to_wall_J", "E_wall"), ("gas_pe_kg", "M_pe"),
                         ("cond_kg", "M_recondensed")):
        require(math.isclose(float(ledger[name].sum()), float(budget[column][-2]), rel_tol=1e-8),
                f"short exchange {name} agrees with penultimate budget")
    return {"advances": sync["rows"], "served_rows": sync["rows"] + 1,
            "last_exchange_ns": end, "terminal_step": step, "archive_records": 121,
            "replay_max_abs_diff": sync["replay_max_abs_diff"]}


def live_close(out, man, sync, terminal, decoded, scorer):
    n = round(man["tstop_ns"] / sync["dt_ns"])
    require(man["mode"] in ("live", "S0", "S1", "S2") and man["server_rc"] == 0
            and sync["complete"] is True and sync["final"] is True and sync["replay"] is None
            and sync["rows"] == sync["rows_total"] == n
            and sync["dt_ns"] * n == man["tstop_ns"], "complete live server and exact advance count")
    require(man["knight_settle"] is True and man["wall_heat"] is False and
            man["conduction_fix"] == (man["mode"] != "S0"), "registered live switches")
    wall = man.get("wall_jump_alpha") is not None
    require(man["commit"][:8] == ("f7a530dd" if wall else "661e6a21" if man["mode"] == "S0" else "83b49f23"),
            "registered live build")
    step, _, budget = terminal
    ledger, steps, end = decoded
    require(steps == step and math.isclose(end, man["tstop_ns"], rel_tol=1e-9),
            "FINAL reconciles all gas steps and terminal time")
    items = scorer.Items(out.name)
    tables = scorer.LIVE_TABLES | (scorer.WALL_TABLES if wall else set())
    ctx = scorer.gas_guard(items, out, man["tstop_ns"], 188, tables)
    scorer.source_guard(items, out, ctx, 24)
    require(all(x["pass"] is not False or x["item"] == "server complete" for x in items.rows),
            f"live gas, source, journal and bins: {items.text()}")
    for name, column in (("gas_to_wall_J", "E_wall"), ("gas_pe_kg", "M_pe"),
                         ("cond_kg", "M_recondensed")):
        require(math.isclose(float(ledger[name].sum()), float(budget[column][-1]), rel_tol=1e-6),
                f"live exchange {name} agrees with terminal budget")
    return {"advances": n, "served_rows": n + 1, "acknowledged_FINAL": 1,
            "terminal_step": step, "last_exchange_ns": end}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("short-g1", "live"))
    parser.add_argument("run", type=Path)
    parser.add_argument("--scorer", required=True, type=Path)
    args = parser.parse_args()
    results = {}
    out = args.run.resolve()
    live = args.mode == "live"
    stage = "1"
    try:
        scorer = load_scorer(args.scorer)
        man = record(out / "run_manifest.json")
        sync = record(out / "source/source_meta.json")["sync"]
        results[stage] = {"pass": True, **identify(out, man, sync, scorer)}
        stage = "2"
        terminal = normal_terminal(out, man, scorer)
        decoded = wire(out, sync, man["commit"].startswith("8341fb54"), live, scorer)
        results[stage] = {"pass": True, "ranks_done": 16, "pluto_rc": 0,
                          "journal_bytes": (out / "source/sync_journal.bin").stat().st_size}
        stage = "4" if live else "3"
        check = live_close if live else short_g1
        results[stage] = {"pass": True, **check(out, man, sync, terminal, decoded, scorer)}
        passed = True
    except (OSError, ValueError, KeyError, IndexError, TypeError, ImportError, struct.error) as error:
        results[stage] = {"pass": False, "reason": str(error)}
        passed = False
    for part in ("1", "2", "3", "4"):
        results.setdefault(part, {"pass": None, "reason": "not applicable" if part == ("3" if live else "4")
                                  else "blocked by preceding failure"})
    print(json.dumps({"run": str(out), "mode": args.mode, "pass": passed, "items": results}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
