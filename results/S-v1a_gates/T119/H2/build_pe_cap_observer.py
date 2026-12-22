from pathlib import Path
import difflib,json,shutil
from fixture_build_helpers import tools,gcc,compile,digest
for layout in ("serial","mpi"):
    old=tools/f"combined_fold_obs_{layout}"
    dest=tools/f"combined_cap_obs_{layout}"
    parent=json.loads((old/"build.json").read_text())
    assert digest(old/"pluto.exe")==parent["sha256"]
    shutil.copytree(old,dest,copy_function=shutil.copy2)
    path=dest/"lip_glue.c"
    original=path.read_text(encoding="utf-8")
    marker="            if (mpe > cap) mpe = cap;"
    assert original.count(marker)==1
    updated=original.replace(marker,r'''
            const double fixture_pre_cap = mpe;
            if (mpe > cap) mpe = cap;
            if (getenv("LIP_CAP_AUDIT")) {
              static FILE *cap_audit;
              if (!cap_audit) {
                char filename[64];
                snprintf(filename,sizeof filename,"cap_audit_%d.csv",prank);
                cap_audit=fopen(filename,"wb");
                if (!cap_audit) QUIT_PLUTO(1);
              }
              fprintf(cap_audit,"%ld,%d,%.17g,%.17g,%.17g\n",g_stepNumber,
                      grid->beg[IDIR]+i-IBEG,fixture_pre_cap,cap,mpe);
              fflush(cap_audit);
            }''')
    path.write_text(updated,encoding="utf-8")
    patch=dest/"cap.diff"
    patch.write_text("".join(difflib.unified_diff(original.splitlines(True),updated.splitlines(True),
                                               "fold_observer/lip_glue.c","cap_observer/lip_glue.c")))
    record=compile([gcc/"mingw32-make.exe","-j","1"],dest,"cap_observer")
    record.update(parent=parent["sha256"],diff_sha256=digest(patch))
    (dest/"build.json").write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)
