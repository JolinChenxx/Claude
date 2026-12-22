import difflib,json,shutil
from fixture_build_helpers import tools,gcc,compile,digest

def add(s,anchor,patch,before=False):
    if s.count(anchor)!=1:
        raise ValueError((anchor,s.count(anchor)))
    return s.replace(anchor,patch+anchor if before else anchor+patch)

manifest=json.loads((tools/"build.json").read_text())
for variant in ("combined","reference"):
  for layout in ("serial","mpi"):
    base=tools/f"{variant}_{layout}"
    dest=tools/f"closure_{variant}_{layout}"
    parent=manifest["builds"][variant][layout]["sha256"]
    assert digest(base/"pluto.exe")==parent
    shutil.copytree(base,dest,copy_function=shutil.copy2)
    diffs=[]
    def save(name,old,new):
        (dest/name).write_text(new,encoding="utf-8")
        diffs.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),f"{variant}/{name}",f"fixture/{name}"))
    name="lip_h2_sum.h"
    raw=(base/name).read_text()
    save(name,raw,(tools/"combined_fold_obs_mpi"/name).read_text())
    name="lip_glue.c"
    raw=(base/name).read_text(encoding="utf-8")
    s=add(raw,"  double inv_src = 0.0;",r"""
  FILE *closure=NULL;
  const char *initial_mass=getenv("LIP_CLOSURE_MASS");
  if (initial_mass) {
    char name[64];
    snprintf(name,sizeof name,"closure_%d.csv",prank);
    closure=fopen(name,"ab");
    if (!closure) QUIT_PLUTO(1);
    if (g_stepNumber==0 && parcel_count_next==0) {
      const double test_mass=strtod(initial_mass,NULL);
      parcel_count_next=3;
      for (int p=0; p<3; ++p) {
        parcel_launch_next[p]=t_SI-(p+1)*1.e-10;
        parcel_original_next[p]=test_mass;
        parcel_mass_next[p]=p==0 ? 1.e-42 : test_mass;
      }
      drop_done_next=3.*test_mass;
      parcel_budget_next[0]=drop_done_next;
      parcel_budget_next[1]=test_mass-1.e-42;
    }
    if (!prank) fprintf(closure,"call,%ld,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
      g_stepNumber,t_SI,dt_SI,LIP_LEN_SI,LIP_RHO_SI,LIP_PRS_SI,g_inputParam[DROP_VD],
      g_inputParam[DROP_A0],g_inputParam[DROP_RL],g_inputParam[DROP_LV],
      g_inputParam[DROP_TB],g_inputParam[DROP_TCAP],g_inputParam[COND_TB],g_inputParam[P_AMB],drop_done_next);
  }
""",True)
    s=add(s,'    h2_begin("par_W", 2*parcel_count_next);\n',r"""
    if (closure && !prank) {
      for (int p=0;p<parcel_count_next;p++) fprintf(closure,"launch,%ld,%d,%.17g,%.17g,%.17g\n",
        g_stepNumber,p,parcel_launch_next[p],parcel_original_next[p],parcel_mass_next[p]);
      JDOM_LOOP(j) fprintf(closure,"row,%ld,%d,%.17g,%.17g\n",
        g_stepNumber,j-JBEG,grid->x[JDIR][j],grid->dx[JDIR][j]);
    }
""")
    s=add(s,'        qfm_c[j][i] = K_c[j][i] = 0.0;\n',r"""
        if (closure) fprintf(closure,"input,%ld,%d,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g\n",
          g_stepNumber,grid->beg[IDIR]+i-IBEG-grid->gbeg[IDIR],j-JBEG,lip_solid_ij(grid,i,j),
          d->Vc[RHO][k][j][i],d->Vc[PRS][k][j][i],d->Vc[TRC][k][j][i],grid->x[IDIR][i],grid->dx[IDIR][i]);
""")
    a=next(line for line in s.splitlines(True) if "par_C[p] = (D >" in line)
    s=add(s,a,r"""
      if (closure && !prank) fprintf(closure,"coef,%ld,%d,%d,%.17g,%.17g,%.17g\n",
        g_stepNumber,p,par_j[p]-JBEG,par_a[p],D,par_C[p]);
""")
    a=next(line for line in s.splitlines(True) if "double sc = ok / dmd" in line)
    s=add(s,a,r"""
          if (closure) fprintf(closure,"limit,%ld,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
            g_stepNumber,grid->beg[IDIR]+i-IBEG-grid->gbeg[IDIR],j-JBEG,m,mY,E,pr,pz,transverse_momentum,dV,
            dmd,einj,ok,sc);
""")
    s=add(s,'      parcel_mass_next[p] -= e; parcel_budget_next[1] += e;\n',r"""
      if (closure && !prank) fprintf(closure,"debit,%ld,%d,%.17g,%.17g,%.17g\n",
        g_stepNumber,p,par_ev[p],e,parcel_mass_next[p]);
""")
    s=add(s,"  memcpy(B_par,parcel_budget_next,sizeof B_par);\n",r"""
  if (closure) {
    if (!prank) fprintf(closure,"inventory,%ld,%.17g,%.17g\n",g_stepNumber,parcel_budget_next[0],parcel_budget_next[1]);
    if (fclose(closure)) QUIT_PLUTO(1);
  }
""")
    save(name,raw,s)
    patch=dest/"closure.diff"
    patch.write_text("".join(diffs),encoding="utf-8")
    record=compile([gcc/"mingw32-make.exe","-j","1"],dest,"closure_build")
    record.update(parent=parent,diff_sha256=digest(patch))
    (dest/"build.json").write_text(json.dumps(record,indent=2))
    print(variant,layout,json.dumps(record),flush=True)
