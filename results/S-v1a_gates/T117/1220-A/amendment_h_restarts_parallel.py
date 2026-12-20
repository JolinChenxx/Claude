from pathlib import Path
import json
import numpy as np
from amendment_h_table import ROOT, TOOLS, sha

local=Path(__file__).parent
code=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(code[:code.index("audit=r")].replace("root.mkdir()",f"root=Path({str(ROOT)!r})\nassert root.is_dir()"))
old="PlasmaPlume-T117-amendment-H-restarts"
while subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTask -TaskName {old}).State"],text=True).strip()=="Running":
    time.sleep(10)
prior=json.loads((root/"restart_results.json").read_text())
assert prior["switch_before"]["bitwise_fields"]
parent=root/"diagnostic_writer_46"
exe=TOOLS/"mpi/pluto.exe"
assert sha(exe)==json.loads((root/"preflight.json").read_text())["frozen_sha256"]
reference=np.loadtxt(parent/"wall_epochs.log")
dumps=(parent/"dbl.out").read_text().splitlines()
ref_idx=int(dumps[-1].split()[0])
env.update(LIP_SOURCE_AUDIT="1",LIP_RKL_RATE_AUDIT="1")
cases=[("switch_after_parallel",16,7,184),("cut_before_parallel",15,6,167)]
for name,ranks,index,step in cases:
    dest=root/name
    dest.mkdir()
    shutil.copytree(root/"inputs",dest/"lip_tables")
    for f in ("pluto.ini","restart.out","wall_epochs.log","grid.out",f"data.{index:04d}.dbl"):
        shutil.copy2(parent/f,dest/f)
    (dest/"dbl.out").write_text("\n".join(line for line in dumps if int(line.split()[0])<=index)+"\n")
projected=admit(31)
jobs=[]
for name,ranks,index,step in cases:
    dest=root/name
    with (dest/"stdout.log").open("wb") as log:
        proc=subprocess.Popen([mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1","-restart",str(index)],
                              cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
    (dest/"launch.json").write_text(json.dumps(dict(pid=proc.pid,ranks=ranks,projected=projected)))
    print(f"{name} MPI PID={proc.pid}, reserved 31 ranks projected={projected:.2f}/128",flush=True)
    jobs.append((name,proc))
results={}
pending=dict(jobs)
while pending:
    for name,proc in list(pending.items()):
        rc=proc.poll()
        if rc is None:
            continue
        _,ranks,index,step=next(case for case in cases if case[0]==name)
        dest=root/name
        (dest/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,exit_code=rc)))
        assert rc==0,(name,rc)
        actual=np.loadtxt(dest/"wall_epochs.log")
        phase=lambda rows: rows[(rows[:,0]>=step)&np.isin(rows[:,-1],[1,2])]
        a,b=map(phase,(actual,reference))
        exact=[0,1,2,3,7,9,10,11,12,13,15,17,18,19,24]
        assert a.shape==b.shape and np.array_equal(a[:,exact],b[:,exact]),name
        assert a[-1,1]==46. and a[-1,-1]==2 and np.max(a[:,14])<=1e-12
        assert not np.any(a[:,[7,11,12,13,17,18]]),name
        deltas=np.abs(a-b)
        ledger=[4,5,6,8,16,20,21,22,23]
        # Compare increments relative to the checkpoint, as well as cumulative rows.
        for left,right in ((a,b),(a-a[0],b-b[0])):
            scale=np.maximum(1.,np.maximum(np.abs(left[:,ledger]),np.abs(right[:,ledger])))
            assert np.max(np.abs(left[:,ledger]-right[:,ledger])/scale)<=1e-10,name
        no=int((dest/"dbl.out").read_text().splitlines()[-1].split()[0])
        assert sha(dest/f"data.{no:04d}.dbl")==sha(parent/f"data.{ref_idx:04d}.dbl"),name
        fragment=dict(pid=proc.pid,ranks=ranks,checkpoint=index,start_step=step,terminal=a[-1].tolist(),
            wall_max_abs=deltas.max(axis=0).tolist(),bitwise_fields=True)
        (dest/"restart_result.json").write_text(json.dumps(fragment,indent=2))
        results[name]=fragment
        pending.pop(name)
        print(name,"PASS",flush=True)
    if pending:
        time.sleep(5)
(root/"restart_results_parallel.json").write_text(json.dumps(prior|results,indent=2))
