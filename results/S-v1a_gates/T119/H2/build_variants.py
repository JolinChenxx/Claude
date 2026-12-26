from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

root=Path("D:/sim_tools/T119/H2")
frozen=Path("D:/sim_tools/T117")
gcc=Path("C:/Program Files/ANSYS Inc/v261/SCADE Rapid Prototyper/contrib/Msys64/mingw64/bin")
env=dict(os.environ)
env["PATH"]=str(gcc)+os.pathsep+env["PATH"]
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def hash_file(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()

manifest=dict(compiler=subprocess.check_output([gcc/"gcc.exe","--version"],env=env,text=True).splitlines()[0],
              gcc_sha256=hash_file(gcc/"gcc.exe"),builds={})
for name in ("reference","passive","combined"):
    source=root/name
    hashes={path.name:hash_file(path) for path in sorted(source.iterdir()) if path.is_file()}
    manifest["builds"][name]=dict(source=hashes,
                                  source_manifest_sha256=sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest())
    for layout in ("serial","mpi"):
        if name=="passive" and layout=="serial":
            continue
        directory=root/f"{name}_{layout}"
        directory.mkdir()
        for path in source.iterdir():
            shutil.copyfile(path,directory/path.name)
        for fname in ("makefile","windows_compat.c","windows_compat.h"):
            shutil.copyfile(frozen/layout/fname,directory/fname)
        total,busy=host_busy()
        while busy+1>0.9*total:
            time.sleep(10)
            total,busy=host_busy()
        with (directory/"build.log").open("wb") as output:
            proc=subprocess.Popen([gcc/"mingw32-make.exe","-j","1"],cwd=directory,env=env,stdout=output,stderr=subprocess.STDOUT)
            print(f"{name} {layout} build PID={proc.pid} projected={busy+1:.2f}/{total:.0f}",flush=True)
            if proc.wait():
                raise RuntimeError(f"{name} {layout} compile failed")
        manifest["builds"][name][layout]=dict(pid=proc.pid,sha256=hash_file(directory/"pluto.exe"),
                                             makefile_sha256=hash_file(directory/"makefile"))
        (root/"build.json").write_text(json.dumps(manifest,indent=2)+"\n")
