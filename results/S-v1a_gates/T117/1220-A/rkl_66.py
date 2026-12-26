from pathlib import Path
import difflib
shared=Path(__file__).with_name("shared_v2.py").read_text()
exec(shared[:shared.index("audit=r")].replace('root=Path(r"D:/sim_runs/T117/shared_v2")','root=Path(r"D:/sim_runs/T117/rkl_66")'))
old=Path(r"D:/sim_tools/T115")
limit=66
assert limit<46341

for mode,ranks in (("serial",1),("mpi",16)):
    frozen=tools/mode
    dest=tools/f"rkl_66_{mode}"
    dest.mkdir()
    for f in frozen.iterdir():
        if f.suffix in (".c",".h",".o") or f.name=="makefile":
            shutil.copy2(f,dest/f.name)
    shutil.copy2(old/f"rkl_{mode}/devices.c",dest/"devices.c")
    shutil.copy2(old/f"rkl_{mode}/rkl_increment.c",dest/"rkl_increment.c")
    inc=dest/"rkl_increment.c"
    edit(inc,"fixed_stages <= 33",f"fixed_stages <= {limit}")
    edit(inc,"stages=2..33",f"stages=2..{limit}")
    anchor="  Dts.Nsts      = Dts.Nrkc = Dts.Nrkl = 0;"
    snippet=(old/f"rkl_{mode}/main.c").read_text().split("  Dts.rmax_par  = runtime.rmax_par;\n",1)[1].split("    return rc;\n  }",1)[0]+"    return rc;\n  }"
    edit(dest/"main.c",anchor,anchor+"\n"+snippet)
    source=dest/"rkl.c"
    edit(source,'#include "lip_g.h"','#include "lip_g.h"\n'
         'extern double fixture_smooth_rhs(const Data *,Data_Arr,RBox *,Grid *);\n'
         'extern double fixture_rhs(const Data *,Data_Arr,RBox *,Grid *);\n'
         'extern void fixture_stage(const Data *,Data_Arr,Grid *);\n'
         'extern int fixed_stages, fixture_mode;')
    for before,after in [
        ("ParabolicRHS(d, MY_0, &box, NULL, RK_LEGENDRE, 1.0, grid)",
         "fixture_mode ? fixture_rhs(d,MY_0,&box,grid) : fixture_smooth_rhs(d,MY_0,&box,grid)"),
        ("ParabolicRHS (d, MY_jm1, &box, NULL, RK_LEGENDRE, 1.0, grid)",
         "(fixture_mode ? fixture_rhs(d,MY_jm1,&box,grid) : fixture_smooth_rhs(d,MY_jm1,&box,grid))"),
        ("  Dts->Nrkl = s_RKL;", "  if (fixed_stages) s_RKL = fixed_stages;\n  Dts->Nrkl = s_RKL;"),
        ("\n  if (rkl_stage_invalid(Y_jm1,d,&box,grid))","\n  if (fixture_mode) fixture_stage(d,Y_jm1,grid);\n  if (rkl_stage_invalid(Y_jm1,d,&box,grid))"),
        ("\n    if (rkl_stage_invalid(Y_jm1,d,&box,grid))","\n    if (fixture_mode) fixture_stage(d,Y_jm1,grid);\n    if (rkl_stage_invalid(Y_jm1,d,&box,grid))"),
    ]:
        edit(source,before,after)
    with source.open("a") as f:
        f.write("\nvoid fixture_interval"+(old/f"rkl_{mode}/rkl.c").read_text().split("\nvoid fixture_interval",1)[1])
    edit(dest/"makefile","windows_compat.o","devices.o rkl_increment.o windows_compat.o")
    changes=["main.c","rkl.c","makefile","devices.c","rkl_increment.c"]
    with (root/f"hooks_{mode}.diff").open("w",encoding="utf-8") as f:
        for name in changes:
            original=frozen/name
            before=original.read_text().splitlines(keepends=True) if original.exists() else []
            f.writelines(difflib.unified_diff(before,(dest/name).read_text().splitlines(keepends=True),f"a/{name}",f"b/{name}"))
    for stem in ("main","rkl"):
        (dest/f"{stem}.o").unlink(missing_ok=True)
    run([str(gcc/"mingw32-make.exe"),"-j","1"],dest,dest/"build.log",1)
    exe=dest/"pluto.exe"
    for case in ("increment",):
        fixture_dir=root/f"{case}_{mode}"
        seed=Path(f"D:/sim_runs/T113/smooth_stable_{mode}")
        fixture_dir.mkdir()
        shutil.copytree(seed/"lip_tables",fixture_dir/"lip_tables")
        shutil.copy2(seed/"pluto.ini",fixture_dir/"pluto.ini")
        if case=="smooth":
            env["T113_FIXTURE"]="smooth"
        else:
            env.pop("T113_FIXTURE",None)
        command=[str(exe)] if ranks==1 else [mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1"]
        run(command,fixture_dir,fixture_dir/"stdout.log",ranks)
        if case=="smooth":
            import math
            log=(fixture_dir/("pluto.0.log" if ranks>1 else "stdout.log")).read_text()
            ratios=re.findall(r"N=8 [^\n]*ratio=([0-9.eE+-]+)",log)
            assert len(ratios)==3 and all(abs(math.log2(float(new)/ref))<=.05
                for new,ref in zip(ratios,(3.91641566265,4.00507323880,3.83423726730))),ratios
            print(mode,"smooth ratios",ratios,flush=True)
print("Increment coverage through 66 passed",flush=True)
