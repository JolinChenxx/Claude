from pathlib import Path
from hashlib import file_digest
import json
import numpy as np

root=Path("D:/sim_runs/T117/replay_off_1220E")
parent=root.parent/"amendment_h/diagnostic_writer_46"
exact=[0,1,2,3,7,9,10,11,12,13,15,17,18,19,24]
ledger=[4,5,6,8,16,20,21,22,23]
def epochs(p,start):
    a=np.loadtxt(p/"wall_epochs.log")
    return {(int(r[0]),int(r[-1])):r for r in a if r[0]>=start and r[-1] in (1,2)}
def dumps(p):
    return {int(a[0]):a for a in (row.split() for row in (p/"dbl.out").read_text().splitlines())}
def sha(p):
    with p.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()
def field_result(a,b,names):
    left=np.fromfile(a,dtype="<f8").reshape(len(names),-1)
    right=np.fromfile(b,dtype="<f8").reshape(left.shape)
    return {n:dict(max_abs=float(np.max(np.abs(x-y))), different_words=int(np.count_nonzero(x.view("u8")!=y.view("u8")))) for n,x,y in zip(names,left,right)}
out={}
for name,start,seed in [("switch_after_parallel",184,7),("cut_before_parallel",167,6)]:
    run=root/name
    a,b=epochs(run,start),epochs(parent,start)
    keys=sorted(a.keys()&b.keys())
    base_a,base_b=a[keys[0]],b[keys[0]]
    unequal=[(k,[i for i in exact if a[k][i]!=b[k][i]]) for k in keys if not np.array_equal(a[k][exact],b[k][exact])]
    left,right=(np.array([d[k][ledger] for k in keys]) for d in (a,b))
    def scaled(x,y):
        return (np.abs(x-y)/np.maximum(1,np.maximum(np.abs(x),np.abs(y)))).max(axis=0).tolist()
    base_dump=dumps(parent)
    growth=[]
    for index,row in dumps(run).items():
        if index<=seed or index not in base_dump or row[1]!=base_dump[index][1]:
            continue
        f=f"data.{index:04d}.dbl"
        growth.append(dict(dump=index,printed_time=row[1],steps=[int(row[3]),int(base_dump[index][3])],fields=field_result(run/f,parent/f,row[6:])))
    outcome=json.loads((run/"outcome.json").read_text())
    terminal_key=keys[-1]
    terminal_dump=f"data.{growth[-1]['dump']:04d}.dbl"
    out[name]=dict(outcome=outcome,paired=len(keys),only_restart=sorted(a.keys()-b.keys()),only_parent=sorted(b.keys()-a.keys()),
      first_exact_difference=unequal[0] if unequal else None,exact_difference_count=len(unequal),
      maxima_by_ledger_column=dict(zip(ledger,scaled(left,right))),relative_by_ledger_column=dict(zip(ledger,scaled(left-base_a[ledger],right-base_b[ledger]))),
      max_remap=max(float(r[14]) for r in a.values()),forbidden_epoch_maxima=np.abs(np.array(list(a.values()))[:,[7,11,12,13,17,18]]).max(axis=0).tolist(),
      terminal=a[terminal_key].tolist(),reference_terminal=b[terminal_key].tolist(), terminal_sha=[sha(run/terminal_dump),sha(parent/terminal_dump)],growth=growth)
print(json.dumps(out,indent=2,allow_nan=False))
