from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import time
from hashlib import file_digest

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/combined_runtime_smoke")
root.mkdir()
base = Path("D:/sim_runs/T116/floor_g6c2_refine_16")
exe = tools / "combined_serial/pluto.exe"
with exe.open("rb") as f:
    assert file_digest(f,"sha256").hexdigest() == json.loads((tools/"build.json").read_text())["builds"]["combined"]["serial"]["sha256"]
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
for name in ("collision", "writer"):
    dest = root / name
    dest.mkdir()
    shutil.copytree(base/"lip_tables", dest/"lip_tables")
    ini = re.sub(r"(?m)^tstop\s+\S+", "tstop 0.002", (base/"pluto.ini").read_text())
    ini = re.sub(r"(?m)^dbl\s+\S+\s+\S+", "dbl -1 1", ini)
    (dest/"pluto.ini").write_text(ini)
    lane = dest/"replay_0.bin"
    sentinel = b"T118 exclusive-create sentinel\x00\xff"
    if name == "collision":
        lane.write_bytes(sentinel)
    env = {k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
    env.update(LIP_REPLAY="write", LIP_SOURCE_AUDIT="1")
    while True:
        total,busy = host_busy()
        if busy+1 <= .9*total:
            break
        time.sleep(15)
    with (dest/"stdout.log").open("wb") as log:
        process = subprocess.Popen([str(exe)],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
        print(f"{name} PID={process.pid} projected={busy+1:.2f}/{total:.0f}",flush=True)
        code = process.wait()
    (dest/"outcome.json").write_text(json.dumps(dict(pid=process.pid,exit_code=code)))
    if name == "collision":
        log = (dest/"stdout.log").read_text(errors="replace")
        assert code != 0 and lane.read_bytes() == sentinel
        assert "open writer lane" in log and "errno=" in log
        audit = [line for f in dest.glob("*.csv") for line in f.read_text().splitlines() if "open writer lane" in line]
        assert any("terminal" in row for row in audit), "no flushed rejection audit"
        print("PASS exclusive create with flushed terminal audit",flush=True)
    else:
        assert code == 0 and lane.read_bytes()[:4] == b"RPL2"
        print("PASS isolated writer smoke",flush=True)

