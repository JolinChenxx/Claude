from datetime import datetime
from hashlib import file_digest
from pathlib import Path
import json
import os
import subprocess
import time

tools=Path(__file__).resolve().parent
repo=Path("D:/Codex/2026-11-11/wo/outputs/Claude")
frozen=Path("D:/sim_tools/T117")
gcc=Path("C:/Program Files/ANSYS Inc/v261/SCADE Rapid Prototyper/contrib/Msys64/mingw64/bin")
git=Path(os.environ["LOCALAPPDATA"])/"CodexTaskTools/MinGit-2.56.1/cmd/git.exe"
ps="C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
env=os.environ.copy()
env.update(PATH=str(gcc)+os.pathsep+env["PATH"],OMP_NUM_THREADS="1")
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])
def gitout(*args):
    return subprocess.check_output([git,*args],cwd=repo,env=env)

def admit():
    while True:
        now=datetime.now()
        protected=now.date().isoformat()=="2026-12-21" and (6,55)<=(now.hour,now.minute)<=(7,30)
        total,busy=host_busy()
        if not protected and busy+1<=.9*total:
            return busy+1,total
        time.sleep(15)

def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()

def compile(command, directory, name):
    projection=admit()
    with (directory/f"{name}.log").open("wb") as out:
        proc=subprocess.Popen(command,cwd=directory,env=env,stdout=out,stderr=subprocess.STDOUT)
        print(f"{name} build PID={proc.pid} projected={projection}",flush=True)
        if proc.wait():
            raise RuntimeError(f"{name} compile failed")
    return dict(pid=proc.pid,sha256=digest(directory/("pluto.exe" if name!="fixture" else "fixture.exe")))

def main():
    commit=gitout("rev-parse","9f9153f6").decode().strip()
    src=tools/"source"
    src.mkdir()
    names=gitout("ls-tree","--name-only","-z",f"{commit}:pluto/lip").decode().split("\0")[:-1]
    for name in names:
        (src/name).write_bytes(gitout("show",f"{commit}:pluto/lip/{name}"))
    patch=tools/"H1.diff"
    patch.write_bytes(gitout("diff","cce6d7c0",commit,"--","pluto/lip"))
    output=dict(commit=commit,tree=gitout("rev-parse",f"{commit}:pluto/lip").decode().strip(),
                diff_sha256=digest(patch),compiler=subprocess.check_output(
                    [gcc/"gcc.exe","--version"],text=True,env=env).splitlines()[0])
    for name in ("serial","mpi"):
        dest=tools/name
        dest.mkdir()
        for file in src.iterdir():
            (dest/file.name).write_bytes(file.read_bytes())
        for f in ("makefile","windows_compat.c","windows_compat.h"):
            (dest/f).write_bytes((frozen/name/f).read_bytes())
        output[name]=compile([gcc/"mingw32-make.exe","-j","1"],dest,name)
    fixture=tools/"fixture"
    fixture.mkdir()
    code=repo/"results/S-v1a_gates/T118/replay_partition_fixture.c"
    (fixture/code.name).write_bytes(code.read_bytes())
    output["fixture"]=compile([gcc/"gcc.exe","-O3","-std=c11","-Wall","-Wextra","-Werror",
                              "-I",src,code.name,"-o","fixture.exe"],fixture,"fixture")
    output["fixture"]["source_sha256"]=digest(fixture/code.name)
    (tools/"build.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(output),flush=True)

if __name__=="__main__":
    main()
