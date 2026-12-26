import difflib,json,shutil
from fixture_build_helpers import tools,gcc,compile,digest

def add(source,anchor,text,before=False):
    assert source.count(anchor)==1,anchor
    return source.replace(anchor,text+anchor if before else anchor+text)

for layout in ("serial","mpi"):
    old=tools/f"combined_fold_obs_{layout}"
    dest=tools/f"combined_share_obs_{layout}"
    parent=json.loads((old/"build.json").read_text())
    assert digest(old/"pluto.exe")==parent["sha256"]
    shutil.copytree(old,dest,copy_function=shutil.copy2)
    path=dest/"lip_glue.c"
    raw=path.read_text(encoding="utf-8")
    s=add(raw,"  double inv_src = 0.0;",r'''
  FILE *share_trace=NULL;
  if (getenv("LIP_SHARED_PARCEL_FIXTURE")) {
    char name[64];
    snprintf(name,sizeof name,"parcel_fixture_%d.csv",prank);
    share_trace=fopen(name,"ab");
    if (!share_trace) QUIT_PLUTO(1);
    if (g_stepNumber==0 && parcel_count_next==0) {
      parcel_count_next=2;
      parcel_launch_next[0]=t_SI-1.e-10;
      parcel_launch_next[1]=t_SI-2.e-10;
      parcel_original_next[0]=parcel_original_next[1]=1.e-14;
      parcel_mass_next[0]=1.e-42;
      parcel_mass_next[1]=1.e-14;
      drop_done_next=2.e-14;
      parcel_budget_next[0]=2.e-14;
      parcel_budget_next[1]=1.e-14-1.e-42;
    }
  }
''',before=True)
    anchor="      par_C[p] = (D > parcel_mass_next[p] && D > 0.0) ? c * parcel_mass_next[p] / D : c;"
    line=next(row for row in s.splitlines(True) if row.startswith(anchor))
    s=add(s,line,r'''
      if (share_trace) fprintf(share_trace,"coefficient,%ld,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
          g_stepNumber,p,par_j[p]-JBEG,par_a[p],par_W[2*p],par_W[2*p+1],parcel_mass_next[p],dt_SI,D,par_C[p]);
''')
    s=add(s,"      parcel_mass_next[p] -= e; parcel_budget_next[1] += e;\n",r'''
      if (share_trace) fprintf(share_trace,"debit,%ld,%d,%.17g,%.17g,%.17g\n",
          g_stepNumber,p,par_ev[p],e,parcel_mass_next[p]);
''')
    s=add(s,"  memcpy(B_par,parcel_budget_next,sizeof B_par);\n",r'''
  if (share_trace) {
    fprintf(share_trace,"commit,%ld,%.17g,%.17g\n",g_stepNumber,parcel_budget_next[0],parcel_budget_next[1]);
    if (fclose(share_trace)) QUIT_PLUTO(1);
  }
''')
    path.write_text(s,encoding="utf-8")
    patch=dest/"shared_fixture.diff"
    patch.write_text("".join(difflib.unified_diff(raw.splitlines(True),s.splitlines(True),
                                                "fold_observer/lip_glue.c","shared_fixture/lip_glue.c")))
    record=compile([gcc/"mingw32-make.exe","-j","1"],dest,"shared_observer")
    record.update(parent=parent["sha256"],diff_sha256=digest(patch))
    (dest/"build.json").write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)
