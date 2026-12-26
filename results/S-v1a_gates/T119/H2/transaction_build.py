import difflib, json, re, shutil
from fixture_build_helpers import tools, repo, frozen, gcc, compile, digest

dest=tools/"transaction_serial_final"
dest.mkdir()
for item in (tools/"combined").iterdir():
    shutil.copyfile(item,dest/item.name)
for name in ("makefile","windows_compat.c","windows_compat.h"):
    shutil.copyfile(frozen/"serial"/name,dest/name)

def edit(text, old, new, count=1):
    assert text.count(old)>=count,old
    return text.replace(old,new,count)

fixture=(repo/"pluto/tests/amendment_g/floor_transaction.inc").read_text(encoding="utf-8")
fixture=fixture.replace("rp_tau","rp_boundary")
fixture=edit(fixture,
    "  int ring = grid->beg[IDIR];\n"
    "  double mass = 1e-25, energy = 1e-19, axial = 1e-23;\n"
    "  RpRec record = {0.0,dt*LIP_TIME_SI,1,&ring,&mass,&energy,&axial};\n"
    "  if (strcmp(test_mode,\"coverage\") == 0) record.dt *= 0.5;\n"
    "  rp_rec = &record;",
    "  rp_receipts = calloc((size_t)NX1_TOT,sizeof *rp_receipts);\n"
    "  rp_audit = fopen(\"replay_receipts_0.csv\",\"wb\");\n"
    "  if (!rp_receipts || !rp_audit) return 1;\n"
    "  lip_replay_step = (LipReplayStep){0,0.,dt,dt,dt,1};\n"
    "  const double record_dt = strcmp(test_mode,\"coverage\") == 0 ? dt*0.5 : dt;\n"
    "  RpPacket packet = {0,(uint32_t)grid->beg[IDIR],{1e-25,1e-19,1e-23}};\n"
    "  RpRec record = {{0,0.,record_dt,record_dt,record_dt*LIP_TIME_SI},0,1};\n"
    "  rp_rec = &record;\n  rp_packets = &packet;")
(dest/"floor_transaction.inc").write_text(fixture)
diffs=[]
def save(name, original, updated):
    (dest/name).write_text(updated,encoding="utf-8")
    diffs.extend(difflib.unified_diff(original.splitlines(True),updated.splitlines(True),
        fromfile=f"combined/{name}",tofile=f"fixture/{name}"))
original=(dest/"lip_glue.c").read_text(encoding="utf-8")
updated=edit(original,'#include "lip_floor_pvte.h"','#include "lip_floor_pvte.h"\n'
    'static int test_target(int,int);\nstatic void test_terminal(Data *,const char *);\n'
    'static double test_fixed(void *,unsigned,double);\n'
    'static const char *test_validate(void *,const LipFloorState *,double *,double *);')
updated=edit(updated,"        LipFloorResult result;","        if (test_target(i,j)) {\n"
    "          problem.fixed_step = test_fixed;\n          problem.validate = test_validate;\n"
    "        }\n        LipFloorResult result;")
updated=edit(updated,"      lip_g_summary();\n      QUIT_PLUTO(1);",
    "      test_terminal(d,source_failure);\n      lip_g_summary();\n      QUIT_PLUTO(1);",2)
save("lip_glue.c",original,updated+'\n#include "floor_transaction.inc"\n')
original=(dest/"main.c").read_text(encoding="utf-8")
save("main.c",original,edit(original,"  g_stepNumber = 0;",
    "  { extern int floor_transaction_fixture(Data *,timeStep *,Grid *);\n"
    "    return floor_transaction_fixture(&data,&Dts,grd); }\n  g_stepNumber = 0;"))
origfixture=(repo/"pluto/tests/amendment_g/floor_transaction.inc").read_text(encoding="utf-8")
diffs.extend(difflib.unified_diff(origfixture.splitlines(True),fixture.splitlines(True),
    fromfile="T116/floor_transaction.inc",tofile="fixture/floor_transaction.inc"))
patch=dest/"transaction.diff"
patch.write_text("".join(diffs),encoding="utf-8")
record=compile([gcc/"mingw32-make.exe","-j","1"],dest,"transaction_serial_final")
record.update(diff_sha256=digest(patch),parent=json.loads((tools/"build.json").read_text(encoding="utf-8"))["builds"]["combined"]["serial"]["sha256"])
(dest/"build.json").write_text(json.dumps(record,indent=2))
print(json.dumps(record),flush=True)

