import json
from pathlib import Path
import numpy as np
from input_audit import runs, seed, raw, write
from p2sr_merit import load_source, project, trap_dt, ring_area, strict_feedback

members = {k:v for k,v in runs.items() if k!="it15_obs"}
members.update({k:seed.parent/k for k in ("it16","it17")})
members.update({k:seed.parent/k/"it17" for k in ("it17_a0125","it17_a050")})
members.update({k:raw/f"T081_{k}/pe2_thin_G0wr_v1x9_r3/it16" for k in ("a0125_r2","a050_r2")})
t,r,xt,xp=load_source(seed)
W=trap_dt(t)[:,None]*ring_area(r)[None,:]
feedback={k:strict_feedback(v) for k,v in members.items()}
data={}
for key,fill,base in (("trans",1.,xt),("pwall",0.,xp)):
    projected={}
    outside={}
    for label,run in members.items():
        v,m=project(feedback[label],key,t,r)
        projected[label]=np.where(m,fill,v)
        outside[label]=float(W[m].sum()/W.sum())
    den=np.sqrt(np.sum(W*(projected["it15"]-base)**2))
    data[key]=dict(fill_weight=outside, matrices={window:{
        a:{b:float(np.sqrt(np.sum(W[mask]*(x[mask]-y[mask])**2))/den) for b,y in projected.items()}
        for a,x in projected.items()} for window,mask in
        (("all",t>=0),("early",t<30e-9),("late",t>=30e-9))})
write("C_distances.json",data)

def crossings(t,y,u,v):
    on=(t>=u[0])&(t<=u[-1])
    z=np.interp(t[on],u,v)
    y=y[on]
    rel=np.divide(abs(z-y),abs(y),out=np.zeros_like(y),where=y!=0)
    return {str(k):next((dict(t=float(t[on][i]),base=float(y[i]),child=float(z[i]),rel=float(rel[i]))
                         for i in np.flatnonzero(rel>k)),None) for k in (.001,.01,.05)}

ref=np.genfromtxt(seed/"budget.csv",delimiter=",",names=True)
events={}
for label in ("eps","eps13","np8","np32"):
    run=members[label]
    b=np.genfromtxt(run/"budget.csv",delimiter=",",names=True)
    events[label]={key:crossings(ref["t_ns"],ref[key],b["t_ns"],b[key])
                   for key in ("E_gas_abs","M_src","M_Cu","M_pe","M_drop_airborne") if key in ref.dtype.names and key in b.dtype.names}
    z,w=feedback["it15"],feedback[label]
    for key in ("trans","pwall"):
        x,_=project(w,key,w["t"],z["r"][:1])
        events[label][f"{key}_inner_ring"]=crossings(z["t"]*1e9,z[key][:,0],w["t"]*1e9,x[:,0])
write("C_crossings.json",events)


from lipsim.tables.build import read_bin

def context(run, time_ns):
    axes, fields = read_bin(run/"lip_tables/target_source.bin")
    ts = axes["t"] * 1e9
    i=max(0,min(len(ts)-1,int(np.searchsorted(ts,time_ns,side="right")-1)))
    crater=np.loadtxt(run/"lip_tables/crater.txt")
    crown=np.loadtxt(run/"lip_tables/crown.txt")
    return dict(target_row_ns=float(ts[i]),
                pe_active_ring_ids=np.flatnonzero(fields["mdot_pe"][i]>0).tolist(),
                pe_flux_max=float(fields["mdot_pe"][i].max()),
                Ts_min=float(fields["Ts"][i].min()),
                crater_depth_um=float(np.interp(time_ns,crater[:,0],crater[:,1])),
                crater_radius_um=float(np.interp(time_ns,crater[:,0],crater[:,2])),
                crown_height_um=float(np.interp(time_ns,crown[:,0],crown[:,1])),
                before_84p68_ns=time_ns<84.68)
for label,metrics in events.items():
    for metric, thresholds in metrics.items():
        for crossing in thresholds.values():
            if crossing:
                time=crossing["t"]
                crossing["it15_input_context"]=context(seed,time)
                crossing["child_input_context"]=context(members[label],time)
write("C_crossings.json",events)

from datetime import datetime
records={}
for label,run in members.items():
    entry=dict(path=str(run),seconds=None,ranks=None)
    p=run/"convergence_check.json"
    if p.exists():
        obj=json.loads(p.read_text(encoding="utf-8-sig"))
        for row in obj if isinstance(obj,list) else [obj]:
            if str(row.get("dir","")).replace("\\","/").lower()==run.as_posix().lower():
                entry.update(seconds=row.get("seconds"),ranks=row.get("procs"),source=str(p))
    for release in (run, *[p for p in run.parents if raw in p.parents]):
        j=release/"job.json"
        if j.exists() and entry["ranks"] is None:
            obj=json.loads(j.read_text(encoding="utf-8-sig"))
            entry.update(ranks=obj.get("threads"),source=str(j))
    if entry["ranks"] is None:
        entry["ranks"]={"np8":8,"np32":32}.get(label,16)
        entry["rank_source"]="documented run layout"
    first=run/"data.0000.dbl"
    last=run/"data.0320.dbl"
    if entry["seconds"] is None and first.is_file() and last.is_file():
        entry.update(seconds=last.stat().st_mtime-first.stat().st_mtime,
                     timing_kind="DBL write timestamps, excludes initialization")
    if entry["seconds"] is None and label in ("np8","np32","eps13"):
        record=raw/({"np8":"T089_np8_radial","np32":"T089_np32_radial","eps13":"T083_eps13"}[label])
        finish=record/"exitcode.txt"
        if finish.is_file():
            obj=json.loads((record/"job.json").read_text(encoding="utf-8-sig"))
            entry.update(seconds=finish.stat().st_mtime-datetime.fromisoformat(obj["started"]).timestamp(),
                         timing_kind="job start to supervisor exit",source=str(record))
    records[label]=entry
write("D_runs.json",records)

