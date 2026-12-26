"""Compare T123 saved native frames with it15 and record observed repair counts."""
import json,re,sys
from pathlib import Path
import numpy as np
from lipsim.io import pluto
from shock_track import front

base=Path("D:/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15")
run=Path("D:/sim_runs/T123")/sys.argv[1]
g=pluto.read_grid(run/"grid.out")
old={n:t for n,t,_,_ in pluto.read_index(base/"dbl.out")}
crater=np.loadtxt(run/"lip_tables/crater.txt")
def shock(s):
    p=s.vars["prs"]
    amb=float(np.median(p[-5:,-5:]))
    return np.array([front(g.x2,p[:,0],amb,1.2),front(g.x1,p[0,:],amb,1.2)])
rows=[]
for n,t,_,names in pluto.read_index(run/"dbl.out"):
    path=run/f"data.{n:04d}.dbl"
    if not path.exists() or path.stat().st_size!=8*len(g.x1)*len(g.x2)*len(names):
        continue
    s=pluto.read_snapshot(run,n,g)
    depth,radius=[np.interp(t,crater[:,0],crater[:,j]) for j in (1,2)]
    radial=(g.x1>=radius)&(g.x1<radius+np.maximum(depth,np.diff(g.x1_edges)))
    solid=(g.x2[:,None]<depth)&radial[None,:] if depth>0 and radius>0 else np.zeros_like(s.vars["T"],dtype=bool)
    temperature=s.vars["T"][~solid]
    row=dict(dump=n,time_ns=t,min_temperature_K=float(temperature.min()),
             gas_cells_below_200_K=int(np.count_nonzero(temperature<200)))
    if n in old and (base/path.name).exists():
        delta=shock(s)-shock(pluto.read_snapshot(base,n,g))
        row.update(old_time_ns=old[n],shock_difference_um=[float(x) if np.isfinite(x) else None for x in delta])
    rows.append(row)
a,b=(np.genfromtxt(path/"budget.csv",delimiter=",",names=True,invalid_raise=False) for path in (run,base))
lo,hi=rows[0]["time_ns"],rows[-1]["time_ns"]
valid=(a["t_ns"]>lo)&(a["t_ns"]<=hi)&(a["t_ns"]<=b["t_ns"][-1])
energy={k:float(np.max(np.abs(a[k][valid]-np.interp(a["t_ns"][valid],b["t_ns"],b[k]))))
        for k in ("E_internal","E_kinetic","E_gas_abs","E_targ_abs","E_rad") if np.any(valid)}
repairs={}
for p in run.glob("pluto*.log"):
    with p.open("rb") as f:
        repairs[p.name]=sum(b"ConsToPrim: rhoe < 0 or T < T_CUT_RHOE" in line for line in f)
data=dict(branch=run.name,frames=rows,max_budget_abs_diff_J=energy,repair_messages=repairs,
          max_shock_abs_diff_um=[max((abs(row["shock_difference_um"][i]) for row in rows
             if row.get("shock_difference_um",[None,None])[i] is not None),default=None) for i in range(2)])
Path(f"results/T123/{run.name}_diagnostics.json").write_text(json.dumps(data,indent=2)+"\n")
