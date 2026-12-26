import csv,json,re
from pathlib import Path
import numpy as np
base=Path("D:/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15")
trial=Path("D:/sim_runs/T123/A1_reference")
step_re=re.compile(rb'@step\s*=\s*(\d+)')
patterns=({"repair":b"t_cut_rhoe","negative_energy":b"constoprim: e < 0","nan_energy":b"nan found in energy"})
def events(folder):
    found={key:[] for key in patterns}
    for path in sorted(folder.glob("pluto*.log")):
        last=None
        with path.open("rb") as stream:
            for num,line in enumerate(stream,1):
                clock=re.match(rb"step:\s*(\d+);",line)
                if clock and int(clock[1])>=18000:
                    break
                if b"constoprim" not in line.lower():
                    continue
                match=step_re.search(line)
                if match:
                    last=int(match[1])
                for key,needle in patterns.items():
                    if needle in line.lower():
                        found[key].append(dict(step=last,file=path.name,line=num,text=line.strip().decode("ascii","replace")))
    return {k:sorted(v,key=lambda e:(e["step"] is None,e["step"] or 0,e["file"],e["line"])) for k,v in found.items()}
def index(p):
    return {int(row[0]):row for line in (p/"dbl.out").read_text().splitlines() if (row:=line.split())}
a,b=map(index,(base,trial))
grid=lambda p:[line for line in (p/"grid.out").read_bytes().splitlines() if not line.startswith(b"# Generated on")]
assert grid(base)==grid(trial)
rows=[]
for i in range(11,19):
    x,y=a[i],b[i]
    assert x[4:]==y[4:] and x[3]==y[3]
    names=x[6:]
    f=f"data.{i:04d}.dbl"
    before,after=[np.fromfile(p/f,dtype="<f8").reshape(len(names),-1) for p in (base,trial)]
    for k,v,w in zip(names,before,after):
        difference=w-v
        neq=v.view("<u8")!=w.view("<u8")
        den=np.linalg.norm(v)
        rows.append(dict(dump=i,step=int(x[3]),time_ns=float(x[1]),field=k,cells=int(v.size),
                         unequal_bits=int(neq.sum()),max_abs=float(np.max(np.abs(difference))),
                         relative_l2=float(np.linalg.norm(difference)/den) if den else None,
                         first_unequal_flat_index=int(neq.argmax()) if neq.any() else None))
out=Path("results/T123")
with (out/"A1_vs_it15_fields.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,rows[0].keys());writer.writeheader();writer.writerows(rows)
control=trial.with_name("A1b_reference")
c=index(control)
layout_rows=[]
for i in range(11,19):
    name=f"data.{i:04d}.dbl"
    path=control/name
    if i not in c or not path.is_file() or path.stat().st_size!=(trial/name).stat().st_size:
        continue
    assert b[i][3:]==c[i][3:]
    old,new=[np.fromfile(p/name,dtype="<f8").reshape(len(b[i][6:]),-1) for p in (trial,control)]
    for field,x,y in zip(b[i][6:],old,new):
        delta=y-x
        base_norm=np.linalg.norm(x)
        layout_rows.append(dict(dump=i,step=int(b[i][3]),time_ns=float(b[i][1]),field=field,
            unequal_bits=int(np.count_nonzero(x.view("<u8")!=y.view("<u8"))),
            max_abs=float(np.max(np.abs(delta))),relative_l2=float(np.linalg.norm(delta)/base_norm) if base_norm else None))
with (out/"A1_vs_A1b_fields.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,layout_rows[0].keys());writer.writeheader();writer.writerows(layout_rows)
summary={"log_scope":"Each rank prefix before its step 18000 report, or to EOF for terminal A1."}
for name,folder in (("it15",base),("A1",trial),("A1b",trial.with_name("A1b_reference"))):
    found=events(folder)
    summary[name]={k:dict(first=v[0] if v else None,count=len(v),near_16859=[e for e in v if e["step"] is not None and abs(e["step"]-16859)<=500]) for k,v in found.items()}
summary["first_saved_mismatch"]=next((r for r in rows if r["unequal_bits"]),None)
(out/"A1_vs_it15_events.json").write_text(json.dumps(summary,indent=2))
print(summary["first_saved_mismatch"])
for name in ("it15","A1"):
    print(name,{k:(v["first"],len(v["near_16859"])) for k,v in summary[name].items()})






