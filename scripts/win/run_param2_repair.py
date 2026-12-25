"""Recover PARAM-2 qualification and run the registered droplet retries."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import run_param2 as base

DROP_T = {"DROP_M": 5.1713773859758816e-12, "DROP_A0": 4.910637212583642e-06}
OUT = base.STATUS.parent
RETRY_ENV = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONUNBUFFERED": "1",
}
CORE_KEYS = ("pluto.ini", "eos.bin", "opt.bin", "crown.txt")


def record(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def marked_copy(original):
    import _winapi

    check = original.with_name(original.name + "_check")
    check.mkdir()
    for name in ("run", "source"):
        _winapi.CreateJunction(str(original / name), str(check / name))
    for name in ("port.json", "server.log"):
        os.link(original / name, check / name)
    manifest = record(original / "run_manifest.json")
    manifest["inputs"] = {
        key: sha(original / "run" / (key if key == "pluto.ini" else f"lip_tables/{key}"))
        for key in CORE_KEYS
    }
    manifest["marked_copy"] = {
        "original": str(original),
        "reason": "Supply the scorer's required basename keys for the unchanged inputs.",
    }
    write(check / "run_manifest.json", manifest)
    return check


def close_check(run):
    result = subprocess.run(
        [sys.executable, str(base.REPO / "scripts/check_close.py"), "live", str(run),
         "--scorer", str(base.SCORER)], capture_output=True, text=True, encoding="utf-8",
    )
    print(result.stdout, result.stderr, flush=True)
    close = json.loads(result.stdout)
    write(run / "close_check.json", close)
    return close


def qualify(run, close):
    import score_sync

    manifest = record(run / "run_manifest.json")
    if not close["pass"] or manifest["pluto_rc"] != 0 or manifest["server_rc"] != 0:
        return {"qualified": False, "physical_gates_pass": False, "close": summarize_close(close)}, None
    ledger = score_sync.ledgers(run)
    write(run / "ledgers.json", ledger)
    gates = ledger["ledgers"]
    drops = {key: pair[1] for key, pair in ledger["report"]["drop_used_rebuilt"].items()}
    physical = ledger["structure"]["pass"] and all(
        gate["pass"] for key, gate in gates.items() if key not in ("drop_m", "drop_a0")
    )
    miss = any(not gates[key]["value"] < 0.05 for key in ("drop_m", "drop_a0"))
    return {"qualified": physical and not miss, "physical_gates_pass": physical,
            "close": summarize_close(close), "ledger_gates": gates,
            "droplets_used_rebuilt": ledger["report"]["drop_used_rebuilt"]}, drops if physical and miss else None


def summarize_close(close):
    items = close["items"]
    return {
        "pass": close["pass"],
        "stages": {name: item["pass"] for name, item in items.items()},
        "ended": items["1"].get("ended"),
        "last_exchange_ns": items["4"].get("last_exchange_ns"),
        "errors": [item["reason"] for item in items.values() if item["pass"] is False],
    }


def git(*args):
    return subprocess.run(["git", *args], cwd=base.REPO).returncode == 0


def push_retry(attempts=12):
    for index in range(attempts):
        if git("pull", "--rebase", "origin", "ws") and git("push", "origin", "ws"):
            return
        if index < attempts - 1:
            time.sleep(300)
    print("Push failed; local commits retained for the next publication", flush=True)


def commit(paths, label):
    paths = [str(path) for path in paths]
    if not git("add", "--", *paths):
        raise RuntimeError("git add failed")
    if not git("commit", "-m", f"[codex] PARAM-2: {label}", "--", *paths):
        raise RuntimeError("git commit failed")


def try_publish(paths, label):
    try:
        commit(paths, label)
    except Exception as error:
        print(f"{label}: commit failed: {error}", flush=True)
    try:
        push_retry(attempts=1)
    except Exception as error:
        print(f"{label}: publication failed: {error}", flush=True)


def publish(label, report):
    run = base.ROOT / label.removesuffix("_check")
    paths = [base.STATUS]
    budget = run / "run/budget.csv"
    if budget.exists():
        dest = OUT / run.name / "budget.csv"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(budget, dest)
        paths.append(dest)
    with base.STATUS.open("a", encoding="utf-8") as stream:
        stream.write(f"\n## {label}\n\n```json\n{json.dumps(report, indent=2)}\n```\n")
    try_publish(paths, f"{label} status and budget")


def wait_original_chain():
    import psutil

    while True:
        state = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-Command",
             "(Get-ScheduledTask -TaskName PARAM2_1225 -ErrorAction Stop).State.ToString()"],
            text=True,
        ).strip()
        if state != "Running":
            original = record(base.ROOT / "Lstar/run_manifest.json")
            if not any(psutil.pid_exists(original[key]) for key in ("mpiexec_pid", "server_pid")):
                return
        time.sleep(30)


def retry(original, drops):
    import _winapi

    base.wait_capacity()
    out = original.with_name(original.name + "_r2")
    run = out / "run"
    tables = run / "lip_tables"
    tables.mkdir(parents=True)
    manifest = record(original / "run_manifest.json")
    manifest["overrides"] = record(original / "run_manifest.json")["overrides"]
    for name in ("eos.bin", "opt.bin", "crown.txt", "gasbins.txt"):
        shutil.copyfile(original / "run/lip_tables" / name, tables / name)

    source_ini = (original / "run/pluto.ini").read_bytes()
    def rewrite(match):
        return match[1] + repr(drops[match[2].decode()]).encode()

    pattern = rb"(?m)^((DROP_M|DROP_A0)[ \t]+)\S+"
    changed, count = re.subn(pattern, rewrite, source_ini)
    old = re.findall(pattern, source_ini)
    if count != 2 or {key.decode() for _, key in old} != set(drops):
        raise ValueError("Expected exactly one entry for each of DROP_M and DROP_A0")
    if source_ini == changed or re.sub(pattern, rb"\1", source_ini) != re.sub(pattern, rb"\1", changed):
        raise ValueError("Unexpected pluto.ini change")
    (run / "pluto.ini").write_bytes(changed)
    env = dict(os.environ, **RETRY_ENV, LIPSIM_OVERRIDES=json.dumps(manifest["overrides"]),
               PYTHONPATH=str(base.TREE / "src"), TMP=str(out), TEMP=str(out))
    server_command = manifest["server_command"]
    for key, value in (("--out", out / "source"), ("--port-file", out / "port.json")):
        server_command[server_command.index(key) + 1] = str(value)
    for key in ("pluto_rc", "server_rc", "pluto_seconds"):
        manifest.pop(key, None)
    manifest.update(
        inputs={key: sha(run / (key if key == "pluto.ini" else f"lip_tables/{key}"))
                for key in (*CORE_KEYS, "gasbins.txt")},
        rebuilt_droplets=drops, environment=RETRY_ENV,
        started=base.datetime.now().isoformat(),
    )
    manifest["full_input_hashes"] = {
        str(path): sha(path) for path in
        (Path(manifest["pluto_command"][6]), Path(manifest["case"]),
         base.TREE / "data/params/registry.yaml", run / "pluto.ini", *tables.iterdir())
    }
    mp = out / "run_manifest.json"
    write(mp, manifest)
    with (out / "server.log").open("wb") as log:
        server = subprocess.Popen(server_command, cwd=base.TREE / "src", env=env,
                                  stdout=log, stderr=subprocess.STDOUT,
                                  creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    try:
        for _ in range(600):
            if server.poll() is not None:
                raise RuntimeError(f"server exited early rc={server.returncode}")
            if (out / "port.json").exists():
                break
            time.sleep(0.2)
        else:
            raise TimeoutError("server did not write its port")
        sync = record(out / "port.json")
        sync.update(wall_heat=0, knight_settle=1, crater_table=0)
        (tables / "sync.txt").write_text("".join(f"{key} {value!r}\n" for key, value in sync.items()))
        manifest["inputs"]["sync.txt"] = sync
        manifest["full_input_hashes"][str(tables / "sync.txt")] = sha(tables / "sync.txt")
        write(mp, manifest)
        started = time.monotonic()
        with (out / "pluto.log").open("wb") as log:
            mpi = subprocess.Popen(manifest["pluto_command"], cwd=run, env=env,
                                   stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        manifest.update(mpiexec_pid=mpi.pid, server_pid=server.pid)
        write(mp, manifest)
        print(f"{out.name}: MPI={mpi.pid} server={server.pid}", flush=True)
        manifest["pluto_rc"] = mpi.wait()
        manifest["pluto_seconds"] = time.monotonic() - started
        manifest["server_rc"] = server.wait(timeout=10800)
    finally:
        if server.poll() is None:
            server.kill()
            server.wait()
        write(mp, manifest)
    return out


def export(run, label):
    from unittest.mock import patch
    import post_member

    dest = OUT / label
    dest.mkdir(parents=True, exist_ok=True)
    post_member.call([base.SCORER, "member", run, "--out", dest / "score.json"], ok=(0, 1))
    shutil.copyfile(run / "close_check.json", dest / "close_check.json")
    post_member.FAILED.clear()
    class ExportPaths:
        def __truediv__(self, name):
            if name == "S2/frames_b_sa.npz":
                return base.REPO / "results/SYNC_1223" / name
            return OUT / name

    with patch.object(post_member, "OUT", ExportPaths()), patch.object(
        post_member, "push", lambda *_: None,
    ):
        post_member.images(run, label, 8)
    files = [path for path in dest.iterdir() if path.is_file()]
    try_publish(files, f"{label} qualified exports")
    if post_member.FAILED:
        raise RuntimeError(f"Export steps failed: {post_member.FAILED}")


def run_retry(label, drops):
    name = label + "_r2"
    try:
        run = retry(base.ROOT / label, drops)
        report, _ = qualify(run, close_check(run))
    except Exception as error:
        report = {"qualified": False, "error": str(error)}
    publish(name, report)
    if report["qualified"]:
        try:
            export(run, name)
        except Exception as error:
            publish(name, {"qualified": True, "export_error": str(error)})


def chain():
    t = base.ROOT / "T"
    checked = t.with_name("T_check")
    close = record(checked / "close_check.json") if checked.exists() else close_check(marked_copy(t))
    report, rebuilt = qualify(checked, close)
    if "## T_check" not in base.STATUS.read_text(encoding="utf-8").splitlines():
        publish("T_check", report)
    if not close["pass"] or rebuilt != DROP_T:
        raise RuntimeError(f"T close or registered droplet values failed: {rebuilt}")
    print("Queued T_r2 behind original PARAM2_1225 chain", flush=True)
    wait_original_chain()
    run_retry("T", DROP_T)
    label = "Lstar"
    try:
        check = marked_copy(base.ROOT / label)
        report, drops = qualify(check, close_check(check))
    except Exception as error:
        report, drops = {"qualified": False, "error": str(error)}, None
    publish(label + "_check", report)
    if drops is not None:
        run_retry(label, drops)
    elif report["qualified"]:
        try:
            export(check, label)
        except Exception as error:
            publish(label + "_check", {"qualified": True, "export_error": str(error)})
    try:
        push_retry()
    except Exception as error:
        print(f"Final publication failed: {error}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "chain"))
    args = parser.parse_args()
    for key in list(os.environ):
        if key.startswith("GIT_CONFIG_"):
            del os.environ[key]
    sys.path[:0] = [str(base.TREE / "src"), str(base.TREE / "scripts")]
    if args.mode == "check":
        checked = marked_copy(base.ROOT / "T")
        return 0 if close_check(checked)["pass"] else 1
    chain()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
