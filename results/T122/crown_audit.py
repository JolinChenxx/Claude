import json, re
from pathlib import Path
import numpy as np
import yaml
from input_audit import raw, seed, runs, sha, write
from lipsim.io.pluto import read_grid, read_index, read_snapshot

base=raw/"T077"
t077={
 "it11":"pe2_thin_G0wr/it11","it12":"pe2_thin_G0wr/it12","it13":"pe2_thin_G0wr/it13",
 "it12b":"pe2_thin_G0wr_r25/it12","it12c":"pe2_thin_G0wr_r36/it12",
 "it13b":"pe2_thin_G0wr_r25/it13","it13c":"pe2_thin_G0wr_r36_retry1/it13",
 "it14":"pe2_thin_G0wr_r36_retry1/it14","it14b":"it14b_r1/pe2_thin_G0wr_r25/it14",
 "it15":"pe2_thin_G0wr_r25/it15","it16":"pe2_thin_G0wr_r25/it16"}
members={f"T077 {k}":base/v for k,v in t077.items()}
members.update({f"T078 {k}":seed.parent/k for k in ("it14","it15","it16","it17")})
members.update({f"T081 {k}":seed.parent/k/"it17" for k in ("it17_a0125","it17_a050")})
members.update({f"T081 {k}":raw/f"T081_{k}/pe2_thin_G0wr_v1x9_r3/it16" for k in ("a0125_r2","a050_r2")})
members.update({f"T083 {k}":runs[k] for k in ("it15_obs","eps","eps13")})
members.update({f"T089 {k}":runs[k] for k in ("np8","np32")})
for family,paths in (("T087",(raw/"T087").glob("*/pluto.ini")),("T060",(raw/"T060").glob("*/*/pluto.ini")),
                     ("T120",(raw/"T120/low_pe2_thin_G0wr_v1x9").glob("*/pluto.ini"))):
    for p in paths:
        members[f"{family} {p.parent.parent.name if family=='T060' else p.parent.name}"]=p.parent

def ini(run):
    return {m[1]:m[2] for m in re.finditer(r"(?m)^(CROWN_ON|CROWN_W|CROWN_TB)\s+(\S+)",(run/"pluto.ini").read_text())}

job_records=[]
for p in raw.glob("*/job.json"):
    try:
        job_records.append((p,json.loads(p.read_text(encoding="utf-8-sig"))))
    except (UnicodeError,ValueError):
        continue
jobs=dict(T077={"it11":"T077_pe2_thin_it11","it12c":"T077_it12c","it15":"T077_it15","it16":"T077_it16","it12b":"T077_it12b_hedge","it13b":"T077_it13b_from_hedge","it13c":"T077_it13c_retry1",
               "it14b":"T077_it14b_r1","it14":"T077_it14c","it12":"T077_it12_primary","it13":"T077_it13_primary"})
fallback={"T078":"T078_picard_r3","T081":"","T087":"","T089":"","T060":""}
rows={}
for label,run in members.items():
    family,key=label.split()
    path=run/"lip_tables/crown.txt"
    meta=json.loads((run/"source/source_meta.json").read_text()) if (run/"source/source_meta.json").exists() else {}
    case=meta.get("case")
    record=run/"convergence_check.json"
    records=json.loads(record.read_text(encoding="utf-8-sig")) if record.exists() else []
    record=next((x for x in (records if isinstance(records,list) else [records]) if str(x.get("dir","")).replace("\\","/").lower()==run.as_posix().lower()),{})
    jobid=jobs.get(family,{}).get(key) or (f"{family}_{key}" if family!="T078" else fallback["T078"])
    if family=="T089": jobid=f"T089_{key}_radial"
    job=next((v for p,v in job_records if v.get("id")==jobid),{})
    casepath=Path(record.get("case") or "")
    if not casepath.is_file() and case:
        casepath=Path(f"D:/sim_tools/T078_fix_91561/configs/cases/{case}.yaml")
    if (run/"case.yaml").is_file():
        casepath=run/"case.yaml"
    mode=None
    if casepath.is_file():
        mode=(yaml.safe_load(casepath.read_text(encoding="utf-8")) or {}).get("target",{}).get("crater_collimation")
    if family=="T083":
        script={"eps":"T083_stage_eps.py","eps13":"T083_stage_eps13.py","it15_obs":"copy of it15 inputs (T083 observer replay)"}[key]
    elif family=="T089":
        script="copy of it15 inputs (input_copy_manifest.json)"
    elif family=="T120":
        script={"it0":"stage_b.py","it1_a050":"it1_a050.py","it2_a050":"it2_a050_retry.py","it2_a025":"it2_a025.py"}.get(key)
    elif family=="T060":
        script="python -m lipsim.batch (T060 x4/xc4/xg4 batch job records)"
    elif label=="T077 it12c":
        script="python -m lipsim.batch (T077_it12c job record)"
    elif family=="T087" and key.startswith("restart"):
        script=f"prepare_T087_{key}.py (inputs from ref60)"
    else:
        hits=re.findall(r"[\w.-]+\.py",job.get("cmd",""))
        script=hits[0] if hits else ("lipsim.batch (case record; wrapper unverified)" if record else "unverified")
    if label=="T120 it0" and mode is None:
        case_config=json.loads(Path("results/T120/stage_B/resolved_inputs.json").read_text())
        mode=case_config["case"].get("target",{}).get("crater_collimation")
    rows[label]=dict(run=str(run),sha256=sha(path) if path.exists() else None,
                     max_height_um=float(np.loadtxt(path,ndmin=2)[:,1].max()) if path.exists() else None,
                     flags=ini(run),crater_present=(run/"lip_tables/crater.txt").exists(),case=case,
                     case_path=str(casepath) if casepath.is_file() else None,crater_collimation=mode,
                     staging=script,job=job or None,run_record=record or None)

eps=runs["eps"]
g=read_grid(eps/"grid.out")
c=np.loadtxt(eps/"lip_tables/crown.txt")
d=np.loadtxt(eps/"lip_tables/crater.txt")
evidence=[]
for n,t,_,_ in read_index(eps/"dbl.out"):
    if not (32<=t<=180) or not (eps/f"data.{n:04d}.dbl").is_file():
        continue
    D,R=[np.interp(t,d[:,0],d[:,j]) for j in (1,2)]
    H=np.interp(t,c[:,0],c[:,1])
    ring=(g.x1>=R)&(g.x1<R+np.maximum(D,np.diff(g.x1_edges)))
    extension=ring[None,:]&(g.x2[:,None]>=D)&(g.x2[:,None]<D+H)
    if not extension.any():
        continue
    s=read_snapshot(eps,n,g).vars
    if "T" not in s:
        continue
    rest=np.isclose(s["T"],293.15,atol=.02,rtol=0)&(s["vx1"]==0)&(s["vx2"]==0)
    ii=np.argwhere(extension&rest)
    evidence.append(dict(dump=n,time_ns=t,crown_height_um=float(H),crater_depth_um=float(D),
                         crater_radius_um=float(R),extension_cells=int(extension.sum()),
                         cold_rest_cells=len(ii),
                         examples=[[float(g.x1[i]),float(g.x2[j]),float(s["T"][j,i])] for j,i in ii[-3:]]))
write("E.json",dict(runs=rows,eps_wall_evidence=evidence))


