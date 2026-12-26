import json, os, re, shutil, subprocess, sys, time
from hashlib import file_digest
from pathlib import Path

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/native_split")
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

def run(name,role,extra,args=(),first=None,resume=False):
    dest=root/name
    if not resume:
        dest.mkdir()
        for folder in ("lip_tables","remap_in"):
            shutil.copytree(base/folder,dest/folder)
        ini=re.sub(r"(?m)^tstop\s+\S+",f"tstop {stop:.17g}",(base/"pluto.ini").read_text())
        if first is not None:
            ini=re.sub(r"(?m)^first_dt\s+\S+",f"first_dt {first}",ini)
        (dest/"pluto.ini").write_text(ini)
    env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
    env.update(LIP_REPLAY=role,LIP_REPLAY_START_NS=f"{start:.17g}",LIP_SOURCE_AUDIT="1",**extra)
    while True:
        total,busy=host_busy()
        if busy+2<=.9*total:
            break
        time.sleep(15)
    with (dest/("resume.log" if resume else "stdout.log")).open("wb") as log:
        proc=subprocess.Popen([mpi,"-n","2",str(exe),"-dec","2","1",*args],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
        print(f"{name} MPI PID={proc.pid} projected={busy+2:.2f}/{total:.0f}",flush=True)
        rc=proc.wait()
    (dest/("resume_outcome.json" if resume else "outcome.json")).write_text(json.dumps(dict(pid=proc.pid,exit_code=rc)))
    assert rc==0,(name,rc)
    return dest

reference=root.parent/"active_pair"
writer=reference/"writer"
with (writer/"replay.seal").open("rb") as f:
    seal=file_digest(f,"sha256").hexdigest()
reader_flags=dict(LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal)
from bisect import bisect_right
from struct import unpack_from

def latest(dest):
    fields=(dest/"dbl.out").read_text().splitlines()[-1].split()
    return int(fields[0]),fields

def compare(dest,continuous,role):
    idx,now=latest(dest)
    ref_idx,expected=latest(continuous)
    assert now[1:]==expected[1:],(now,expected)
    assert (dest/f"data.{idx:04d}.dbl").read_bytes()==(continuous/f"data.{ref_idx:04d}.dbl").read_bytes()
    for rank in (0,1):
        for name in (f"replay_receipts_{rank}.csv",f"source_ledger_{rank}.csv"):
            assert (dest/name).read_bytes()==(continuous/name).read_bytes(),name
        assert (dest/f"source_restart_{idx:04d}_{rank}.bin").read_bytes()==(
                continuous/f"source_restart_{ref_idx:04d}_{rank}.bin").read_bytes(),rank
        if role=="write":
            name=f"replay_{rank}.bin"
            assert (dest/name).read_bytes()==(continuous/name).read_bytes(),name

lane=writer/"replay_0.bin"
with lane.open("rb") as f:
    header=HEADER.unpack(f.read(HEADER.size))
calls,packets=read_rpl2(lane,0,2,header[-3:-1],(start,stop),unit,header[-1])
for name,role,first,flags in (("write","write",None,{}),
        ("read_tie","read",None,reader_flags),("read_partial","read","2e-5",reader_flags)):
    if name=="read_partial":
        continuous=run("continuous_partial","read",flags,first=first)
    else:
        continuous=reference/("writer" if role=="write" else "matched")
    partial=run(name,role,flags,("-maxsteps","1"),first=first)
    idx,_=latest(partial)
    clock=(partial/f"source_restart_{idx:04d}_0.bin").read_bytes()
    assert clock[:4]==b"RPC2"
    point,step,cursor=unpack_from("<dQQ",clock,52)
    assert start<point<stop and step>0
    index=bisect_right([call.right for call in calls],point)
    if name=="read_partial":
        assert cursor==index and calls[index].left<point<calls[index].right and packets[index]
    else:
        assert cursor==index and calls[index-1].right==point
    resumed=run(name,role,flags,("-restart",str(idx)),first=first,resume=True)
    compare(resumed,continuous,role)
    print(f"PASS {name} saved boundary={point.hex()} record={cursor} step={step}",flush=True)

