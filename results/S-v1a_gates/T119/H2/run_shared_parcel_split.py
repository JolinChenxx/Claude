import json, os, re, shutil, subprocess, sys, time
from hashlib import file_digest
from pathlib import Path

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/shared_parcel_split")
root.mkdir(exist_ok=True)
base=Path("D:/sim_runs/T116/coverage_pair_geometry/control")
sys.path.insert(0,str(Path.cwd()/"results/S-v1a_gates/T118"))
from replay_exact import HEADER, write_verified_seal, read_rpl2
unit=(1e-4*1e-2)/(1e5*1e-2)
start=float((base/"remap_in/remap.txt").read_text())
stop=start+0.00005
exe=tools/"combined_share_obs_mpi/pluto.exe"
with exe.open("rb") as stream:
    assert file_digest(stream,"sha256").hexdigest()==json.loads((exe.parent/"build.json").read_text())["sha256"]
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
        ini=re.sub(r"(?m)^DROP_M\s+\S+","DROP_M 2e-14",ini)
        (dest/"pluto.ini").write_text(ini)
    env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
    env.update(LIP_REPLAY=role,LIP_REPLAY_START_NS=f"{start:.17g}",LIP_SOURCE_AUDIT="1",LIP_SHARED_PARCEL_FIXTURE="1",**extra)
    while True:
        total,busy=host_busy()
        if busy+ranks<=.9*total:
            break
        time.sleep(15)
    with (dest/("resume.log" if resume else "stdout.log")).open("wb") as log:
        proc=subprocess.Popen([mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1",*args],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
        print(f"{name} MPI PID={proc.pid} projected={busy+ranks:.2f}/{total:.0f}",flush=True)
        rc=proc.wait()
    (dest/("resume_outcome.json" if resume else "outcome.json")).write_text(json.dumps(dict(pid=proc.pid,exit_code=rc)))
    assert rc==0,(name,rc)
    return dest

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
    for rank in range(ranks):
        for name in (f"replay_receipts_{rank}.csv",f"source_ledger_{rank}.csv",f"parcel_fixture_{rank}.csv"):
            assert (dest/name).read_bytes()==(continuous/name).read_bytes(),name
        assert (dest/f"source_restart_{idx:04d}_{rank}.bin").read_bytes()==(
                continuous/f"source_restart_{ref_idx:04d}_{rank}.bin").read_bytes(),rank
        if role=="write":
            name=f"replay_{rank}.bin"
            assert (dest/name).read_bytes()==(continuous/name).read_bytes(),name

for ranks in (16,15):
    writer=run(f"r{ranks}_writer","write",{})
    ownership=[]
    for i in range(ranks):
        with (writer/f"replay_{i}.bin").open("rb") as f:
            header=HEADER.unpack(f.read(HEADER.size))
        ownership.append(header[-3:-1])
    seal,_=write_verified_seal(writer,ownership,(start,stop),unit)
    reader_flags=dict(LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal)
    reader=run(f"r{ranks}_reader","read",reader_flags)
    for role,flags,continuous in (("write",{},writer),("read",reader_flags,reader)):
        name=f"r{ranks}_split_{role}"
        partial=run(name,role,flags,("-maxsteps","1"))
        idx,_=latest(partial)
        clock=(partial/f"source_restart_{idx:04d}_0.bin").read_bytes()
        assert clock[:4]==b"RPC2"
        point,step,cursor=unpack_from("<dQQ",clock,52)
        assert start<point<stop and step>0 and cursor>0
        assert "debit,0,0" in (partial/"parcel_fixture_0.csv").read_text()
        full=run(name,role,flags,("-restart",str(idx)),resume=True)
        compare(full,continuous,role)
        print(f"PASS {name}: exhausted parcel checkpoint {idx}, step {step}, cursor {cursor}",flush=True)

