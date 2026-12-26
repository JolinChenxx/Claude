import json, os, re, shutil, subprocess, sys, time
from hashlib import file_digest
from pathlib import Path

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/combined_straddle_no_receiver")
root.mkdir()
base=Path("D:/sim_runs/T116/coverage_pair_geometry/control")
sys.path.insert(0,str(Path.cwd()/"results/S-v1a_gates/T118"))
from replay_exact import HEADER, write_verified_seal, read_rpl2
unit=(1e-4*1e-2)/(1e5*1e-2)
start=float((base/"remap_in/remap.txt").read_text())
stop=start+0.000042
exe=tools/"combined_mpi/pluto.exe"
with exe.open("rb") as stream:
    assert file_digest(stream,"sha256").hexdigest()==json.loads((tools/"build.json").read_text())["builds"]["combined"]["mpi"]["sha256"]
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
queue=Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])

def run(name,role,extra,fixture=base,expected=0):
    dest=root/name
    dest.mkdir()
    for folder in ("lip_tables","remap_in"):
        shutil.copytree(fixture/folder,dest/folder)
    ini,count=re.subn(r"(?m)^tstop\s+\S+",f"tstop {stop:.17g}",(fixture/"pluto.ini").read_text())
    assert count==1
    (dest/"pluto.ini").write_text(ini)
    env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
    env.update(LIP_REPLAY=role,LIP_REPLAY_START_NS=f"{start:.17g}",LIP_SOURCE_AUDIT="1",**extra)
    while True:
        total,busy=host_busy()
        if busy+2<=.9*total:
            break
        time.sleep(15)
    with (dest/"stdout.log").open("wb") as log:
        proc=subprocess.Popen([mpi,"-n","2",str(exe),"-dec","2","1"],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
        print(f"{name} MPI PID={proc.pid} projected={busy+2:.2f}/{total:.0f}",flush=True)
        rc=proc.wait()
    (dest/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,exit_code=rc)))
    assert rc==expected,(name,rc,expected)
    return dest

writer=Path("D:/sim_runs/T119/H2/combined_legal_straddle/writer")
with (writer/"replay.seal").open("rb") as f:
    seal=file_digest(f,"sha256").hexdigest()
geometry=Path("D:/sim_runs/T116/pair_mpi_geometry_fixture_retry/no_receiver_stepping")
reader=run("no_receiver","read",dict(LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal),geometry,1)
audit=[row for file in reader.glob("g_audit_*.csv") for row in file.read_text().splitlines() if ",terminal," in row]
print(audit,flush=True)
assert any("replay straddle has no open receiver" in row for row in audit)
print("PASS no receiver rejected with terminal audit",flush=True)
