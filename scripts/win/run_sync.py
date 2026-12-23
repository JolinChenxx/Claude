"""Launch one step-synchronous PLUTO run, or one of its gates, from an archived run directory (docs/SYNC_COUPLING.md).

    python scripts/win/run_sync.py --mode S1|S2|S0|live|G1|G2|replay|E1a|E1b|E1c|E1replay --archive <it15 dir> --exe <pluto.exe> --out <new dir>
           [--procs 16] [--tstop 800] [--dt-ns 0.05] [--wall-heat] [--knight-settle] [--from <S1 dir>] [--mpiexec <path>]

S1, S2, S0: the registered members (PREREG_v0 SYNC-1): live with knight_settle; 0.05, 0.025 and 0.05 ns; S0 on the build
without the conduction fix.
live: target server + PLUTO, both to --tstop, any build and interval (G3, variants).
G2:   no sync.txt, the archived source and crater tables (table-driven run).
G1:   the server replays the archived feedback; the archived crater.txt sets the geometry.
G1 and G2 must reproduce the archived budget.csv byte for byte: the header and every record before --tstop, then one terminal record.
replay: the source and crater knots recorded by the live run --from, without coupling (criterion 2 of SYNC-1).
E1a, E1b, E1c: energy-consistent target (PREREG E1, docs/E1_WIRE.md), 0.05, 0.025 and 0.0125 ns; --tstop 60 for the gates.
E1replay: --from an E1 run. The gas again from the served packets without a server, and the recorded receipts through the target alone.
E1 members need a build with build_provenance.json that says test_hooks false. They get their own cache folder; all hashes are in the manifest.
A live run passes on its ledgers (scripts/score_sync.py), not on its exit codes. All modes but G1 and G2 record the 0.5 ns gas bins.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
from lipsim import params as P  # noqa: E402
import score_e1  # noqa: E402
import score_sync  # noqa: E402
from build_pluto import conduction_reads  # noqa: E402


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def budget_prefix(run, archive, tstop):
    """The header and every archived record before tstop must be there byte for byte, followed by one terminal record at tstop."""
    a, b = ((d / "budget.csv").read_bytes().splitlines(True) for d in (run, archive))
    time_of = lambda x: float(x.split(b",")[0])  # noqa: E731
    need = 1 + sum(time_of(x) < tstop * (1 - 1e-9) for x in b[1:])  # num
    same = next((k for k in range(min(len(a), need)) if a[k] != b[k]), min(len(a), need))
    end = len(a) == need + 1 and a[-1].endswith(b"\n") and a[-1].count(b",") == a[0].count(b",") and abs(time_of(a[-1]) / tstop - 1) < 1e-6  # num
    whole = need + 1 == len(b)   # the run ends where the archive does: the terminal record must agree too
    return {"records_required": need - 1, "records_present": len(a) - 1, "identical_lines_with_header": same, "last_required_ns": time_of(b[need - 1]),
            "terminal_record_ok": bool(end), "pass": bool(need > 2 and same == need and end and (not whole or a == b))}  # num


def replay_verdict(sync, server_rc, tstop, t_arch):
    """G1: every requested row identical in all fields; the session ends early only because PLUTO stops before the table does."""
    n, short = round(tstop / sync["dt_ns"]), tstop < t_arch
    rows_ok = sync["rows"] in (n, n + 1) if short else sync["rows"] == sync["rows_total"]   # one row of look-ahead
    ended = (not sync["complete"] and server_rc == 1) if short else (sync["complete"] and server_rc == 0)
    ok = rows_ok and ended and sync["ended"] == "client closed" and sync["replay_max_abs_diff"] == 0 and sync["replay_fields_differing"] == 0
    return {**{k: sync[k] for k in ("rows", "rows_total", "ended", "replay_max_abs_diff", "replay_fields_differing")}, "rows_expected": n, "pass": bool(ok)}


def check_build(exe):
    """Which build this is, from the record written at build time; the executable, its source and its object must be the recorded ones."""
    prov = json.loads((exe.parent / "build_provenance.json").read_text())
    if sha(exe) != prov["executable_sha256"] or sha(exe.parent / "parabolic_update.c") != prov["problem_files"]["parabolic_update.c"]:
        raise SystemExit("the executable or parabolic_update.c is not the one in build_provenance.json")
    fixed = "lip_glue.h" in (exe.parent / "parabolic_update.c").read_text(errors="replace")
    obj = exe.parent / "parabolic_update.o"
    if sha(obj) != prov.get("parabolic_update_o_sha256", sha(obj)):
        raise SystemExit("parabolic_update.o is not the one in build_provenance.json")
    reads = prov.get("lip_T_from_prim_read_as") or conduction_reads(obj)
    if reads != ("double" if fixed else "int"):
        raise SystemExit(f"parabolic_update.o reads lip_T_from_prim as {reads}, its source says {'double' if fixed else 'int'}")
    return fixed


def git(*args):
    """The checkout's git: the one installed for the task user on 109C, else the one on the path."""
    own = Path(r"C:\Users\jun\AppData\Local\CodexTaskTools\MinGit-2.56.1\cmd\git.exe")
    try:
        r = subprocess.run([str(own) if own.exists() else "git", "-C", str(REPO), *args], capture_output=True, text=True)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def check_e1_build(exe):
    """An E1 member runs a production build whose sources are the recorded ones; returns the hashes for the manifest."""
    prov = json.loads((exe.parent / "build_provenance.json").read_text())
    if prov.get("test_hooks") is not False or "LIP_TEST_HOOKS" in (exe.parent / "definitions.h").read_text(errors="replace"):
        raise SystemExit("E1 needs a production build: this one has test hooks, or its record does not say")
    # definitions.h and the makefile are completed by the build; what the executable was linked from is recorded per file
    bad = [n for n, h in prov["problem_files"].items() if n.endswith((".c", ".h")) and n != "definitions.h" and sha(exe.parent / n) != h]
    if bad or "lip_e1.c" not in prov["problem_files"]:
        raise SystemExit(f"build sources differ from build_provenance.json: {bad or 'no lip_e1.c'}")
    files = [exe, *(exe.parent / n for n in ("build_provenance.json", "definitions.h", "parabolic_update.o")), Path(__file__)]
    files += [Path(m.__file__) for m in (score_sync, score_e1, score_e1.e1_channels)] + sorted((REPO / "src/lipsim").rglob("*.py")) + [REPO / "data/params/registry.yaml"]
    return {str(f.relative_to(REPO)).replace("\\", "/") if f.is_relative_to(REPO) else f.name: sha(f) for f in map(Path.resolve, files)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["S1", "S2", "S0", "live", "G1", "G2", "replay", *score_e1.DT, "E1replay"], required=True)
    ap.add_argument("--archive", type=Path, required=True, help="archived run directory (pluto.ini, lip_tables/, source/, budget.csv)")
    ap.add_argument("--exe", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--case", type=Path, default=REPO / "configs/cases/v1rsxgpe2_pr_high.yaml")
    ap.add_argument("--procs", type=int, default=16)
    ap.add_argument("--tstop", type=float, default=None, help="ns; default: the archived one")
    ap.add_argument("--dt-ns", type=float, default=None, help="coupling interval, live only (lag study)")
    ap.add_argument("--wall-heat", action="store_true", help="live only: return wall and condensation heat to the target")
    ap.add_argument("--knight-settle", action="store_true", help="live only: settle the Knight mass on the gas transfer (always on in S0, S1, S2)")
    ap.add_argument("--from", dest="source_run", type=Path, help="replay and E1replay only: output directory of the live run")
    ap.add_argument("--unregistered-tables", action="store_true", help="E1, tests only: other eos.bin and opt.bin; the scorer refuses such a run")
    ap.add_argument("--mpiexec", default="C:/Program Files/Microsoft MPI/Bin/mpiexec.exe", help="'' runs a serial executable")
    a = ap.parse_args(argv)
    if a.mode != "live" and (a.dt_ns or a.wall_heat or a.knight_settle):
        ap.error("--dt-ns, --wall-heat and --knight-settle apply to --mode live only")
    if (a.mode in ("replay", "E1replay")) != (a.source_run is not None):
        ap.error("--mode replay or E1replay and --from go together")
    e1 = a.mode in score_e1.DT or a.mode == "E1replay"
    fixed = check_build(a.exe)
    first = json.loads((a.source_run / "run_manifest.json").read_text()) if a.source_run else {}
    want = {"S1": True, "S2": True, "S0": False, "G1": False, "G2": False}.get(a.mode, True if e1 else first.get("conduction_fix", fixed))
    if fixed != want:
        ap.error(f"--mode {a.mode} needs the build {'with' if want else 'without'} the conduction fix")
    name = a.mode
    if a.mode in ("S1", "S2", "S0"):
        a.mode, a.dt_ns, a.knight_settle = "live", {"S2": 0.025}.get(a.mode), True  # num (registered intervals)
    if a.mode in score_e1.DT:
        a.mode, a.dt_ns = "E1", score_e1.DT[a.mode]
    built = check_e1_build(a.exe.resolve()) if e1 else None
    a.out, a.archive, a.exe = a.out.resolve(), a.archive.resolve(), a.exe.resolve()
    ini = (a.archive / "pluto.ini").read_text()
    t_arch = float(re.search(r"(?m)^tstop\s+(\S+)", ini)[1])
    tstop = a.tstop or first.get("tstop_ns", t_arch)
    if first and (tstop != first["tstop_ns"] or sha(a.exe) != first["exe_sha256"] or not first["verdict"]["structure"]["pass"]):
        ap.error("--mode replay needs the executable and the end time of a complete live run")
    if a.mode == "E1replay":
        if first["mode"] not in score_e1.DT:
            ap.error("--mode E1replay --from needs an E1 run")
        a.source_run, a.dt_ns, a.unregistered_tables = a.source_run.resolve(), first["dt_ns"], not first["tables_registered"]
    if tstop > t_arch:
        ap.error("--tstop beyond the archived run")
    meta = json.loads((a.archive / "source/source_meta.json").read_text())
    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    par = lambda k: float(re.search(rf"(?m)^{k}\s+(\S+)", ini)[1])  # noqa: E731
    if meta["case"] != cfg["name"] or abs(par("E_PULSE") / cfg["laser"]["energy"] - 1) > 1e-6 or abs(par("FWHM") / cfg["laser"]["fwhm"] - 1) > 1e-6:
        raise SystemExit(f"case {cfg['name']} does not match the archive ({meta['case']})")
    if sha(a.archive / "lip_tables/target_source.bin") != meta["bin_sha256"]:
        raise SystemExit("archived source table does not match its source_meta.json")

    run, tab = a.out / "run", a.out / "run/lip_tables"
    a.out.mkdir(parents=True)   # refuses an existing directory
    tab.mkdir(parents=True)
    names = ["eos.bin", "opt.bin", "crown.txt"] + (["crater.txt"] if a.mode in ("G1", "G2") else []) + (["target_source.bin"] if a.mode == "G2" else [])
    extra = sorted(f.name for f in (a.archive / "lip_tables").iterdir() if f.name not in (*names, "crater.txt", "target_source.bin"))
    if extra:
        raise SystemExit(f"archived lip_tables holds files this launcher does not know: {extra}")
    man = {"mode": name, "conduction_fix": fixed, "archive": str(a.archive), "case": str(a.case), "tstop_ns": tstop, "procs": a.procs, "dt_ns": a.dt_ns,
           "wall_heat": a.wall_heat, "knight_settle": a.knight_settle, "from": str(a.source_run) if a.source_run else None,
           "registry_matches_archive": meta["registry_sha256"] == P.registry_hash(),   # False also for other line endings
           "exe_sha256": sha(a.exe), "archived_ini_sha256": sha(a.archive / "pluto.ini"),
           "commit": git("rev-parse", "HEAD"), "inputs": {}}
    if e1:
        man |= {"tables_registered": not a.unregistered_tables, "test_hooks": False, "sha256": built, "case_sha256": sha(a.case), "python": sys.version,
                "changed_files": git("status", "--porcelain", "--untracked-files=no").splitlines(), "budget_archive_sha256": sha(a.archive / "budget.csv")}
    for n in names:
        (tab / n).write_bytes((a.archive / "lip_tables" / n).read_bytes())
        man["inputs"][n] = sha(tab / n)
        if man["inputs"][n] != sha(a.archive / "lip_tables" / n):
            raise SystemExit(f"copy of {n} differs")
    for n, f in (("target_source.bin", "source"), ("crater_knots.bin", "source")) if a.mode == "replay" else (("e1_served.bin", "run"),) if e1 and a.source_run else ():
        (tab / n).write_bytes((a.source_run / f / n).read_bytes())
        man["inputs"][n] = sha(tab / n)
    if a.mode in ("live", "replay") or e1:
        (tab / "gasbins.txt").write_text("0.5\n")   # reg: SYNC-1 R1 item 1, ns
    new_ini = (a.archive / "pluto.ini").read_bytes()
    if tstop != t_arch:
        new_ini = re.sub(rb"(?m)^(tstop\s+)\S+", lambda m: m[1] + f"{tstop:g}".encode(), new_ini)
    if e1:   # the archived file holds ten digits; the target takes the same four values from the case in full
        for k, v in score_e1.laser(cfg).items():
            if not abs(par(k) / v - 1) < 1e-9:  # num (ten digits)
                raise SystemExit(f"{k}: archive {par(k)!r}, case {v!r}")
            new_ini, n = re.subn(rb"(?m)^(%s\s+)\S+" % k.encode(), lambda m: m[1] + repr(v).encode(), new_ini)
            if n != 1:
                raise SystemExit(f"archived pluto.ini: {n} entries of {k}")
    (run / "pluto.ini").write_bytes(new_ini)
    man["inputs"]["pluto.ini"] = sha(run / "pluto.ini")

    def save():
        (a.out / "run_manifest.json").write_text(json.dumps(man, indent=1))

    # started by Task Scheduler: no console, no inherited thread settings
    env = {**os.environ, **{k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}}
    if e1:   # nothing shared with other members
        for k in ("PYTHONPYCACHEPREFIX", "NUMBA_CACHE_DIR", "TMP", "TEMP", "TMPDIR"):
            env[k] = str(a.out / "cache" / k.lower())
            Path(env[k]).mkdir(parents=True)
    e1_server = [sys.executable, "-m", "lipsim.target.e1_server", "--tables", str(tab)] + (["--unregistered-tables"] if a.unregistered_tables else [])
    srv = None
    try:
        if a.mode in ("live", "G1", "E1"):
            pf = a.out / "port.json"
            cmd = [sys.executable, "-m", "lipsim.target.sync_server", "--case", str(a.case.resolve()), "--out", str(a.out / "source"), "--port-file", str(pf)]
            if a.mode == "G1":
                npz = a.archive / "source/target_source.npz"
                man["inputs"]["replay_npz"] = sha(npz)
                cmd += ["--replay", str(npz), "--t-end-ns", repr(t_arch)]
            elif e1:
                cmd = [*e1_server, "--case", str(a.case.resolve()), "--out", str(a.out / "source"), "--port-file", str(pf), "--t-end-ns", repr(tstop), "--dt-ns", repr(a.dt_ns)]
            else:
                cmd += ["--t-end-ns", repr(tstop)] + (["--dt-ns", repr(a.dt_ns)] if a.dt_ns else [])
            man["server_command"] = cmd
            srv = subprocess.Popen(cmd, cwd=REPO / "src", env=env, stdin=subprocess.DEVNULL, stdout=open(a.out / "server.log", "w"), stderr=subprocess.STDOUT)
            while not pf.exists():
                if srv.poll() is not None:
                    raise SystemExit(f"target server ended early (rc {srv.returncode}): see server.log")
                time.sleep(0.2)
            keys = json.loads(pf.read_text()) if e1 else {**json.loads(pf.read_text()), "wall_heat": int(a.wall_heat), "knight_settle": int(a.knight_settle), "crater_table": int(a.mode == "G1")}
            switch = "e1.txt" if e1 else "sync.txt"
            (tab / switch).write_text("".join(f"{k} {v!r}\n" for k, v in keys.items()))
            man["inputs"][switch] = keys
        elif e1:
            keys = {**{k: v for k, v in first["inputs"]["e1.txt"].items() if k != "port"}, "replay": 1}
            (tab / "e1.txt").write_text("".join(f"{k} {v!r}\n" for k, v in keys.items()))
            man["inputs"]["e1.txt"] = keys
        cmd = ([a.mpiexec, "-n", str(a.procs), str(a.exe), "-dec", str(a.procs), "1"] if a.mpiexec else [str(a.exe)])
        man["pluto_command"], man["started"] = cmd, time.strftime("%Y-%m-%dT%H:%M:%S")
        save()
        t0 = time.time()
        with open(a.out / "pluto.log", "w") as log:
            man["pluto_rc"] = subprocess.run(cmd, cwd=run, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
        man["pluto_seconds"] = round(time.time() - t0, 1)
        if srv is not None:
            man["server_rc"] = srv.wait(600)   # it writes its outputs after PLUTO disconnects
        if a.mode == "E1replay":
            r = subprocess.run([*e1_server[:5], "--replay", str(a.source_run / "source")], cwd=REPO / "src", env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            man["target_replay_rc"] = r.returncode
            (a.out / "target_replay.json").write_text(r.stdout or json.dumps({"error": r.stderr[-2000:]}))  # num (tail of the traceback)
    finally:
        if srv is not None and srv.poll() is None:
            srv.kill()
            man["server_rc"] = "killed"
        save()
    ok, detail = man["pluto_rc"] == 0, {}
    try:
        if a.mode == "live":
            res = score_sync.ledgers(a.out)
            (a.out / "ledgers.json").write_text(json.dumps(res, indent=1))
            detail = {"structure": res["structure"], "ledgers": res["ledgers"], "pass": res["pass"] and man["server_rc"] == 0}
        elif e1:
            save()   # the scorer reads the manifest
            res = score_e1.cmd_e1(a.out) if a.mode == "E1" else score_e1.cmd_e1_replay(a.out, a.source_run)
            (a.out / "score.json").write_text(json.dumps({"items": res[0].rows, "status": res[2], "detail": res[1]}, indent=1))
            detail = {"gas_exit_code": man["pluto_rc"], "structure": {"pass": bool(res[1].get("complete")) and man["pluto_rc"] == 0}, "failed": [r["item"] for r in res[0].rows if r["pass"] is False], "pass": res[2] == "PASS"}
        elif a.mode == "replay":
            res = score_sync.compare(a.out, a.source_run.resolve())
            (a.out / "score.json").write_text(json.dumps(res, indent=1))
            detail = {"comparison": res["gates"], "pass": res["pass"]}
        else:
            detail = {"budget_vs_archive": budget_prefix(run, a.archive, tstop)}
            detail["pass"] = detail["budget_vs_archive"]["pass"]
            if a.mode == "G1":
                detail["replay"] = replay_verdict(json.loads((a.out / "source/source_meta.json").read_text())["sync"], man["server_rc"], tstop, t_arch)
                detail["pass"] = detail["pass"] and detail["replay"]["pass"]
    except (OSError, KeyError, ValueError, IndexError) as e:   # a verdict that cannot be formed is not a pass
        detail = {"verdict_error": repr(e), "pass": False}
    ok = ok and detail.pop("pass")
    man["verdict"] = detail
    man["pass"] = ok
    save()
    print(json.dumps({k: man.get(k) for k in ("mode", "registry_matches_archive", "pluto_rc", "server_rc", "pluto_seconds", "verdict", "pass")}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
