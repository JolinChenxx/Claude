import json, os, re, shutil, subprocess, sys, time
from hashlib import file_digest
from pathlib import Path

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/shifted_reverse")
root.mkdir()
base=Path("D:/sim_runs/T116/coverage_pair_geometry/control")
sys.path.insert(0,str(Path.cwd()/"results/S-v1a_gates/T118"))
from replay_exact import HEADER, write_verified_seal, read_rpl2
unit=(1e-4*1e-2)/(1e5*1e-2)
start=float((base/"remap_in/remap.txt").read_text())
stop=start+0.00005
exe=tools/"combined_mpi/pluto.exe"
with exe.open("rb") as stream:
    assert file_digest(stream,"sha256").hexdigest()==json.loads((tools/"build.json").read_text())["builds"]["combined"]["mpi"]["sha256"]
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
queue=Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])

def run(name,role,extra,first):
    dest=root/name
    dest.mkdir()
    for folder in ("lip_tables","remap_in"):
        shutil.copytree(base/folder,dest/folder)
    ini,count=re.subn(r"(?m)^tstop\s+\S+",f"tstop {stop:.17g}",(base/"pluto.ini").read_text())
    assert count==1
    ini,count=re.subn(r"(?m)^first_dt\s+\S+", f"first_dt {first}", ini)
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
    assert rc==0,(name,rc)
    return dest

writer=run("writer","write",{},"3e-5")
ownership=[]
active=0
for rank in range(2):
    lane=writer/f"replay_{rank}.bin"
    with lane.open("rb") as stream:
        header=HEADER.unpack(stream.read(HEADER.size))
    owned=header[-3:-1]
    ownership.append(owned)
    calls,packets=read_rpl2(lane,rank,2,owned,(start,stop),unit,header[-1])
    active+=sum(len(packet) for packet in packets.values())
assert active>0
seal,_=write_verified_seal(writer,ownership,(start,stop),unit)
matched=run("shifted","read",dict(LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal),"1e-5")
from replay_exact import read_receipt_audit, reconcile_reader
for rank in range(2):
    lane=writer/f"replay_{rank}.bin"
    with lane.open("rb") as f:
        header=HEADER.unpack(f.read(HEADER.size))
    span=header[3:5]
    owned=header[-3:-1]
    calls,packets=read_rpl2(lane,rank,2,owned,span,unit,header[-1])
    received=read_receipt_audit(matched/f"replay_receipts_{rank}.csv",owned,unit)
    assert calls != [item[0] for item in received[0]]
    residual=reconcile_reader(calls,packets,received,span,lambda step,ring:3)
    print(f"PASS rank={rank} writer calls={len(calls)} reader calls={len(received[0])} shares={len(received[1])} maxima={residual}",flush=True)

