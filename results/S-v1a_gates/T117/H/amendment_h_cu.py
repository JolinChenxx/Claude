from pathlib import Path
import json
import numpy as np
from amendment_h_table import ROOT, sha

local=Path(__file__).parent
text=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
exec(text[:text.index("exe=build(")].replace('inherited_stencils")','amendment_h_cu")'))
cover="    if (!(OLDGAS(c0) && !NEWGAS(c0))) continue;"
release="    if (gd[g] == 0) { made[c] = 1; lip_wall_tx[2] += 1.0; continue; }"
cover_log=r'''
    if (prank==0)
      printLog("H_REMAP_CU %ld %.17g cover %d %d %.17g\n",(long)g_stepNumber,g_time,
               ig,jg,Q[(size_t)TRC*NC+c0]);
'''
release_log=r'''
      if (prank==0 && !OLDGAS(c))
        printLog("H_REMAP_CU %ld %.17g release %d %d %.17g\n",(long)g_stepNumber,g_time,
                 ig,jg,gq[(size_t)g*NVAR+TRC]/gv[g]*V[c]);
'''
exe=build("amendment_h_cu_observer",[("wall_move.c",cover,cover+cover_log),
                                    ("wall_move.c",release,release+release_log)])
parent=ROOT/"diagnostic_writer_46"
dest=root/"cu_switch_dump8"
dest.mkdir()
shutil.copytree(ROOT/"inputs",dest/"lip_tables")
for f in ("data.0008.dbl","grid.out","restart.out","wall_epochs.log"):
    src=parent/f
    if f=="wall_epochs.log":
        # Read only complete epoch records from the live append-only writer.
        content=src.read_bytes()
        (dest/f).write_bytes(content[:content.rfind(b"\n")+1])
    else:
        expected=sha(src)
        shutil.copy2(src,dest/f)
        assert sha(dest/f)==expected==sha(src),f
lines=(parent/"dbl.out").read_text().splitlines()
(dest/"dbl.out").write_text("\n".join(line for line in lines if int(line.split()[0])<=8)+"\n")
ini,n=re.subn(r"(?m)^tstop\s+\S+","tstop 21.21",(parent/"pluto.ini").read_text())
assert n==1
(dest/"pluto.ini").write_text(ini)
env["LIP_SOURCE_AUDIT"]="1"
run([mpi,"-n","16",str(exe),"-dec","16","1","-restart","8"],dest,dest/"stdout.log",16)

def epochs(case):
    return {int(row[0]):[float(x) for x in row] for line in (case/"wall_epochs.log").read_text().splitlines()
            if len(row:=line.split())==25 and row[-1]=="1" and 274<=int(row[0])<=369}
baseline,observed=epochs(parent),epochs(dest)
assert baseline.keys()==observed.keys()
assert all(baseline[k]==observed[k] for k in baseline)
source_prefix=all((parent/f"source_ledger_{r}.csv").read_text().splitlines()[0]
                  ==(dest/f"source_ledger_{r}.csv").read_text().splitlines()[0] for r in range(16))
assert source_prefix
rows=[]
for line in (dest/"pluto.0.log").read_text().splitlines():
    if line.startswith("H_REMAP_CU "):
        _,step,t,kind,i,j,cu=line.split()
        rows.append(dict(step=int(step),time=float(t),kind=kind,ig=int(i),jg=int(j),cu=float(cu)))
assert all(any(row["step"]%2==parity and row["kind"]==kind and row["cu"]>0 for row in rows)
           for kind in ("cover","release") for parity in (0,1)),rows
(root/"cu_remap.json").write_text(json.dumps(dict(rows=rows,epochs=len(baseline)),indent=2))
print("PASS direct nonzero Cu cover and release in both parities",flush=True)
