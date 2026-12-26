from datetime import datetime
from hashlib import file_digest
from pathlib import Path
import json
import os
import subprocess
import sys
import time

tools=Path(__file__).resolve().parent
repo=Path("D:/Codex/2026-11-11/wo/outputs/Claude")
sys.path.insert(0,str(repo/"results/S-v1a_gates/T118"))
from check_partition_fixture import verify_case, verify_archived_tiling
from replay_exact import frozen_tail_regression

ps="C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])
def admit():
    while True:
        now=datetime.now()
        protected=now.date().isoformat()=="2026-12-21" and (6,55)<=(now.hour,now.minute)<=(7,30)
        total,busy=host_busy()
        if not protected and busy+1<=.9*total:
            return busy+1,total
        time.sleep(15)

group=sys.argv[1]
cases={"aligned":[(w,r,e) for w,r in (("A","A"),("A","B"),("B","A")) for e in (0,1)],
       "rounding":[("W","D",0),("D","W",0),("W","T",0)]}[group]
root=Path("D:/sim_runs/T119/H2/combined_partition")/group
root.mkdir(parents=True)
manifest=json.loads((tools/"fixture/build.json").read_text())
exe=tools/"fixture/fixture.exe"
with exe.open("rb") as f:
    assert file_digest(f,"sha256").hexdigest()==manifest["fixture"]["sha256"]
results=[]
for case in cases:
    w,r,e=case
    prefix=f"{w}{r}_{e}"
    estimate=admit()
    with (root/f"{prefix}.csv").open("wb") as out,(root/f"{prefix}.err").open("wb") as err:
        process=subprocess.Popen([exe,w,r,str(e)],cwd=root,stdout=out,stderr=err)
        print(f"{prefix} fixture PID={process.pid} projected={estimate}",flush=True)
        code=process.wait()
    if code: raise RuntimeError(f"{prefix} fixture exit {code}")
    row=verify_case(root,*case)
    row.update(pid=process.pid,exit_code=code)
    results.append(row)
    (root/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    print("PASS",json.dumps(row),flush=True)
frozen,direct=frozen_tail_regression()
final=dict(group=group,cases=results,frozen_relative=frozen,direct_relative=direct)
if group=="rounding":
    final["archived_endpoint_regression"]=verify_archived_tiling(Path("D:/sim_runs/T117/amendment_h"))
(root/"outcome.json").write_text(json.dumps(final,indent=2)+"\n")

