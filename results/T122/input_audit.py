import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from lipsim.tables.build import read_bin

out = Path(__file__).parent
raw = Path("D:/sim_runs")
seed = raw / "T078/pe2_thin_G0wr_v1x9_r3/it15"
runs = dict(it15=seed, it15_obs=raw/"T083/it15_obs", eps=raw/"T083/it15_eps",
            eps13=raw/"T083/it15_eps13", np8=raw/"T089/np8", np32=raw/"T089/np32")
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def stats(a, b, axes=None):
    if a.shape != b.shape:
        return dict(shapes=[a.shape,b.shape], status="different shapes")
    d=np.abs(b-a)
    rel=np.divide(d,np.abs(a),out=np.zeros_like(d),where=a!=0)
    def location(index):
        return dict(index=index, base=float(a[index]), other=float(b[index]),
                    coordinates={k:[float(v[i]),float(w[i])] for i,(k,(v,w)) in enumerate(axes.items())} if axes else None)
    ij=np.unravel_index(np.argmax(d),d.shape)
    ir=np.unravel_index(np.argmax(rel),rel.shape)
    return dict(max_abs=float(d[ij]),max_rel_nonzero_base=float(rel[ir]),
                changed_zero_reference=int(np.count_nonzero((a==0)&(d!=0))),
                max_abs_at=location(ij), max_rel_at=location(ir))

def table(p,q):
    if p.suffix==".bin":
        aa,af=read_bin(p)
        ba,bf=read_bin(q)
        axes={k:(aa[k],ba[k]) for k in aa.keys() & ba.keys()}
        return dict(axes={k:stats(*v) for k,v in axes.items()},
                    fields={k:stats(af[k],bf[k],axes if list(aa)==list(ba) else None) for k in af.keys() & bf.keys()},
                    missing=sorted((aa.keys()^ba.keys())|(af.keys()^bf.keys())))
    a,b=(np.loadtxt(f,ndmin=2) for f in (p,q))
    return {f"column_{i}":stats(a[:,i],b[:,i]) for i in range(min(a.shape[1],b.shape[1]))}

def inspect(label,run):
    files=[run/k for k in ("pluto.ini","definitions.h","grid.out","pluto.exe")]
    files.extend(p for folder in ("source","lip_tables") for p in (run/folder).rglob("*") if p.is_file())
    hashes={str(p.relative_to(run)).replace("\\","/"):sha(p) if p.is_file() else None for p in files}
    differences={}
    for p in (run/"lip_tables").glob("*"):
        q=seed/"lip_tables"/p.name
        if q.is_file() and sha(q)!=sha(p):
            differences[p.name]=table(q,p)
    ini=run/"pluto.ini"
    lines=lambda p:p.read_text().splitlines(keepends=True)
    diff="".join(difflib.unified_diff(lines(seed/"pluto.ini"),lines(ini),fromfile="it15",tofile=label))
    jobs={}
    for p in raw.glob("*/job.json"):
        rec=json.loads(p.read_text(encoding="utf-8-sig",errors="replace")) if p.name=="job.json" else {}
        if str(run).lower().replace("/","\\") in str(rec.get("cmd","")).lower():
            jobs[str(p)]=rec
    return dict(path=str(run),hashes=hashes,tables=differences,ini_diff=diff,jobs=jobs,
                source_meta=json.loads((run/"source/source_meta.json").read_text()) if (run/"source/source_meta.json").exists() else None)

def write(name,value):
    (out/name).write_text(json.dumps(value,indent=2,default=int,allow_nan=False)+"\n")
if __name__=="__main__":
    if "--zero" in sys.argv:
        write("B.json",inspect("alpha0",raw/"T122_audit/alpha0"))
    else:
        result={k:inspect(k,v) for k,v in runs.items()}
        for key in ("eps","eps13"):
            other=result[key]
            other["staging_recipe_sha256"]=sha(Path(f"D:/sim_tools/T083_stage_{key}.py"))
        build=Path("D:/sim_tools/T078_fix_91561")
        result["staging_tree"]={k:subprocess.check_output(["git","-C",str(build),"rev-parse",k],text=True).strip() for k in ("HEAD","HEAD^{tree}")}
        for fname in ("src/lipsim/target/build.py","src/lipsim/target/model.py","src/lipsim/batch.py","configs/cases/v1rsxgpe2_pr_high.yaml","results/run_registry.csv"):
            result["staging_tree"][fname]=sha(build/fname)
        for key,run in runs.items():
            build_name = "build_v1x9" if key == "it15" else "build_v1x9o"
            mpi = Path("D:/sim_tools/pluto_lip") / build_name / "mpi"
            result[key]["build_path_snapshot"] = {name:dict(path=str(mpi/name),sha256=sha(mpi/name))
                                                   for name in ("pluto.exe","definitions.h")}
            result[key]["source_hash_differences"] = [name for name,value in result[key]["hashes"].items()
                if result["it15"]["hashes"].get(name)!=value]
        ratios={}
        def compare(a,b,where):
            if "max_abs" in a and "max_abs" in b:
                ratios[where]=dict(eps=a["max_abs"],eps13=b["max_abs"],
                    ratio=a["max_abs"]/b["max_abs"] if b["max_abs"] else None)
            else:
                for k in sorted(a.keys() & b.keys()):
                    if isinstance(a[k],dict) and isinstance(b[k],dict):
                        compare(a[k],b[k],f"{where}/{k}")
        compare(result["eps"]["tables"],result["eps13"]["tables"],"lip_tables")
        result["epsilon_ratios"]=ratios
        write("A.json",result)

