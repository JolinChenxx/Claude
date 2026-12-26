"""Launch the PARAM-2 live coupling using the archived S4r configuration."""

import argparse
from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import sys
from unittest.mock import patch
import subprocess
import time

ROOT = Path(r"D:\sim_runs\PARAM2_1225")
REF = Path(r"D:\sim_runs\SYNC_1223\S4r_retry2_TDM51")
TREE = Path(r"D:\sim_tools\sync_fix_83_src")
TASKKILL = Path(os.environ["SystemRoot"]) / "System32/taskkill.exe"


def launch(out, overrides, drops=None):
    manifest = json.loads((REF / "run_manifest.json").read_text())
    run = out / "run"
    tables = run / "lip_tables"
    tables.mkdir(parents=True)
    shutil.copyfile(REF / "run/pluto.ini", run / "pluto.ini")
    for name in ("eos.bin", "opt.bin", "crown.txt", "gasbins.txt"):
        shutil.copyfile(REF / "run/lip_tables" / name, tables / name)

    if drops:
        import re

        ini = run / "pluto.ini"
        contents = ini.read_bytes()
        for key, value in drops.items():
            contents, count = re.subn(
                rb"(?m)^(" + key.encode() + rb"\s+)\S+",
                lambda match: match[1] + repr(value).encode(), contents,
            )
            if count != 1:
                raise ValueError(f"Expected one {key} entry")
        ini.write_bytes(contents)

    env = dict(os.environ)
    env.pop("LIPSIM_OVERRIDES", None)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1",
               PYTHONPATH=str(TREE / "src"), OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
               TMP=str(out), TEMP=str(out))
    if overrides:
        env["LIPSIM_OVERRIDES"] = json.dumps(overrides)
    server_command = manifest["server_command"]
    server_command[server_command.index("--out") + 1] = str(out / "source")
    port_file = out / "port.json"
    server_command[server_command.index("--port-file") + 1] = str(port_file)
    with (out / "server.log").open("wb") as log:
        server = subprocess.Popen(
            server_command, cwd=TREE / "src", env=env, stdout=log,
            stderr=subprocess.STDOUT, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS,
        )
    try:
        for _ in range(600):
            if server.poll() is not None:
                raise RuntimeError(f"Target server exited with rc {server.returncode}")
            if port_file.exists():
                break
            time.sleep(0.2)
        else:
            raise TimeoutError("Target server did not publish its port")
        sync = json.loads(port_file.read_text())
        sync.update(wall_heat=0, knight_settle=1, crater_table=0)
        (tables / "sync.txt").write_text("".join(f"{key} {value!r}\n" for key, value in sync.items()))
        with (out / "pluto.log").open("wb") as log:
            mpi = subprocess.Popen(
                manifest["pluto_command"], cwd=run, env=env, stdout=log,
                stderr=subprocess.STDOUT, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS,
            )
    except BaseException:
        server.kill()
        server.wait()
        raise
    inputs = [Path(manifest["pluto_command"][6]), Path(manifest["case"]),
              TREE / "data/params/registry.yaml", run / "pluto.ini", *tables.iterdir()]
    manifest.update(
        server_command=server_command, overrides=overrides,
        registry_matches_archive=not overrides,
        started=datetime.now().isoformat(), mpiexec_pid=mpi.pid, server_pid=server.pid,
        inputs={str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in inputs},
    )
    for key in ("pass", "verdict", "pluto_rc", "server_rc", "pluto_seconds"):
        manifest.pop(key, None)
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"{out.name} mpiexec={mpi.pid} target={server.pid}", flush=True)
    return mpi, server


def complete_lines(path):
    return [line for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b"\n")]


def prefix(path, count):
    with path.open("rb") as stream:
        for index in range(1, count + 1):
            header = stream.read(5)
            if len(header) != 5:
                raise ValueError(f"{path}: missing complete header at record {index}")
            payload = stream.read(struct.unpack_from("<I", header, 1)[0])
            if len(payload) != struct.unpack_from("<I", header, 1)[0]:
                raise ValueError(f"{path}: truncated record {index}")
            yield header + payload


def compare(reference, actual, label):
    for index, (left, right) in enumerate(zip(reference, actual, strict=True), 1):
        if left != right:
            offset = next((i for i, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))
            raise ValueError(
                f"{label} item {index}, byte {offset}: "
                f"archived={left[offset:offset+24]!r}, control={right[offset:offset+24]!r}"
            )


