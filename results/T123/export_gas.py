"""Export completed T123 snapshots in the T100 snapshot format."""
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from lipsim.io import pluto
from lipsim.tables.build import read_bin

branch=sys.argv[1]
run=Path("D:/sim_runs/T123")/branch
out=Path("results/T123/gas")/("A2_provisional" if branch=="A2b_provisional" else branch)
out.mkdir(parents=True,exist_ok=True)
g=pluto.read_grid(run/"grid.out")
axes,fields=read_bin(run/"lip_tables/eos.bin")
ne_axes=tuple(axes[k] for k in ("log10_rho","log10_T","Y_cu"))
interp=RegularGridInterpolator(ne_axes,np.log10(np.maximum(fields["ne"],1e-300)),
                               bounds_error=False,fill_value=None)
valid=[]
for n,t,_,names in pluto.read_index(run/"dbl.out"):
    p=run/f"data.{n:04d}.dbl"
    if p.exists() and p.stat().st_size==8*len(g.x1)*len(g.x2)*len(names):
        valid.append((n,t))
targets = {
    "A2_provisional": (228, 178, 188, 208, 238),
    "A1_reference": (228, 178, 238, 278, 328, 358, 528, 788),
    "A1b_reference": (228, 178, 238, 278, 328, 358, 528, 788),
    "A2b_provisional": (278, 328, 358, 528, 788),
}[branch]
for target in targets:
    path=out/f"it15_snap_{target}.npz"
    if path.exists() or max(t for _,t in valid)<target:
        continue
    n,t=min(valid,key=lambda row:abs(row[1]-target))
    s=pluto.read_snapshot(run,n,g)
    v=s.vars
    points=np.stack([np.log10(np.maximum(v["rho"],1e-30)),
                     np.log10(np.maximum(v["T"],1.0)),v["tr1"]],axis=-1)
    for i,axis in enumerate(ne_axes):
        points[...,i]=np.clip(points[...,i],axis[0],axis[-1])
    v.update(ne=10**interp(points),wall=np.zeros(v["rho"].shape,dtype=np.uint8),
             r_um=g.x1,z_um=g.x2,t_ns=np.asarray(t),nfile=np.asarray(n,dtype=np.int32))
    np.savez_compressed(path,**v)
    print(f"{branch} target {target}: dump {n}, {t} ns, min T {v['T'].min()}, below 200 K {(v['T']<200).sum()}")


