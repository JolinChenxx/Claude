from pathlib import Path
import csv
import json
import math
import os
import shutil
import subprocess
from fixture_build_helpers import tools, admit, digest

binary=tools/"transaction_serial_final/pluto.exe"
assert digest(binary)==json.loads((binary.parent/"build.json").read_text(encoding="utf-8"))["sha256"]
base=Path("D:/sim_runs/T116/coverage_refine_16")
root=Path("D:/sim_runs/T119/H2/combined_local_transaction")
root.mkdir()

def closure(folder):
    with (folder/"source_ledger_0.csv").open(newline="") as f:
        row,=csv.DictReader(f)
    inventory=list(map(float,(folder/"inventory_gross.txt").read_text(encoding="utf-8").splitlines()))
    residuals=[]
    for field,gross in zip(("mass","cu","pr","pz","energy"),inventory):
        channels=("wall","laser","radiation","condensation","packet","drop","electron")
        gas=[float(row[f"gas_{ch}_{field}"]) for ch in channels]
        opposite=[float(row[f"opposite_{ch}_{field}"]) for ch in channels]
        assert all(a==-b for a,b in zip(gas,opposite))
        delta=abs(float(row[f"observed_{field}"])-math.fsum(gas))
        gross+=math.fsum(map(abs,gas))
        relative=delta/gross if gross else (math.inf if delta else 0.)
        assert relative<=1e-12,(field,relative)
        residuals.append(relative)
    with (folder/"floor_audit_0.csv").open(newline="") as f:
        accepted=[r for r in csv.reader(f) if len(r)>8 and r[5]=="accepted-stage-0"]
    target=accepted[0][3:5]
    intervals=[float(r[8]) for r in accepted if r[3:5]==target]
    dt=float(row["dt_s"])
    assert len(intervals)==4 and abs(math.fsum(intervals)-dt)<=8*math.ulp(1.)*dt
    return row,residuals,intervals

reference=None
results={}
for mode, reason in [
    ("clean",None),("retry",None),("nonprogress","source time cannot advance"),
    ("exhaust","source retries exhausted"),("invalid","inadmissible source entry primitive"),
    ("coverage","missing replay interval"),
]:
    folder=root/mode
    folder.mkdir()
    shutil.copytree(base/"lip_tables",folder/"lip_tables")
    shutil.copyfile(base/"pluto.ini",folder/"pluto.ini")
    env={k:v for k,v in os.environ.items() if not k.startswith("LIP_REPLAY")}
    env.update(T116_TRANSACTION=mode,LIP_SOURCE_AUDIT="1")
    projection=admit()
    with (folder/"stdout.log").open("wb") as f:
        proc=subprocess.Popen([binary],cwd=folder,env=env,stdout=f,stderr=subprocess.STDOUT)
        print(f"{mode} PID={proc.pid} projected={projection}",flush=True)
        code=proc.wait()
    result=dict(pid=proc.pid,exit_code=code)
    (folder/"outcome.json").write_text(json.dumps(result))
    if reason is None:
        assert code==0,(mode,code)
        row,residuals,steps=closure(folder)
        assert int(row.pop("rejected_attempts"))==int(mode=="retry")
        artifacts=[(folder/name).read_bytes() for name in ("transaction_committed.bin","replay_receipts_0.csv")]
        measured=(row,steps,artifacts)
        if mode=="clean":
            reference=measured
        else:
            assert measured==reference,"rollback differs from clean accepted partition"
            assert (folder/"floor_audit_0.csv").read_text(encoding="utf-8").count("injected second Euler rejection")==1
        result.update(residuals=residuals,accepted=steps)
    else:
        assert code==1,(mode,code)
        assert not (folder/"source_ledger_0.csv").exists()
        assert (folder/"replay_receipts_0.csv").stat().st_size==0
        expected=f"terminal,{reason},1,1,1,1,1"
        assert (folder/"transaction_terminal.csv").read_text(encoding="utf-8").splitlines()==[expected]
        assert reason in (folder/"g_audit_0.csv").read_text(encoding="utf-8").splitlines()[-1]
        result["terminal"]=expected
    results[mode]=result
    (root/"results.json").write_text(json.dumps(results,indent=2))
    print(f"PASS {mode}: {result}",flush=True)