def control():
    out = ROOT / "control"
    mpi, server = launch(out, {})
    budget_path = Path("run/budget.csv")
    endpoint = b"5.438423e+000"
    try:
        until = time.monotonic() + 600
        while time.monotonic() < until:
            path = out / budget_path
            if path.exists() and any(row.startswith(endpoint + b",") for row in complete_lines(path)):
                break
            if mpi.poll() is not None or server.poll() is not None:
                raise RuntimeError("Control process exited before the budget endpoint")
            time.sleep(0.2)
        else:
            raise TimeoutError("Control did not reach its budget endpoint")
    finally:
        if mpi.poll() is None:
            subprocess.run([str(TASKKILL), "/PID", str(mpi.pid), "/T", "/F"], check=True)
        if server.poll() is None:
            server.kill()
        mpi.wait()
        server.wait()

    ledger = Path("source/sync_ledger.csv")
    journal = Path("source/sync_journal.bin")
    ref_rows = complete_lines(REF / ledger)
    count = sum(float(line.split(b",")[1]) <= 5 for line in ref_rows[1:])
    budget_count = next(i for i, row in enumerate(complete_lines(REF / budget_path), 1)
                        if row.startswith(endpoint + b","))
    records = 2 * (count + 1)
    compare(prefix(REF / journal, records), prefix(out / journal, records), "journal")
    compare(ref_rows[:count + 1], complete_lines(out / ledger)[:count + 1], "ledger")
    compare(complete_lines(REF / budget_path)[:budget_count],
            complete_lines(out / budget_path)[:budget_count], "budget")
    print(f"PASS: {records} journal records, {count} ledger rows and {budget_count - 1} budget rows")



SCORER = Path(r"D:\sim_tools\SYNC_1223_score_2126881a\scripts\score_sync.py")
REPO = Path(__file__).resolve().parents[2]
DEADLINE = datetime(2026, 12, 28, 10)
ATTEMPT_MARGIN = timedelta(hours=8)
STATUS = REPO / "results/PARAM2_1225/STATUS.md"


def overrides_and_models():
    import yaml
    from lipsim import params
    from lipsim.target.sync_server import Session
    from replay_target_param import CASES

    resistivity = params.get("cu_resistivity")
    low_resistivity = {**resistivity, "rho_e": [*resistivity["rho_e"][:-2], 18.90e-8, 24.03e-8]}
    cases = {"T": CASES["P3"], "Lstar": {"cu_A1064_RT": 0.015, "cu_resistivity": low_resistivity}}
    manifest = json.loads((REF / "run_manifest.json").read_text())
    case_text = Path(manifest["case"]).read_text(encoding="utf-8")
    for label, overrides in cases.items():
        with patch.dict(os.environ, {"LIPSIM_OVERRIDES": json.dumps(overrides)}):
            cfg = params.resolve(yaml.safe_load(case_text))
            model = Session(cfg, 0.00625e-9, 800e-9).s.mat
            values = {
                "registry_sha256": params.registry_hash(),
                "cp_solid": [model.Tcp.tolist(), model.cps.tolist()],
                "cp_liquid": model.cp_l,
                "A_RT": model.A_RT,
                "resistivity": [model.Tr.tolist(), model.rr.tolist()],
                "A": {t: float(model.absorptance(t)) for t in (293, 1400, 3000)},
            }
            if label == "Lstar" and round(values["A"][1400], 4) != 0.0644:
                raise ValueError(f"L* A(1400 K) differs from registration: {values['A'][1400]}")
            print(label, json.dumps(values), flush=True)
    return cases


def wait_capacity():
    while True:
        if datetime.now() + ATTEMPT_MARGIN > DEADLINE:
            raise TimeoutError("Insufficient time for the solver and its 3 h server-write window")
        samples = subprocess.check_output(
            ["typeperf.exe", r"\Processor(_Total)\% Processor Time", "-si", "2", "-sc", "3"],
            text=True,
        )
        loads = [float(line.rsplit(",", 1)[-1].strip('"')) for line in samples.splitlines()
                 if line.startswith('"') and line[1:2].isdigit()]
        if loads and max(loads) + 100 * 18 / 128 < 90:
            return
        print(f"Waiting for CPU headroom: {loads}", flush=True)
        time.sleep(60)


