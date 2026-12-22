import json, os, re, shutil, subprocess, sys, time
from hashlib import file_digest
from pathlib import Path

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/combined_legal_straddle")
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

def run(name,role,extra,fixture=base):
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
    assert rc==0,(name,rc)
    return dest

writer=run("writer","write",{})
ownership=[]
active=0
for rank in range(2):
    lane=writer/f"replay_{rank}.bin"
    with lane.open("rb") as f:
        header=HEADER.unpack(f.read(HEADER.size))
    owned=header[-3:-1]
    ownership.append(owned)
    calls,packets=read_rpl2(lane,rank,2,owned,(start,stop),unit,header[-1])
    active+=sum(len(packet) for packet in packets.values())
assert active>0,"no active output packets"
seal,entries=write_verified_seal(writer,ownership,(start,stop),unit)
print(f"Sealed active packets={active}: {seal}",flush=True)
geometry=Path("D:/sim_runs/T116/pair_mpi_geometry_fixture_retry/straddle")
reader=run("reader","read",dict(LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal),geometry)
from fractions import Fraction
from struct import Struct
from replay_exact import read_receipt_audit, reconcile_reader

wall = (reader/"lip_tables/wall.bin").read_bytes()
fmt = Struct("<8s4i2d")
magic,version,nframes,nr,nz,first,spacing = fmt.unpack_from(wall)
assert (magic,version)==(b"SV1AWAL2",2)
ncell=nr*nz
offset=fmt.size+8*(nr+nz)
assert len(wall)==offset+nframes*9*ncell
mask=[wall[offset+k*9*ncell:offset+k*9*ncell+ncell] for k in range(nframes)]
assert not (writer/"lip_tables/wall.bin").exists()
assert re.search(r"(?m)^CROWN_ON\s+0\s*$",(writer/"pluto.ini").read_text())
assert not any(mask[0])
assert sum(mask[1])==1 and sum(mask[1][:nr])==1
ring_covered=mask[1][:nr].index(1)+ownership[0][0]
onset=first+0.5*spacing
epoch_rows=[line.split() for line in (reader/"wall_epochs.log").read_text().splitlines()
            if line and not line.startswith("#")]
frames={int(row[0]):(float(row[1]),int(row[2])) for row in epoch_rows if row[-1]=="1"}
redirects=0
for rank in range(2):
    lane=writer/f"replay_{rank}.bin"
    with lane.open("rb") as f:
        header=HEADER.unpack(f.read(HEADER.size))
    owned=ownership[rank]
    calls,packets=read_rpl2(lane,rank,2,owned,(start,stop),unit,header[-1])
    audit=read_receipt_audit(reader/f"replay_receipts_{rank}.csv",owned,unit)
    by_step={entry[0].step:entry[0] for entry in audit[0]}
    def destination(step,ring):
        r=ring-ownership[0][0]
        clock,frame=frames[step]
        assert clock==by_step[step].left
        return 3+next(j for j in range(nz) if not mask[frame][j*nr+r])
    fractions=reconcile_reader(calls,packets,audit,(start,stop),destination)
    for key,dest,share in audit[1]:
        record,step,ring,lo,hi=key
        if dest==3:
            continue
        call=calls[record]
        assert ring==ring_covered and dest==4 and lo<hi
        assert 0 <= Fraction(by_step[step].left)-Fraction(onset) < Fraction(call.right)-Fraction(call.left)
        redirects+=1
    print(f"rank={rank} max receipt residuals={fractions}",flush=True)
assert redirects>0
print(f"PASS legal straddle, ring={ring_covered}, onset={onset:.17g}, redirected shares={redirects}",flush=True)

