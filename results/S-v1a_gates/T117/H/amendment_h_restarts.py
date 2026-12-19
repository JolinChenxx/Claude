from pathlib import Path
import json
import numpy as np
from amendment_h_table import ROOT, TOOLS, sha
from amendment_h_audit import audit_epochs

local=Path(__file__).parent
code=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(code[:code.index("audit=r")].replace("root.mkdir()",f"root=Path({str(ROOT)!r})\nassert root.is_dir()"))
pair="PlasmaPlume-T117-amendment-H-pair"
while subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTask -TaskName {pair}).State"],text=True).strip()=="Running":
    time.sleep(10)
assert int(subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTaskInfo -TaskName {pair}).LastTaskResult"],text=True).strip())==0
exe=TOOLS/"mpi/pluto.exe"
assert sha(exe)==json.loads((root/"preflight.json").read_text())["frozen_sha256"]
parent=root/"diagnostic_writer_46"
geometry,_=audit_epochs(parent)
switch=next(item["step"] for item in geometry["changes"] if item["covers"] and item["releases"])
records=[line.split() for line in (parent/"dbl.out").read_text().splitlines()]
before=max((int(row[3]),int(row[0])) for row in records if int(row[3])<switch)
after=min((int(row[3]),int(row[0])) for row in records if int(row[3])>switch)
assert float(re.search(r"(?m)^DROP_T0\s+(\S+)",(parent/"pluto.ini").read_text()).group(1))>46e-9
env["LIP_SOURCE_AUDIT"]="1"
env["LIP_RKL_RATE_AUDIT"]="1"
reference=np.loadtxt(parent/"wall_epochs.log")
results={}
for name,ranks,checkpoint in (("switch_before",16,before),("switch_after",16,after),("cut_before",15,before)):
    step,index=checkpoint
    dest=root/name
    dest.mkdir()
    shutil.copytree(root/"inputs",dest/"lip_tables")
    for name0 in ("pluto.ini","restart.out","wall_epochs.log","grid.out",f"data.{index:04d}.dbl"):
        shutil.copy2(parent/name0,dest/name0)
    lines=(parent/"dbl.out").read_text().splitlines()
    (dest/"dbl.out").write_text("\n".join(line for line in lines if int(line.split()[0])<=index)+"\n")
    run([mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1","-restart",str(index)],dest,dest/"stdout.log",ranks)
    actual=np.loadtxt(dest/"wall_epochs.log")
    a=actual[(actual[:,0]>=step)&(actual[:,-1]==1)]
    b=reference[(reference[:,0]>=step)&(reference[:,-1]==1)]
    assert np.array_equal(a[:,[0,1,2,3,9,10,11,12,13,15]],b[:,[0,1,2,3,9,10,11,12,13,15]]),name
    assert not np.any(actual[:,[7,11,12,13]]) and actual[:,14].max()<=1e-12
    assert actual[-1,-1]==2 and actual[-1,1]==46.
    idx=int((dest/"dbl.out").read_text().splitlines()[-1].split()[0])
    ref_idx=int(records[-1][0])
    field=(dest/f"data.{idx:04d}.dbl").read_bytes()
    baseline=(parent/f"data.{ref_idx:04d}.dbl").read_bytes()
    assert field==baseline,name
    results[name]=dict(ranks=ranks,checkpoint=index,step=step,terminal=actual[-1].tolist(),
                       wall_max_abs=np.max(np.abs(a-b),axis=0).tolist(),bitwise_fields=True)
    (root/"restart_results.json").write_text(json.dumps(results,indent=2))
    print(name,"PASS",flush=True)
