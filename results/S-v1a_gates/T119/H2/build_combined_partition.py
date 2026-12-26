from pathlib import Path
import json
import shutil
from fixture_build_helpers import tools, repo, gcc, compile, digest
dest = tools / "fixture"
dest.mkdir()
code = dest / "replay_partition_fixture.c"
shutil.copyfile(repo / "results/S-v1a_gates/T118/replay_partition_fixture.c", code)
record = compile([gcc/"gcc.exe","-O3","-std=c11","-Wall","-Wextra","-Werror",
                  "-I",tools/"combined",code.name,"-o","fixture.exe"],dest,"fixture")
record.update(source_sha256=digest(code), wire_sha256=digest(tools/"combined/lip_replay_wire.h"))
(dest / "build.json").write_text(json.dumps({"fixture": record},indent=2))
print(json.dumps(record),flush=True)
