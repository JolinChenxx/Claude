from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from amendment_h_audit import audit_epochs, grid_axes
from amendment_h_table import ROOT, sha

@lru_cache(maxsize=4096)
def digest(mask):
    value=14695981039346656037
    for cell in mask:
        value=((value^cell)*1099511628211)&((1<<64)-1)
    return f"{value:016x}"

def check():
    folder=Path("D:/sim_runs/T117/amendment_h_ledger/diagnostic_writer_46")
    parent=ROOT/"diagnostic_writer_46"
    assert json.loads((folder/"outcome.json").read_text())["exit_code"]==0
    assert sha(folder/"lip_tables/wall.bin")==sha(parent/"lip_tables/wall.bin")
    geometry,epochs=audit_epochs(folder)
    r_edges,z_edges=grid_axes(folder/"grid.out")
    r,z=r_edges.mean(axis=1),z_edges.mean(axis=1)
    dr=np.diff(r_edges,axis=1)[:,0]
    crater=np.loadtxt(folder/"lip_tables/crater.txt")
    crown=np.loadtxt(folder/"lip_tables/crown.txt")
    ini={line.split()[0]:line.split()[1] for line in (folder/"pluto.ini").read_text().splitlines()
         if len(line.split())>=2}
    tb=float(ini["CROWN_TB"])
    cache={}
    layout={}
    prior_calls=0
    for rank in range(16):
        seen=set()
        with (folder/f"pluto.{rank}.log").open() as log:
            for line in log:
                if not line.startswith("H_MASK "):
                    continue
                _,step,time,frame,il,ir,jl,jr,actual,vel,repeats=line.split()
                step=int(step)
                time=float(time)
                assert step not in seen and time==epochs[step][0] and int(frame)==int(time+0.5)
                seen.add(step)
                bounds=tuple(map(int,(il,ir,jl,jr)))
                assert layout.setdefault(rank,bounds)==bounds
                assert int(vel)==0
                prior_calls+=int(repeats)
                if step not in cache:
                    D,R=[np.interp(time,crater[:,0],crater[:,i]) for i in (1,2)]
                    H=0. if 0.<tb<=time else np.interp(time,crown[:,0],crown[:,1])
                    radial=(r>=R)&(r<R+np.maximum(D,dr))
                    cache[step]=((z[:,None]<D+H)&radial[None,:]).astype(np.uint8) if D>0 and R>0 else np.zeros((len(z),len(r)),dtype=np.uint8)
                i0,i1,j0,j1=bounds
                expected=digest(cache[step][j0:j1+1,i0:i1+1].tobytes())
                assert actual==expected,(rank,step,actual,expected)
        assert seen==epochs.keys(),(rank,len(seen),len(epochs))
    coverage=np.zeros((len(z),len(r)),dtype=int)
    for i0,i1,j0,j1 in layout.values():
        coverage[j0:j1+1,i0:i1+1]+=1
    assert np.all(coverage==1) and prior_calls>0
    files=["dbl.out","wall_epochs.log"]+[file.name for file in parent.glob("data.*.dbl")]
    files.extend(f"source_ledger_{rank}.csv" for rank in range(16))
    equal={n:sha(folder/n)==sha(parent/n) for n in files}
    report=dict(owner_epochs=len(epochs)*16,repeated_calls=prior_calls,layout=layout,identity=equal,
                max_remap=geometry["max_remap"])
    (ROOT/"observer_mask_identity.json").write_text(json.dumps(report,indent=2))
    assert all(equal.values()),[n for n,ok in equal.items() if not ok]
    print("PASS committed ring cell digests, repeated calls, and frozen writer identity",flush=True)

if __name__=="__main__":
    check()
