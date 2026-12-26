from pathlib import Path
import csv, math, json
import numpy as np

root=Path("D:/sim_runs/T117/amendment_h_ledger")
case=root/"diagnostic_writer_46"
components=("mass","cu","pr","pz","energy")
channels=("wall","laser","radiation","condensation","packet","drop","electron")
halves={}
inputs={}
for rank in range(16):
    for fname,keep,dest in ((f"gate1_{rank}.csv",lambda row:row["label"] in ("entry","step_exit"),halves),
                            (f"source_ledger_{rank}.csv",lambda row:True,inputs)):
        data=(case/fname).read_bytes().rsplit(b"\n",1)[0].decode()
        for row in csv.DictReader(data.splitlines()):
            if keep(row):
                key=(int(row["step"]),row["label"]) if dest is halves else int(row["step"])
                dest.setdefault(key,{})[rank]=row
keys=sorted(step for step,tag in halves if tag=="step_exit" and len(halves[step,tag])==16 and len(inputs.get(step,{}))==16)
assert keys==list(range(keys[-1]+1))
def total(rows,names):
    return np.array([math.fsum(float(row[name]) for row in rows.values()) for name in names])

def snapshot(step,label):
    rows=halves[step,label]
    return total(rows,components),total(rows,("Hmass","Hcu","Hpr","Hpz","HE")),total(rows,("TCcu","TCE"))
previous=entry=snapshot(0,"entry")
step_res=[]
delta=[]
si=2*math.pi*1e-18*np.array([1,1,1e3,1e3,1e6])
for step in keys:
    q,h,tc=snapshot(step,"step_exit")
    last_q,last_h,last_tc=previous
    source=np.array([math.fsum(float(row[f"gas_{ch}_{k}"]) for row in inputs[step].values() for ch in channels) for k in components])/si
    increment=h-last_h+source
    increment[[1,4]]+=tc-last_tc
    absolute=np.abs(q-last_q-increment)
    step_res.append(absolute/(np.abs(q)+np.abs(last_q)+np.abs(increment)+1e-30))
    delta.append(increment)
    previous=q,h,tc
cumulative=np.array([math.fsum(row[k] for row in delta) for k in range(5)])
normalized=np.abs(q-entry[0]-cumulative)/(np.abs(q)+np.abs(entry[0])+np.abs(cumulative)+1e-30)
peak=np.max(step_res,axis=0)
where=np.argmax(step_res,axis=0)
report=dict(steps=len(keys),last_step=keys[-1],terminal_ns=float(halves[keys[-1],"step_exit"][0]["t_ns"]),
    component_order=components,first_10_peak=np.max(step_res[:10],axis=0).tolist(),step_peak=peak.tolist(),
    peak_step=where.tolist(),cumulative=normalized.tolist())
(root/"control_balance_live.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
