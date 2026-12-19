from pathlib import Path
import json, re, shutil, struct, subprocess, time, hashlib
from datetime import datetime
import numpy as np

tools=Path(__file__).parent
bootstrap=Path(r"D:/sim_tools/T116/g6c2_refine.py").read_text()
exec(bootstrap[:bootstrap.index("build = tools/")])
root=Path(r"D:/sim_runs/T117/shared_v2")
root.mkdir()
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
base=Path(r"D:/sim_runs/T115/active_fixed")
coord=(np.arange(32)+0.5)/32

def admit(count):
    while True:
        active=subprocess.check_output([ps,"-NoProfile","-Command",
            "(Get-ScheduledTask -TaskName 'PlasmaPlume-T114-*' | Where-Object State -eq Running).Count"],text=True).strip()
        now=datetime.now()
        total,busy=host_busy()
        if active in ("","0") and not (now.date().isoformat()=="2026-12-20" and now.hour==12 and now.minute<15) and busy+count<=.9*total:
            return busy+count
        time.sleep(15)

def edit(path, old, new):
    source=path.read_text()
    assert source.count(old)==1,(path,old)
    path.write_text(source.replace(old,new))

def run(command, directory, logfile, count):
    projected=admit(count)
    with logfile.open("wb") as log:
        proc=subprocess.Popen(command,cwd=directory,env=env,stdout=log,stderr=subprocess.STDOUT)
        print(f"{directory.name} PID={proc.pid} projected={projected:.2f}",flush=True)
        rc=proc.wait()
    (directory/"outcome.json").write_text(json.dumps({"pid":proc.pid,"exit_code":rc}))
    if rc:
        raise SystemExit(f"{directory.name}: exit {rc}")

for key in list(env):
    if key.startswith(("LIP_","T113_","T116_")):
        env.pop(key)

audit=r"""
      for (int f=nbeg-1; f<=nend; ++f) {
        int both=sweep.flag[f] & sweep.flag[f+1] & FLAG_INTERNAL_BOUNDARY;
        int transverse=g_dir==IDIR ? grid->beg[JDIR]+g_j-JBEG-grid->gbeg[JDIR]
                                  : grid->beg[IDIR]+g_i-IBEG-grid->gbeg[IDIR];
        int face=grid->beg[g_dir]+f-nbeg-grid->gbeg[g_dir];
        printLog("T117_FACE %d %d %d %d %d %d",g_stepNumber,g_intStage,g_dir,face,transverse,!!both);
        for (int n=0;n<NVAR;n++) {
          t117_bits(sweep.stateL.v[f][n]);
          t117_bits(sweep.stateR.v[f][n]);
          t117_bits(sweep.flux[f][n]);
        }
        t117_bits(sweep.press[f]);
        t117_bits(Dts->cmax[f]);
        printLog("\n");
      }
"""
bits=r"""
static void t117_bits(double value) {
  uint64_t bits; memcpy(&bits,&value,sizeof bits);
  printLog(" %08x%08x",(unsigned)(bits>>32),(unsigned)bits);
}
"""
builds={}
for variant in ("fill","control"):
    dest=tools/f"shared_v2_{variant}"
    dest.mkdir()
    for f in (tools/"mpi").iterdir():
        if f.suffix in (".c",".h",".o") or f.name=="makefile":
            shutil.copy2(f,dest/f.name)
    edit(dest/"split_source.c","  LipSource (d, dt, Dts, grid);","  /* Source-free inactive-face fixture. */")
    update=dest/"update_stage.c"
    edit(update,'#include "pluto.h"','#include "pluto.h"\n'+bits)
    anchor="        lip_wall_flux (&sweep, nbeg-1, nend, dt, grid);\n      }"
    edit(update,anchor,anchor+audit)
    anchor="    Dts->invDt_hyp /= (double)(INCLUDE_IDIR + INCLUDE_JDIR + INCLUDE_KDIR);"
    edit(update,anchor,anchor+r'''
    printLog("T117_DT %d",g_stepNumber);
    t117_bits(Dts->invDt_hyp);
    printLog("\n");
''')
    changed=["split_source","update_stage"]
    if variant=="control":
        edit(dest/"plm_states.c","  int inactive_ready = 0;","  int inactive_ready = 0;\n  if (0)")
        changed.append("plm_states")
    for stem in changed:
        (dest/f"{stem}.o").unlink(missing_ok=True)
    run([str(gcc/"mingw32-make.exe"),"-j","1"],dest,dest/"build.log",1)
    builds[variant]=dest/"pluto.exe"
    print(variant,hashlib.sha256(builds[variant].read_bytes()).hexdigest(),flush=True)

