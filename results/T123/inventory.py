import csv,hashlib,json,re
from pathlib import Path
root=Path("D:/sim_runs")
out=Path("results/T123")
rows=[]
for family in ("T107","T109","T112","T117"):
    for idx in sorted((root/family).rglob("dbl.out")):
        p=idx.parent
        parsed=[]
        for line in idx.read_text(errors="replace").splitlines():
            v=line.split()
            if len(v)>=6 and v[0].isdigit():
                parsed.append((int(v[0]),float(v[1])))
        if not parsed:
            continue
        have=[(n,t) for n,t in parsed if (p/f"data.{n:04d}.dbl").is_file()]
        close={}
        for goal in (178,228,328):
            nearest=min(have,key=lambda a:abs(a[1]-goal),default=None)
            close[str(goal)]=nearest if nearest and abs(nearest[1]-goal)<=1.26 else None
        build=None
        for path in (p/"launch.json",p.parent/"launch.json"):
            if path.exists():
                launch=json.loads(path.read_text(encoding="utf-8-sig"))
                files=re.findall(r'[^"]*?pluto[^"]*?\.exe',json.dumps(launch),re.I)
                if files:
                    build=files[0].replace("\\\\","\\")
                    break
        tables={}
        for name in ("eos.bin","opt.bin","pop.bin"):
            f=p/"lip_tables"/name
            if f.exists():
                with f.open("rb") as stream:
                    tables[name]=hashlib.file_digest(stream,"sha256").hexdigest()
        rows.append(dict(family=family,run=str(p.relative_to(root)),build=build,
                         table_hashes=tables,last_indexed_ns=parsed[-1][1],
                         last_present_ns=have[-1][1] if have else None,requested=close))
(out/"moving_wall_candidates.json").write_text(json.dumps(rows,indent=2)+"\n")
