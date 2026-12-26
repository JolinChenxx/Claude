import difflib,hashlib,json,os,shutil,subprocess,time
from pathlib import Path

tools=Path("D:/sim_tools/T123")
base=Path("D:/sim_tools/pluto_lip/build_v1x9/mpi")
dest=tools/"dump18_observer"
gcc=Path("C:/Program Files/ANSYS Inc/v261/SCADE Rapid Prototyper/contrib/Msys64/mingw64/bin")
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue=Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
shutil.copytree(base,dest,copy_function=shutil.copy2)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def inject(s,a,b,before=False,count=1):
    assert s.count(a)==count,(a,s.count(a))
    return s.replace(a,b+a if before else a+b)
patch=[]
def save(name,old,new):
    (dest/name).write_text(new,encoding="utf-8")
    patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),f"v1x9/{name}",f"observer/{name}"))
name="t123_diag.h"
save(name,"",r"""
#ifndef T123_DIAG_H
#define T123_DIAG_H
static int t123_window(void) {
  return g_stepNumber >= 16858 && g_stepNumber <= 16861;
}
static int t123_cell(Grid *g, int i, int j) {
  return t123_window() && g->x[IDIR][i]==8.75 && g->x[JDIR][j]==1.375;
}
static FILE *t123_file(void) {
  static FILE *out;
  if (!out) {
    char name[64];
    snprintf(name,sizeof name,"t123_trace_%d.csv",prank);
    out=fopen(name,"ab");
    if (!out) QUIT_PLUTO(1);
  }
  return out;
}
#endif
""")
name="rkl.c"
raw=(base/name).read_text(encoding="utf-8")
s=inject(raw,'#include "pluto.h"\n','#include "t123_diag.h"\n')
convert="  ConsToPrim3D(Y_jm1, d->Vc, d->flag, &box, grid);"
assert s.count(convert)==2
pre=r"""
  DOM_LOOP(k,j,i) if(t123_cell(grid,i,j)) {
    FILE *out=t123_file();
    double *U=Y_jm1[k][j][i];
    fprintf(out,"pre-c2p,%ld,%d,%.17g,%.17g,%u",g_stepNumber,g_intStage,g_time,tau,(unsigned)d->flag[k][j][i]);
    for(int q=0;q<NVAR;q++) fprintf(out,",%.17g",U[q]);
    fprintf(out,"\n");fflush(out);
  }
"""
post=r"""
  DOM_LOOP(k,j,i) if(t123_cell(grid,i,j)) {
    FILE *out=t123_file();
    fprintf(out,"post-c2p,%ld,%d,%.17g,%.17g,%u",g_stepNumber,g_intStage,g_time,tau,(unsigned)d->flag[k][j][i]);
    for(int q=0;q<NVAR;q++) fprintf(out,",%.17g",Y_jm1[k][j][i][q]);
    for(int q=0;q<NVAR;q++) fprintf(out,",%.17g",d->Vc[q][k][j][i]);
    fprintf(out,"\n");fflush(out);
  }
"""
s=s.replace(convert,pre+convert+post)
s=inject(s,"      Y_jm1[k][j][i][nv] = Y_jm2[k][j][i][nv] + mu_tilde_j*tau*MY_0[k][j][i][nv];",r"""
      if (t123_cell(grid,i,j) && (nv==ENG || nv==TRC)) {
        FILE *out=t123_file();
        fprintf(out,"rkl-first,%ld,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g\n",
          g_stepNumber,g_intStage,nv,Y_jm2[k][j][i][nv],mu_tilde_j,tau,MY_0[k][j][i][nv],Y_jm1[k][j][i][nv]);
        fflush(out);
      }
""")
s=inject(s,"        Y                  = mu_j*Y_jm1[k][j][i][nv] + nu_j*Y_jm2[k][j][i][nv];",r"""
        if (t123_cell(grid,i,j) && (nv==ENG || nv==TRC)) {
          FILE *out=t123_file();
          fprintf(out,"rkl-operands,%ld,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
            g_stepNumber,g_intStage,nv,Y_jm1[k][j][i][nv],Y_jm2[k][j][i][nv],d->Uc[k][j][i][nv],
            mu_j,nu_j,mu_tilde_j,gamma_j,tau,MY_jm1[k][j][i][nv],MY_0[k][j][i][nv]);
          fflush(out);
        }
""",True)
save(name,raw,s)
name="tc_rhs.c"
raw=(base/name).read_text(encoding="utf-8")
s=inject(raw,'#include "pluto.h"\n','#include "t123_diag.h"\n')
for d,index in enumerate(("i","j")):
    anchor=f"      dU[k][j][i][nv] += dtdV*(fA[{index}] - fA[{index}-1]);"
    p=r"""
      if(t123_cell(grid,i,j) && (nv==ENG || nv==TRC)) {
        FILE *out=t123_file();
        fprintf(out,"face-rhs,%ld,%d,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
          g_stepNumber,g_intStage,g_dir,nv,sweep.tc_flux[IDX-1][nv],sweep.tc_flux[IDX][nv],
          fA[IDX-1],fA[IDX],dtdV,dU[k][j][i][nv]);
        fflush(out);
      }
""".replace("IDX",index)
    s=inject(s,anchor,p)
save(name,raw,s)
(dest/"observer.diff").write_text("".join(patch),encoding="utf-8")
while True:
    total,busy=host_busy()
    if busy+1<=.9*total:break
    time.sleep(15)
env=os.environ.copy()
env["PATH"]=str(gcc)+os.pathsep+env["PATH"]
with (dest/"build.log").open("wb") as log:
    proc=subprocess.Popen([gcc/"mingw32-make.exe","-j","1"],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
    print("diagnostic build",proc.pid,busy+1,total,flush=True)
    assert proc.wait()==0
(dest/"build.json").write_text(json.dumps(dict(pid=proc.pid,parent_sha256=sha(base/"pluto.exe"),
    exe_sha256=sha(dest/"pluto.exe"),mappers_sha256=sha(dest/"mappers.o"),
    parent_mappers_sha256=sha(base/"mappers.o"),observer_sha256=sha(dest/"observer.diff")),indent=2))
