import json
from fixture_build_helpers import tools,repo,gcc,compile,digest
dest=tools/"closure_native_fpu"
dest.mkdir()
source=repo/"results/S-v1a_gates/T119/H2/closure/native_tables.c"
tables=tools/"combined"
# The helper provides table and native math primitives only.
projection=__import__("fixture_build_helpers").admit()
import subprocess
with (dest/"build.log").open("wb") as f:
    proc=subprocess.Popen([gcc/"gcc.exe","-O3","-std=c11","-fno-builtin","-shared",
                           "-I",tables,source,tools/"combined_serial/lip_tables.o","-o",dest/"tables.dll"],
                          cwd=dest,env=__import__("fixture_build_helpers").env,stdout=f,stderr=subprocess.STDOUT)
    print(f"native primitive build PID={proc.pid}, projected={projection}",flush=True)
    assert proc.wait()==0
(dest/"build.json").write_text(json.dumps(dict(pid=proc.pid,dll_sha256=digest(dest/"tables.dll"),
    helper_sha256=digest(source),tables_c_sha256=digest(tables/"lip_tables.c"),
    compiler_sha256=digest(gcc/"gcc.exe")),indent=2))


