"""Run the registered T120 diagnostic it0 after fail-closed input checks."""
from datetime import datetime
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np
import yaml
from lipsim import batch, params
from lipsim.tables.build import read_bin

tools=Path("D:/sim_tools/T120")
high=Path("D:/sim_runs/T078/pe2_thin_g0wr_v1x9_r3/it15")
checkout=Path("D:/sim_tools/T078_fix_91561")
env=dict(os.environ)
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()


def record(path, contents):
    temporary=path.with_suffix(".tmp")
    temporary.write_text(json.dumps(contents,indent=2)+"\n",encoding="utf-8")
    temporary.replace(path)


def admit(ranks):
    while True:
        total,busy=host_busy()
        if busy+ranks<=.9*total:
            return [busy+ranks,total]
        time.sleep(15)


def fields(ini):
    return {row[0]:row[1:] for line in ini.splitlines()
            if (row:=line.split()) and not line.startswith(("[","#"))}


cfg=yaml.safe_load((tools/"it0.yaml").read_text())
spec,=cfg["numerics"]["runs"]
case=Path(spec["case"])
rd=Path(cfg["root"])/spec["id"]/"it0"
src=rd/"source"
tables=rd/"lip_tables"
exe=Path(cfg["pluto_exe"])
expected={
    "exe":"363d443afc654950ff396bac837d12f25531c019c454a60f9f31181cb3ffec0a",
    "eos.bin":"8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb",
    "opt.bin":"b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53",
}
assert digest(exe)==expected["exe"]
assert (spec["grid"],spec["nec"],spec["procs"],spec["tstop_ns"],
        spec["start_it"],spec["picard"],spec["src_on"],spec["rmax_par"])==("G0wr","thin",16,800,0,0,1,1000)
assert not ({"prev_run","fixed_source_dir","overrides"} & spec.keys())
config=params.resolve(yaml.safe_load(case.read_text()))
assert config["laser"]==dict(energy=.00032,diameter_1e2=31e-6,fwhm=60e-9)
assert config["target"]["spatter_speed"]==344
assert config["numerics"]["rings"]==24 and config["numerics"]["r_max_over_w"]==2.5
assert config["numerics"]["dt_ns"]==.05
high_cfg=params.resolve(yaml.safe_load(Path("D:/sim_runs/T078_it12_case.yaml").read_text()))
assert config["target"]==high_cfg["target"] and config["numerics"]==high_cfg["numerics"]
for name in ("eos.bin","opt.bin"):
    assert digest(Path(cfg["tables"])/name)==digest(high/"lip_tables"/name)==expected[name]
if shutil.disk_usage(Path("D:/")).free<20_000_000_000:
    raise RuntimeError("D: has less than 20 GB available for it0")

base=rd.parent/"it1_a050"
repo=Path(r"D:/Codex/2026-11-11/wo/outputs/Claude")
merit=[sys.executable,"-B",str(repo/"scripts/p2sr_merit.py")]
seed=json.loads(subprocess.check_output(merit+["score",str(base),"--manifest",str(base/"dispatch.json")]))
accepted=json.loads((repo/"results/T120/stage_B/it1/decision.json").read_text())
assert accepted["accepted"] and seed["ledger"]["pass"] and seed["Phi"]==accepted["trial_Phi"]
prior=json.loads((repo/"results/T120/stage_B/it2/decision.json").read_text())
assert prior["status"]=="rejected" and prior["ledger"]["pass"] and prior["evaluations"]==3
rd=base.parent/"it2_a025"
src=rd/"source"
tables=rd/"lip_tables"
rd.mkdir()
tables.mkdir()
record(rd/"seed_score.json",seed)
config["numerics"]["picard_relax"]=0.25
case=rd/"case.yaml"
case_data=yaml.safe_load(Path(spec["case"]).read_text())
case_data["numerics"]["picard_relax"]=0.25
case.write_text(yaml.safe_dump(case_data),encoding="utf-8")
admit(1)
with (rd/"target.log").open("wb") as stream:
    subprocess.run([sys.executable,"-B","-m","lipsim.target.build","--case",str(case),
                    "--out",str(src),"--t-end-ns","800","--shielding",str(base),"--relax-pwall"],
                   check=True,cwd=checkout,env=env,stdout=stream,stderr=subprocess.STDOUT)
meta=json.loads((src/"source_meta.json").read_text())
assert meta["picard_iteration"]==2 and Path(meta["shielding_from"])==base
for name in ("eos.bin","opt.bin","crown.txt"):
    shutil.copyfile(base/"lip_tables"/name,tables/name)
for name in ("eos.bin","opt.bin"):
    assert digest(tables/name)==expected[name]
shutil.copyfile(src/"target_source.bin",tables/"target_source.bin")
batch.write_crater_table(src/"melt_history.csv",tables/"crater.txt")
ini=batch.make_ini(config,spec["grid"],spec["nec"],spec["tstop_ns"],spec["src_on"],
    spec["rmax_par"],float(meta["vaporised_mass_kg"]),float(meta["melt_depth_mean_m"]),
    float(meta["melt_radius_m"]))
before,after=fields((base/"pluto.ini").read_text()),fields(ini)
assert {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)} <= {
    "DROP_M","DROP_A0","CRATER_D","CRATER_R","CROWN_W"}
(rd/"pluto.ini").write_text(ini,encoding="ascii")
manifest=json.loads(subprocess.check_output(merit+["dispatch",str(rd),str(base),"0.25","--diagnostic"]))
assert manifest["parent_digest"]==seed["digest"]
record(rd/"dispatch.json",manifest)
record(rd/"preflight.json",{"case":digest(case),"exe":digest(exe),
    "target_builder":digest(checkout/"src/lipsim/target/build.py"),
    "merit":digest(repo/"scripts/p2sr_merit.py"),
    "tables":{p.name:digest(p) for p in tables.iterdir()}})
# Reserve capacity for Mode C members still awaiting launch.
mode_root=Path("D:/sim_runs/T120/mode_c_it1_a050_retry")
planned=[mode_root/f"{arm}_L{level}_mC"/"launch.json" for arm in ("F","X") for level in (11,12)]
while True:
    total,busy=host_busy()
    reserved=8*sum(not p.exists() for p in planned)
    if busy+16+reserved<=.9*total:
        projection=[busy+16,total]
        break
    time.sleep(15)
cmd=[cfg["mpiexec"],"-n","16",str(exe),"-dec","16","1"]
start=time.monotonic()
with (rd/"pluto.log").open("wb") as stream:
    solver=subprocess.Popen(cmd,cwd=rd,env=env,stdout=stream,stderr=subprocess.STDOUT)
    record(rd/"launch.json",dict(pid=solver.pid,command=cmd,projected=projection,
        started=datetime.now().astimezone().isoformat(),preflight_sha256=digest(rd/"preflight.json")))
    print(f"PLUTO MPI PID={solver.pid} projected={projection}",flush=True)
    rc=solver.wait()
outcome=dict(stage="hydro",pid=solver.pid,exit_code=rc,wall_seconds=time.monotonic()-start)
record(rd/"outcome.json",outcome)
if rc:
    raise RuntimeError(f"hydro exited {rc}")
feedback=batch.merge_surftrans(rd)
if feedback is None:
    raise RuntimeError("completed hydro did not produce strict feedback")
outcome["feedback_sha256"]=digest(feedback)
record(rd/"outcome.json",outcome)

