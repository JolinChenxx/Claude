from pathlib import Path
import json, os, shutil, subprocess, sys, time
from hashlib import file_digest

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/combined_runtime_smoke")
writer = root / "writer"
sys.path.insert(0, str(Path.cwd() / "results/S-v1a_gates/T118"))
from replay_exact import HEADER, write_verified_seal

with (writer/"replay_0.bin").open("rb") as f:
    magic,version,unit,start,stop,rank,nranks,nr,nz,lo,hi,fp=HEADER.unpack(f.read(HEADER.size))
assert (magic, version, rank, nranks, start, stop)==(b"RPL2",2,0,1,0.,.002)
seal,entries=write_verified_seal(writer,[(lo,hi)],(start,stop),(1e-4 * 1e-2) / (1e5 * 1e-2))
print(f"Independent writer seal: {seal}",flush=True)
(root/"seal_result.json").write_text(json.dumps(dict(sha256=seal,files=entries),indent=2))
reader=root/"reader"
reader.mkdir()
shutil.copytree(writer/"lip_tables",reader/"lip_tables")
shutil.copyfile(writer/"pluto.ini",reader/"pluto.ini")
exe=tools/"combined_serial/pluto.exe"
with exe.open("rb") as f:
    assert file_digest(f,"sha256").hexdigest()==json.loads((tools/"build.json").read_text())["builds"]["combined"]["serial"]["sha256"]
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
while True:
    total,busy=host_busy()
    if busy+1<=.9*total:
        break
    time.sleep(15)
env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
env.update(LIP_REPLAY="read",LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal,LIP_SOURCE_AUDIT="1")
with (reader/"stdout.log").open("wb") as log:
    proc=subprocess.Popen([exe],cwd=reader,env=env,stdout=log,stderr=subprocess.STDOUT)
    print(f"reader PID={proc.pid} projected={busy+1:.2f}/{total:.0f}",flush=True)
    code=proc.wait()
(reader/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,exit_code=code)))
assert code==0
assert (reader/"dbl.out").read_bytes()==(writer/"dbl.out").read_bytes()
for path in writer.glob("data.*.dbl"):
    assert (reader/path.name).read_bytes()==path.read_bytes(),path.name
print("PASS matching sealed reader smoke",flush=True)

