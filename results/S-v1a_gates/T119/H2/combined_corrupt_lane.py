import json
import os
from pathlib import Path
import shutil
import subprocess
import time

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/combined_runtime_smoke")
writer=root/"writer"
seal=json.loads((root/"seal_result.json").read_text())["sha256"]
dest=root/"corrupt_lane"
dest.mkdir()
stream=dest/"stream"
stream.mkdir()
for name in ("replay_0.bin","replay_0.inputs","replay.seal"):
    shutil.copyfile(writer/name,stream/name)
with (stream/"replay_0.bin").open("ab") as f:
    f.write(b"\0")
shutil.copytree(writer/"lip_tables",dest/"lip_tables")
shutil.copyfile(writer/"pluto.ini",dest/"pluto.ini")
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue=Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
while True:
    total,busy=host_busy()
    if busy+1<=.9*total:
        break
    time.sleep(15)
env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
env.update(LIP_REPLAY="read", LIP_REPLAY_DIR=str(stream), LIP_REPLAY_SEAL_SHA256=seal, LIP_SOURCE_AUDIT="1")
with (dest/"stdout.log").open("wb") as log:
    proc=subprocess.Popen([tools/"combined_serial/pluto.exe"],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
    print(f"Corrupt lane reader PID={proc.pid} projected={busy+1:.2f}/{total:.0f}",flush=True)
    code=proc.wait()
(dest/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,exit_code=code)))
audit=[row for file in dest.glob("g_audit_*.csv") for row in file.read_text().splitlines() if ",terminal," in row]
print(audit,flush=True)
assert code!=0 and any("validate sealed writer header" in row for row in audit), (code,audit)
print("PASS corrupted sealed lane rejected with terminal audit",flush=True)

