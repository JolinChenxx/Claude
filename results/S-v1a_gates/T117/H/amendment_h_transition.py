from pathlib import Path
import csv,json
import numpy as np
from amendment_h_audit import grid_axes
from amendment_h_table import ROOT

p=ROOT/"diagnostic_writer_46"
r,z=grid_axes(p/"grid.out")
radial,vertical=r.mean(axis=1),z.mean(axis=1)
dr=np.diff(r,axis=1).ravel()
crater=np.loadtxt(p/"lip_tables/crater.txt")
crown=np.loadtxt(p/"lip_tables/crown.txt")

def mask(time):
    d,R=[np.interp(time,crater[:,0],crater[:,i]) for i in (1,2)]
    h=np.interp(time,crown[:,0],crown[:,1])
    return ((vertical[:,None]<d+h)&(radial>=R)&(radial<R+np.maximum(d,dr))) if d>0 and R>0 else np.zeros((len(z),len(r)),dtype=bool)

rows=[]
released={}
prior=None
covers=releases=0
with (p/"wall_epochs.log").open() as handle:
    for line in handle:
        if not line.endswith("\n"): break
        row=line.split()
        if len(row)!=25 or row[-1]!="1":
            continue
        step,time,count=int(row[0]),float(row[1]),int(row[3])
        if prior is None or count:
            current=mask(time)
            if prior is not None:
                actual_cover=current&~prior
                actual_release=prior&~current
                nc,nr=int(np.count_nonzero(actual_cover)),int(np.count_nonzero(actual_release))
                assert nc+nr==count,(step,nc,nr,count)
                covers+=nc
                releases+=nr
                assert (covers,releases)==(int(row[9]),int(row[10]))
                for j,i in zip(*np.nonzero(actual_release)):
                    released[(step,i+3,j+3)]=dict(step=step,time=time,r=radial[i],z=vertical[j],
                         order="source-first" if step%2 else "hydro-first",covers=nc,releases=nr)
            prior=current
        else:
            assert np.array_equal(prior,mask(time)),step
        assert not any(float(row[i]) for i in (7,11,12,13))
        assert float(row[14])<=1e-12
        rows.append((step,time,float(row[14])))

evidence=[]
for file in p.glob("source_cell_audit_*.csv"):
    pending=[]
    with file.open() as handle:
        for item in csv.DictReader(handle):
            if item["status"]=="commit":
                evidence.extend(x for x in pending if x["step"]==int(item["step"]))
                pending=[]
            elif item["status"]=="pending":
                key=tuple(int(item[c]) for c in ("step","ig","jg"))
                candidate=released.get(key)
                if candidate and item["pre_U_5"] and float(item["pre_U_5"])>0:
                    pending.append(dict(**candidate,file=file.name,rho_Cu_code=float(item["pre_U_5"]),
                                        volume_m3=float(item["volume_m3"]),owner_cell=tuple(map(int,key[1:]))))
report=dict(epochs=len(rows),last=rows[-1],covers=covers,releases=releases,nonzero_Cu_admission=evidence)
(ROOT/"transition_admission_progress.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
