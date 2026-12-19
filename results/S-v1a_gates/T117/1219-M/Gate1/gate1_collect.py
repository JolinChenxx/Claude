from pathlib import Path
import csv
import itertools
import json
import math
import sys
import numpy as np

root=Path("D:/sim_runs/T117/gate1_pvte_v2")
reference=Path("D:/sim_runs/T117/inherited_f")
components=("mass","cu","pr","pz","energy")
channels=("wall","laser","radiation","condensation","packet","drop","electron")
# One code length = 1 um, density = 1 kg/m^3 and velocity = 1 km/s.
si_per_radian=2*math.pi*1e-18*np.array([1.,1.,1e3,1e3,1e6])

def read_csvs(folder,pattern,count,key):
    result={}
    for rank in range(count):
        with (folder/pattern.format(rank)).open(newline="") as handle:
            for row in csv.DictReader(handle):
                ident=key(row)
                owned=result.setdefault(ident,{})
                assert rank not in owned,(ident,rank)
                owned[rank]=row
    return result

def sum_terms(rows,keys):
    return np.array([math.fsum(float(row[key]) for row in rows) for key in keys])

def residual(a,b,delta):
    err=np.abs(b-a-delta)
    return err,err/(np.abs(a)+np.abs(b)+np.abs(delta)+1e-30)

def legacy_changes(folder,count):
    for rank in range(count):
        with (folder/f"pluto.{rank}.log").open() as handle:
            for row in handle:
                if row.startswith("T117_LEGACY "):
                    _,step,t,old_t,r,z,old,new,V,*q=row.split()
                    yield dict(rank=rank,step=int(step),t=float(t),old_t=float(old_t),
                               r=float(r),z=float(z),released=old=="1" and new=="0",
                               volume=float(V),stored=[float(value) for value in q])

def collect(name,count):
    folder=root/name
    outcome=json.loads((folder/"outcome.json").read_text())
    assert outcome["exit_code"]==0,outcome
    records=read_csvs(folder,"gate1_{}.csv",count,lambda row:(int(row["step"]),row["label"]))
    sources=read_csvs(folder,"source_ledger_{}.csv",count,lambda row:int(row["step"]))
    steps=sorted(step for (step,label) in records if label=="step_exit")
    assert steps==list(range(steps[0],steps[-1]+1)) and sorted(sources)==steps
    def snapshot(step,label):
        owned=records[step,label]
        assert len(owned)==count,(step,label)
        vals=owned.values()
        assert len({(r["t_ns"],r["dt_ns"]) for r in vals})==1,(step,label)
        return (sum_terms(vals,components),sum_terms(vals,("Hmass","Hcu","Hpr","Hpz","HE")),
                sum_terms(vals,("TCcu","TCE")),sum_terms(vals,("wallIr","wallIz","wallW")),
                sum_terms(vals,("bad_solid_tc",))[0])
    entry=snapshot(steps[0],"entry")
    start=previous=entry
    fail=[]
    step_abs=[]
    step_norm=[]
    source_abs=[]
    source_norm=[]
    rkl_abs=[]
    rkl_norm=[]
    remap=[]
    totals=[]
    for step in steps:
        owned=sources[step]
        assert len(owned)==count
        values=list(owned.values())
        for r,channel,comp in itertools.product(values,channels,components):
            assert float(r[f"gas_{channel}_{comp}"])==-float(r[f"opposite_{channel}_{comp}"])
        source=np.array([math.fsum(float(r[f"gas_{ch}_{q}"]) for r in values for ch in channels)
                         for q in components])/si_per_radian
        now=snapshot(step,"step_exit")
        dh=now[1]-previous[1]
        dr=now[2]-previous[2]
        dw=now[3]-previous[3]
        delta=dh+source
        delta[[1,4]]+=dr
        delta[[2,3,4]]+=dw
        absolute,norm=residual(previous[0],now[0],delta)
        step_abs.append(absolute)
        step_norm.append(norm)
        source_entry=snapshot(step,"source_entry")
        source_exit=snapshot(step,"source_exit")
        rkl_exit=snapshot(step,"rkl_exit")
        d_rkl=np.zeros(5)
        d_rkl[[1,4]]=rkl_exit[2]-source_exit[2]
        a,n=residual(source_exit[0],rkl_exit[0],d_rkl)
        rkl_abs.append(a)
        rkl_norm.append(n)
        for prefix in ("legacy","remap"):
            if (step,prefix+"_after") not in records:
                continue
            # Legacy changed owners are sparse; unchanged owners contribute exactly zero.
            before_key=(step,prefix+"_before")
            if before_key not in records and prefix=="remap":
                before_key=(step,"entry")
            before=records[before_key]
            after=records[step,prefix+"_after"]
            assert before.keys()==after.keys()
            a,n=residual(sum_terms(before.values(),components),sum_terms(after.values(),components),np.zeros(5))
            remap.append(dict(step=step,label=prefix,abs=a.tolist(),norm=n.tolist()))
        a,n=residual(source_entry[0],source_exit[0],source)
        source_abs.append(a)
        source_norm.append(n)
        totals.append(delta)
        previous=now
    total=np.array([math.fsum(row[k] for row in totals) for k in range(5)])
    cumul_abs,cumul_norm=residual(start[0],now[0],total)
    terminal_time=float(records[(steps[-1],"step_exit")][0]["t_ns"])
    assert terminal_time==46.
    results=dict(steps=[steps[0],steps[-1]],terminal_time=terminal_time,outcome=outcome,
                 max_step_abs=np.max(step_abs,axis=0).tolist(),max_step_norm=np.max(step_norm,axis=0).tolist(),
                 cumulative_abs=cumul_abs.tolist(),cumulative_norm=cumul_norm.tolist(),
                 source_operator_max_abs=np.max(source_abs,axis=0).tolist(),
                 source_operator_max_norm=np.max(source_norm,axis=0).tolist(),
                 rkl_max_abs=np.max(rkl_abs,axis=0).tolist(),rkl_max_norm=np.max(rkl_norm,axis=0).tolist(),
                 remap=remap,bad_solid_tc=now[-1])
    for label,value,limit in (("step",np.max(step_norm),1e-10),("cumulative",max(cumul_norm),1e-6),
                              ("remap",max((max(row["norm"]) for row in remap),default=0),1e-12),
                              ("solid transport",now[-1],0)):
        if value>limit:
            fail.append((label,float(value),limit))
    if name=="legacy_control":
        changes=list(legacy_changes(folder,count))
        results["legacy_changes"]=changes
        for row in changes:
            if row["released"] and (row["stored"][0]>0 or row["stored"][4]>0):
                fail.append(("unfunded legacy release",row))
    else:
        parent=reference/name
        exact=["dbl.out","wall_epochs.log","data.0018.dbl"]+[f"source_ledger_{r}.csv" for r in range(count)]
        results["parent_identity"]={n:(folder/n).read_bytes()==(parent/n).read_bytes() for n in exact}
        if not all(results["parent_identity"].values()):
            fail.append(("parent identity",results["parent_identity"]))
        epochs=np.loadtxt(folder/"wall_epochs.log")
        if np.any(epochs[:,11:14]) or np.max(epochs[:,14])>1e-12:
            fail.append(("wall transaction counters or limit",))
    results["failures"]=fail
    (root/f"balance_{name}.json").write_text(json.dumps(results,indent=2))
    print(name,results["max_step_norm"],results["cumulative_norm"],len(fail),flush=True)
    return bool(fail)

if __name__=="__main__":
    name=sys.argv[1]
    raise SystemExit(collect(name,15 if name=="F_15" else 16))