def fixture(label, dec, pair, variant):
    dest=root/label
    dest.mkdir()
    shutil.copytree(base/"lip_tables",dest/"lip_tables",ignore=shutil.ignore_patterns("wall.bin","crater.txt"))
    ini=(base/"pluto.ini").read_text()
    for axis in (1,2):
        ini=re.sub(rf"(?m)^X{axis}-grid.*$",f"X{axis}-grid 1 0.0 32 u 1.0",ini)
    ini=re.sub(r"(?m)^tstop\s+\S+","tstop 2e-5",ini)
    assert re.search(r"(?m)^SRC_ON\s+0\s*$",ini)
    (dest/"pluto.ini").write_text(ini)
    empty=np.zeros((32,32),dtype=np.uint8)
    mask=empty.copy()
    for i,j in pair:
        mask[j,i]=1
    zeros=np.zeros((32,32),dtype="<f4").tobytes()
    header=struct.pack("<8s4i2d",b"SV1AWAL2",2,3,32,32,0.,1e-5)+coord.astype("<f8").tobytes()*2
    (dest/"lip_tables/wall.bin").write_bytes(header+empty.tobytes()+zeros*2+(mask.tobytes()+zeros*2)*2)
    ranks=dec[0]*dec[1]
    run([mpi,"-n",str(ranks),str(builds[variant]),"-dec",*map(str,dec),"-maxsteps","2"],dest,dest/"stdout.log",ranks)
    rows=[]
    for rank in range(ranks):
        rows.append([line.split() for line in (dest/f"pluto.{rank}.log").read_text().splitlines()
            if line.startswith(("T117_FACE ","T117_DT "))])
    assert all(rows)
    return rows

summary={}
for axis,name,cut,pair in ((0,"radial",(2,1),((15,10),(16,10))),
                           (1,"axial",(1,2),((10,15),(10,16)))):
    shared=fixture(name+"_shared",cut,pair,"fill")
    local=fixture(name+"_local",(1,1),pair,"fill")
    target=str(pair[0][1-axis])
    scratch=[]
    for owner in shared+local:
        selected=[row for row in owner if row[:2]==["T117_FACE","1"] and
                  row[3:7]==[str(axis),"15",target,"1"]]
        assert [row[2] for row in selected]==["1","2"],(name,selected)
        states=[row[7:-2] for row in selected]
        for values in states:
            left=values[0::3]
            assert left==values[1::3]
            assert all(np.isfinite(struct.unpack(">d",bytes.fromhex(v))[0]) for v in left)
            assert all(struct.unpack(">d",bytes.fromhex(left[n]))[0]>0 for n in (0,4))
        scratch.append(states)
    assert scratch[0]==scratch[1]==scratch[2],name
    fill=fixture(name+"_isolated_fill",cut,(pair[0],),"fill")
    control=fixture(name+"_isolated_control",cut,(pair[0],),"control")
    assert all(row[6]=="0" for owner in fill for row in owner if row[0]=="T117_FACE")
    assert fill==control,name
    summary[name]={"shared_and_local_both_stages":True,"flux_rows":sum(row[0]=="T117_FACE" for owner in fill for row in owner),
                   "inverse_dt_rows":sum(row[0]=="T117_DT" for owner in fill for row in owner),
                   "scratch":scratch[0]}
    assert summary[name]["inverse_dt_rows"]
    (root/"summary.json").write_text(json.dumps(summary,indent=2))
    print(name,"PASS",flush=True)