def finish_attempt(out, overrides, drops):
    import score_sync
    from lipsim import params

    wait_capacity()
    started = time.monotonic()
    mpi, server = launch(out, overrides, drops)
    manifest_path = out / "run_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["pluto_rc"] = mpi.wait()
    manifest["pluto_seconds"] = round(time.monotonic() - started, 1)
    try:
        manifest["server_rc"] = server.wait(timeout=10800)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait()
        manifest["server_rc"] = "timed out after 3 h"
    manifest["registry_sha256"] = params.registry_hash()
    manifest_path.write_text(json.dumps(manifest, indent=2))
    if manifest["pluto_rc"] != 0 or manifest["server_rc"] != 0:
        raise RuntimeError(f"PLUTO rc={manifest['pluto_rc']}, server rc={manifest['server_rc']}")

    ledgers = score_sync.ledgers(out)
    (out / "ledgers.json").write_text(json.dumps(ledgers, indent=2))
    close = subprocess.run(
        [sys.executable, str(REPO / "scripts/check_close.py"), "live", str(out),
         "--scorer", str(SCORER)], capture_output=True, text=True,
    )
    (out / "close_check.json").write_text(close.stdout + close.stderr)
    if not close.stdout:
        raise RuntimeError(f"Close check produced no JSON: {close.stderr}")
    checks = json.loads(close.stdout)
    ratios = ledgers["ledgers"]
    values = ledgers["report"]["drop_used_rebuilt"]
    miss = any(not ratios[key]["value"] < 0.05 for key in ("drop_m", "drop_a0"))
    passed = (checks["pass"] and ledgers["structure"]["pass"]
              and all(item["pass"] for name, item in ratios.items() if name not in ("drop_m", "drop_a0")))
    return {
        "physical_gates_pass": passed, "qualified": passed and not miss,
        "close": checks, "ledger_gates": ratios, "droplets_used_rebuilt": values,
    }, {key: pair[1] for key, pair in values.items()} if miss and passed else None


def publish(label, report):
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    if not STATUS.exists():
        STATUS.write_text(
            "# PARAM-2 status\n\n"
            "Control passed with the full 800 ns protocol: 1602 journal records, "
            "800 ledger rows and 12 budget rows through 5.438423 ns matched S4r.\n",
            encoding="utf-8",
        )
    with STATUS.open("a", encoding="utf-8") as stream:
        stream.write(f"\n## {label}\n\n```json\n{json.dumps(report, indent=2)}\n```\n")
    git = ["git", "-C", str(REPO)]
    relative = str(STATUS.relative_to(REPO))
    subprocess.run([*git, "add", "--", relative], check=True)
    subprocess.run([*git, "commit", "-m", f"[codex] PARAM-2: {label} status", "--", relative], check=True)
    for attempt in range(12):
        pull = subprocess.run([*git, "pull", "--rebase", "origin", "ws"])
        if pull.returncode == 0 and subprocess.run([*git, "push", "origin", "ws"]).returncode == 0:
            return
        if attempt < 11:
            time.sleep(300)
    raise RuntimeError("STATUS.md push failed after 12 attempts")


def production():
    for key in list(os.environ):
        if key.startswith("GIT_CONFIG_"):
            del os.environ[key]
    proof = ROOT / "control.log"
    if "PASS: 1602 journal records, 800 ledger rows and 12 budget rows" not in proof.read_text(errors="replace"):
        raise RuntimeError("Missing passing control evidence")
    for label, overrides in overrides_and_models().items():
        drops = None
        for attempt in (1, 2):
            name = label if attempt == 1 else f"{label}_r2"
            try:
                with patch.dict(os.environ, {"LIPSIM_OVERRIDES": json.dumps(overrides)}):
                    report, drops = finish_attempt(ROOT / name, overrides, drops)
            except Exception as error:
                report, drops = {"qualified": False, "error": str(error)}, None
            publish(name, report)
            if drops is None:
                break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("control", "models", "production"), nargs="?", default="control")
    mode = parser.parse_args().mode
    if mode == "control":
        control()
    else:
        sys.path[:0] = [str(TREE / "src"), str(TREE / "scripts")]
        if mode == "models":
            overrides_and_models()
        else:
            production()
