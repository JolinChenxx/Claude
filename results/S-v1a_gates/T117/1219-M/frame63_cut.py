from pathlib import Path
import math
local=Path(__file__).parent
code=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
exec(code[:code.index("exe=build(")].replace('inherited_stencils")','frame63_cut_v2")'))
seed=Path("D:/sim_runs/T116/f_1219h/F_16_64ns")
bits=r"""
static void frame63_bits(double x)
{
  unsigned long long u;
  memcpy(&u, &x, sizeof u);
  printLog(" %016llx", u);
}
"""
observe=r"""
      if (g_stepNumber >= 26668 && g_dir == IDIR &&
          grid->beg[JDIR]+g_j-JBEG-grid->gbeg[JDIR] == 10) {
        for (int face = 19; face <= 22; ++face) {
          int f = face + IBEG + grid->gbeg[IDIR] - grid->beg[IDIR];
          if (f < nbeg-1 || f > nend) continue;
          const double flags = (double)sweep.flag[f];
          printLog("T117_FRAME63 %ld %d %d", g_stepNumber, g_intStage, face);
          frame63_bits(g_time);
          frame63_bits(dt);
          frame63_bits(flags);
          frame63_bits((double)sweep.flag[f+1]);
          for (int n=0; n<NVAR; ++n) {
            frame63_bits(sweep.stateL.v[f][n]);
            frame63_bits(sweep.stateR.v[f][n]);
            frame63_bits(sweep.stateL.u[f][n]);
            frame63_bits(sweep.stateR.u[f][n]);
            frame63_bits(sweep.flux[f][n]);
          }
          frame63_bits(sweep.press[f]);
          printLog("\n");
        }
      }
"""
init="  Initialize (&data, &runtime, grd, &cmd_line);"
ownership=r"""
  printLog("T117_OWNER %d %d %d %d %d %.17g %.17g\n", prank,
           grd->beg[IDIR]-grd->gbeg[IDIR], grd->end[IDIR]-grd->gbeg[IDIR],
           grd->beg[JDIR]-grd->gbeg[JDIR], grd->end[JDIR]-grd->gbeg[JDIR],
           grd->xl[IDIR][IBEG], grd->xr[IDIR][IEND]);
"""
exe=build("frame63_observer_v2",[("main.c",init,init+ownership),
    ("update_stage.c",'#include "pluto.h"','#include "pluto.h"\n'+bits),
    ("update_stage.c",anchor,anchor+observe)])
env["LIP_SOURCE_AUDIT"]="1"
env["LIP_SOURCE_AUDIT_SITES"]="9.75,0.125;10.25,0.125;31.25,0.625;12.75,4.625"
def run_case(label, ranks, preflight=False):
    d=root/label
    d.mkdir()
    shutil.copytree(seed/"lip_tables",d/"lip_tables")
    ini,count=re.subn(r"(?m)^tstop\s+\S+","tstop 62.507",(seed/"pluto.ini").read_text())
    assert count==1
    (d/"pluto.ini").write_text(ini)
    if not preflight:
        for name in ("data.0025.dbl","grid.out","restart.out","wall_epochs.log"):
            shutil.copy2(seed/name,d/name)
        rows=(seed/"dbl.out").read_text().splitlines()
        (d/"dbl.out").write_text("\n".join(line for line in rows if int(line.split()[0])<=25)+"\n")
    args=["-maxsteps","0","-no-write"] if preflight else ["-restart","25"]
    run([mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1",*args],d,d/"stdout.log",ranks)
    return d
def read(d, ranks, prefix):
    return {rank:[line.split()[1:] for line in (d/f"pluto.{rank}.log").read_text().splitlines()
                  if line.startswith(prefix+" ")] for rank in range(ranks)}
def bounds(d,ranks):
    return [rows[0] for rows in read(d,ranks,"T117_OWNER").values()]
pre=run_case("decomp_9",9,True)
owners=bounds(pre,9)
(root/"ownership.json").write_text(json.dumps(owners,indent=2))
assert all(row[3:5]==["0","269"] for row in owners),owners
assert {(int(row[1]),float(row[5])) for row in owners} >= {(21,10.5)},owners
assert {(int(row[2]),float(row[6])) for row in owners} >= {(20,10.5)},owners
print("Verified 9x1 cut at r=10.5 with full axial columns",flush=True)
shared=run_case("shared_9",9)
local_case=run_case("local_16",16)
f=lambda s: struct.unpack(">d",bytes.fromhex(s))[0]
results={}
for label,d,ranks in (("shared",shared,9),("local",local_case,16)):
    selected={}
    for owner,rows in read(d,ranks,"T117_FRAME63").items():
        for step,stage,face,*v in rows:
            if int(step)!=26669:
                continue
            selected.setdefault((stage,face),[]).append((owner,v))
    for stage in ("1","2"):
        data=selected[(stage,"20")]
        assert len(data)==(2 if label=="shared" else 1),data
        for owner,v in data:
            assert f(v[0])>=62.5 and all(int(f(x))&32 for x in v[2:4]),(owner,v)
            assert v[4:-1:5]==v[5:-1:5] and v[6:-1:5]==v[7:-1:5],v
            assert all(math.isfinite(f(x)) for x in v),v
        assert all(v==data[0][1] for _,v in data),data
    epochs=[line.split() for line in (d/"wall_epochs.log").read_text().splitlines() if line.startswith("26669 ")]
    assert any(row[1:4]==["62.501157908087841","63","8"] and row[-1]=="1" for row in epochs),epochs
    results[label]={"records":{"/".join(k):v for k,v in selected.items()},"epoch":epochs}
(root/"face_results.json").write_text(json.dumps(results,indent=2))
print("PASS both frame-63 owners have bitwise identical scratch and flux in both RK stages",flush=True)
