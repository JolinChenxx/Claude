from pathlib import Path
import difflib
import json
import shutil
from fixture_build_helpers import tools, frozen, gcc, compile, digest

dest=tools/"retry_mpi"
dest.mkdir()
for item in (tools/"combined").iterdir():
    shutil.copyfile(item,dest/item.name)
for name in ("makefile","windows_compat.c","windows_compat.h"):
    shutil.copyfile(frozen/"mpi"/name,dest/name)
glue=dest/"lip_glue.c"
original=glue.read_text(encoding="utf-8")
marker="static int lip_floor_record(void *context"
assert original.count(marker)==1
updated=original.replace(marker,"static const char *pair_retry_validate(void *context, const LipFloorState *state,\n                                       double *temperature, double *internal)\n{\n  static unsigned int calls;\n  const char *reason = lip_floor_trace_validate(context,state,temperature,internal);\n  if (!reason && ++calls == 3) return \"pair fixture forced second Euler rejection\";\n  return reason;\n}\n\n"+marker,1)
marker="        LipFloorResult result;"
assert updated.count(marker)==1
updated=updated.replace(marker,
    "        if (prank==0 && g_stepNumber==0 && trace.ig==9 && j==JBEG)\n"
    "          problem.validate = pair_retry_validate;\n"+marker,1)
glue.write_text(updated,encoding="utf-8")
diff=dest/"hook.diff"
diff.write_text("".join(difflib.unified_diff(original.splitlines(True),updated.splitlines(True),
    fromfile="combined/lip_glue.c",tofile="fixture/lip_glue.c")),encoding="utf-8")
record=compile([gcc/"mingw32-make.exe","-j","1"],dest,"retry_mpi")
record.update(hook_sha256=digest(diff),parent=json.loads((tools/"build.json").read_text())["builds"]["combined"]["mpi"]["sha256"])
(dest/"build.json").write_text(json.dumps(record,indent=2))
print(json.dumps(record),flush=True)

