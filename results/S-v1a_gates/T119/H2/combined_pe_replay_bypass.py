import json, os, re, shutil, subprocess, sys, time
from hashlib import file_digest
from pathlib import Path

tools=Path(__file__).resolve().parent
root=Path("D:/sim_runs/T119/H2/combined_pe_replay_bypass")
root.mkdir()
base=Path("D:/sim_runs/T116/coverage_pair_geometry/control")
sys.path.insert(0,str(Path.cwd()/"results/S-v1a_gates/T118"))
from replay_exact import HEADER, write_verified_seal, read_rpl2
unit=(1e-4*1e-2)/(1e5*1e-2)
start=float((base/"remap_in/remap.txt").read_text())
stop=start+0.00005
exe=tools/"combined_fold_obs_mpi/pluto.exe"
with exe.open("rb") as stream:
    assert file_digest(stream,"sha256").hexdigest()==json.loads((tools/"combined_fold_obs_mpi/build.json").read_text())["sha256"]
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
queue=Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])

def run(name,role,extra):
    dest=root/name
    dest.mkdir()
    for folder in ("lip_tables","remap_in"):
        shutil.copytree(base/folder,dest/folder)
    ini,count=re.subn(r"(?m)^tstop\s+\S+",f"tstop {stop:.17g}",(base/"pluto.ini").read_text())
    assert count==1
    (dest/"pluto.ini").write_text(ini)
    env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
    env.update(LIP_REPLAY=role,LIP_REPLAY_START_NS=f"{start:.17g}",LIP_SOURCE_AUDIT="1",LIP_H2_AUDIT="1",**extra)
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

writer=Path("D:/sim_runs/T119/H2/active_pair/writer")
clean=writer.parent/"matched"
with (writer/"replay.seal").open("rb") as f:
    seal=file_digest(f,"sha256").hexdigest()
reader=run("observed","read",dict(LIP_REPLAY_DIR=str(writer),LIP_REPLAY_SEAL_SHA256=seal))
import csv
rejects=0
for rank in (0,1):
    name=f"replay_receipts_{rank}.csv"
    assert (reader/name).read_bytes()==(clean/name).read_bytes(),name
    with (reader/f"source_ledger_{rank}.csv").open(newline="") as f:
        rejects+=sum(int(row["rejected_attempts"]) for row in csv.DictReader(f))
assert rejects==0,rejects
assert (reader/"dbl.out").read_bytes()==(clean/"dbl.out").read_bytes()
fields={p.name:p.read_bytes()==(reader/p.name).read_bytes() for p in clean.glob("data.*.dbl")}
print(json.dumps(dict(rejections=rejects,receipt_bytes_equal=True,dump_index_equal=True,field_identity=fields)),flush=True)


from check_integrated_folds import parse, oracle
records=list(parse(reader/"h2_terms.bin"))
assert records and {r.site for r in records} == {"par_W","par_ev"}
for record in records:
    oracle(record)
assert all(fields.values()),fields
print(f"PASS PE replay bypass, {len(records)} live parcel fold records, byte-identical replay receipts and fields",flush=True)
