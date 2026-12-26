from pathlib import Path
from collections import defaultdict
import csv
import json
from math import fsum

root=Path("D:/sim_runs/T117/replay_off_1220E")
def selected(run):
    rows={}
    for path in run.glob("source_cell_audit_*.csv"):
        with path.open(newline="") as stream:
            pending={}
            for row in csv.DictReader(stream):
                step,stage=int(row["step"]),int(row["rk_stage"])
                transaction=(step,stage)
                if row["status"]=="pending":
                    pending.setdefault(transaction,[]).append(row)
                elif row["status"]=="commit":
                    for cell in pending.pop(transaction,[]):
                        key=(step,int(cell["ig"]),int(cell["jg"]),stage)
                        assert key not in rows,(key,path)
                        rows[key]=cell
            assert not pending,path
    return rows

def residence(run,ranks):
    grouped=defaultdict(list)
    files=list(run.glob("g_residence_*.csv"))
    assert len(files)==ranks
    for path in files:
        with path.open(newline="") as stream:
            for step,t,region,*values in csv.reader(stream):
                grouped[int(step),float(t),int(region)].append(tuple(map(float,values)))
    output=[]
    for region in range(3):
        samples=[]
        for (step,t,key), values in grouped.items():
            if key!=region:
                continue
            assert len(values)==ranks
            total=[fsum(r[i] for r in values) for i in range(6)]
            samples.append((t,[total[i+3]/total[i] if total[i] else 0. for i in range(3)]))
        output.append(dict(region=region,samples=len(samples),start=min(t for t,_ in samples),
                           end=max(t for t,_ in samples),max_below_fraction=[max(x[i] for _,x in samples) for i in range(3)]))
    return output

a,b=[selected(root/f"F_{n}_observed") for n in (16,15)]
common=sorted(a.keys()&b.keys())
changed=[]
for col in ("packet_kg_m3","packet_J_m3","packet_pz_SI","pre_U_0","final_U_0"):
    for key in common:
        p,q=(float(rows[key][col]) for rows in (a,b))
        if p.hex()!=q.hex():
            changed.append(dict(field=col,key=key,words=[p.hex(),q.hex()],values=[p,q],
                clock=[a[key]["t_ns"],b[key]["t_ns"]],
                equal_pre=all(float(a[key][f"pre_U_{i}"]).hex()==float(b[key][f"pre_U_{i}"]).hex() for i in range(7))))
            break
assert common, "no matched selected source rows"
print(json.dumps(dict(matched_selected=len(common),first_differences=changed,residence={
    str(n):residence(root/f"F_{n}_observed",n) for n in (16,15)}),indent=2))
