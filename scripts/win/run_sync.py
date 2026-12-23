"""Launch one step-synchronous PLUTO run, or one of its gates, from an archived run directory (docs/SYNC_COUPLING.md).

    python scripts/win/run_sync.py --mode S1|S2|S0|live|G1|G2 --archive <it15 dir> --exe <pluto.exe> --out <new dir>
           [--procs 16] [--tstop 800] [--dt-ns 0.05] [--wall-heat] [--mpiexec <path>]

S1, S2, S0: the registered members (PREREG_v0 SYNC-1): live, 0.05, 0.025 and 0.05 ns; S0 on the build without the conduction fix.
live: target server + PLUTO, both to --tstop, any build and interval (G3, variants).
G2:   no sync.txt, the archived source and crater tables (table-driven run).
G1:   the server replays the archived feedback; the archived crater.txt sets the geometry.
G1 and G2 must reproduce the archived budget.csv byte for byte (all lines but the last, whose step is cut at --tstop).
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
from lipsim import params as P  # noqa: E402


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def budget_prefix(run, archive):
    """Every line before the last one of run/budget.csv against the archive."""
    a, b = ((d / "budget.csv").read_bytes().splitlines(True) for d in (run, archive))
    n = len(a) - 1
    same = next((k for k in range(min(n, len(b))) if a[k] != b[k]), min(n, len(b)))
    return {"lines_compared": n, "identical_lines": same, "pass": n > 1 and same == n}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["S1", "S2", "S0", "live", "G1", "G2"], required=True)
    ap.add_argument("--archive", type=Path, required=True, help="archived run directory (pluto.ini, lip_tables/, source/, budget.csv)")
    ap.add_argument("--exe", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--case", type=Path, default=REPO / "configs/cases/v1rsxgpe2_pr_high.yaml")
    ap.add_argument("--procs", type=int, default=16)
    ap.add_argument("--tstop", type=float, default=None, help="ns; default: the archived one")
    ap.add_argument("--dt-ns", type=float, default=None, help="coupling interval, live only (lag study)")
    ap.add_argument("--wall-heat", action="store_true", help="live only: return wall and condensation heat to the target")
    ap.add_argument("--mpiexec", default="C:/Program Files/Microsoft MPI/Bin/mpiexec.exe", help="'' runs a serial executable")
    a = ap.parse_args(argv)
    if a.mode != "live" and (a.dt_ns or a.wall_heat):
        ap.error("--dt-ns and --wall-heat apply to --mode live only")
    # the build is read from the source next to the executable (build_pluto.py copies it there)
    fixed = "lip_glue.h" in (a.exe.parent / "parabolic_update.c").read_text(errors="replace")
    want = {"S1": True, "S2": True, "S0": False, "G1": False, "G2": False}.get(a.mode, fixed)
    if fixed != want:
        ap.error(f"--mode {a.mode} needs the build {'with' if want else 'without'} the conduction fix")
    name = a.mode
    if a.mode in ("S1", "S2", "S0"):
        a.mode, a.dt_ns = "live", {"S2": 0.025}.get(a.mode)  # num (registered intervals)
    a.out, a.archive, a.exe = a.out.resolve(), a.archive.resolve(), a.exe.resolve()
    ini = (a.archive / "pluto.ini").read_text()
    t_arch = float(re.search(r"(?m)^tstop\s+(\S+)", ini)[1])
    tstop = a.tstop or t_arch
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
    names = ["eos.bin", "opt.bin", "crown.txt"] + (["crater.txt"] if a.mode != "live" else []) + (["target_source.bin"] if a.mode == "G2" else [])
    extra = sorted(f.name for f in (a.archive / "lip_tables").iterdir() if f.name not in (*names, "crater.txt", "target_source.bin"))
    if extra:
        raise SystemExit(f"archived lip_tables holds files this launcher does not know: {extra}")
    man = {"mode": name, "conduction_fix": fixed, "archive": str(a.archive), "case": str(a.case), "tstop_ns": tstop, "procs": a.procs, "dt_ns": a.dt_ns,
           "wall_heat": a.wall_heat, "registry_matches_archive": meta["registry_sha256"] == P.registry_hash(),   # False also for other line endings
           "exe_sha256": sha(a.exe), "archived_ini_sha256": sha(a.archive / "pluto.ini"),
           "commit": subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(), "inputs": {}}
    for n in names:
        (tab / n).write_bytes((a.archive / "lip_tables" / n).read_bytes())
        man["inputs"][n] = sha(tab / n)
        if man["inputs"][n] != sha(a.archive / "lip_tables" / n):
            raise SystemExit(f"copy of {n} differs")
    new_ini = (a.archive / "pluto.ini").read_bytes()
    if tstop != t_arch:
        new_ini = re.sub(rb"(?m)^(tstop\s+)\S+", lambda m: m[1] + f"{tstop:g}".encode(), new_ini)
    (run / "pluto.ini").write_bytes(new_ini)
    man["inputs"]["pluto.ini"] = sha(run / "pluto.ini")

    def save():
        (a.out / "run_manifest.json").write_text(json.dumps(man, indent=1))

    # started by Task Scheduler: no console, no inherited thread settings
    env = {**os.environ, **{k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}}
    srv = None
    try:
        if a.mode != "G2":
            pf = a.out / "port.json"
            cmd = [sys.executable, "-m", "lipsim.target.sync_server", "--case", str(a.case.resolve()), "--out", str(a.out / "source"), "--port-file", str(pf)]
            if a.mode == "G1":
                npz = a.archive / "source/target_source.npz"
                man["inputs"]["replay_npz"] = sha(npz)
                cmd += ["--replay", str(npz), "--t-end-ns", repr(t_arch)]
            else:
                cmd += ["--t-end-ns", repr(tstop)] + (["--dt-ns", repr(a.dt_ns)] if a.dt_ns else [])
            man["server_command"] = cmd
            srv = subprocess.Popen(cmd, cwd=REPO / "src", env=env, stdin=subprocess.DEVNULL, stdout=open(a.out / "server.log", "w"), stderr=subprocess.STDOUT)
            while not pf.exists():
                if srv.poll() is not None:
                    raise SystemExit(f"target server ended early (rc {srv.returncode}): see server.log")
                time.sleep(0.2)
            keys = {**json.loads(pf.read_text()), "wall_heat": int(a.wall_heat), "crater_table": int(a.mode == "G1")}
            (tab / "sync.txt").write_text("".join(f"{k} {v!r}\n" for k, v in keys.items()))
            man["inputs"]["sync.txt"] = keys
        cmd = ([a.mpiexec, "-n", str(a.procs), str(a.exe), "-dec", str(a.procs), "1"] if a.mpiexec else [str(a.exe)])
        man["pluto_command"], man["started"] = cmd, time.strftime("%Y-%m-%dT%H:%M:%S")
        save()
        t0 = time.time()
        with open(a.out / "pluto.log", "w") as log:
            man["pluto_rc"] = subprocess.run(cmd, cwd=run, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
        man["pluto_seconds"] = round(time.time() - t0, 1)
        if srv is not None:
            man["server_rc"] = srv.wait(600)   # it writes its outputs after PLUTO disconnects
    finally:
        if srv is not None and srv.poll() is None:
            srv.kill()
            man["server_rc"] = "killed"
        save()
    ok = man["pluto_rc"] == 0
    if a.mode == "live":
        ok = ok and man["server_rc"] == 0
    elif ok:
        man["budget_vs_archive"] = budget_prefix(run, a.archive)
        ok = man["budget_vs_archive"]["pass"]
        if a.mode == "G1":   # a run shorter than the archive ends the session early: server_rc 1 is expected then
            man["replay_max_abs_diff"] = json.loads((a.out / "source/source_meta.json").read_text())["sync"]["replay_max_abs_diff"]
    man["pass"] = ok
    save()
    print(json.dumps({k: man.get(k) for k in ("mode", "registry_matches_archive", "pluto_rc", "server_rc", "pluto_seconds", "budget_vs_archive", "replay_max_abs_diff", "pass")}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
