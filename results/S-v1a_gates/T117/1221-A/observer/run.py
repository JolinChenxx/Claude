from pathlib import Path
import difflib
from hashlib import file_digest
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
import numpy as np

tools=Path(__file__).resolve().parent
raw=Path("D:/sim_runs/T117/obs_1221A")
base=tools.parent
parent=raw.parent/"amendment_h/diagnostic_writer_46"
same=raw.parent/"amendment_h/switch_before"
cut=raw.parent/"replay_off_1220E/cut_before_parallel"
build=tools/"build"
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
gcc=Path(r"C:\Program Files\ANSYS Inc\v261\SCADE Rapid Prototyper\contrib\Msys64\mingw64\bin")
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
env=os.environ.copy()
for key in list(env):
    if key.startswith(("LIP_","T116_","T117_","T118_")):
        env.pop(key)
env.update(PATH=str(gcc)+os.pathsep+env["PATH"],OMP_NUM_THREADS="1")
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def sha(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()

def admit(workers):
    while True:
        if shutil.disk_usage(raw.parent).free < 100_000_000_000:
            raise RuntimeError("insufficient D: headroom for observation replay")
        now=datetime.now()
        refresh=(now.date().isoformat()=="2026-12-21" and (now.hour,now.minute)>=(6,55)
                 and (now.hour,now.minute)<=(7,30))
        total,busy=host_busy()
        if not refresh and busy+workers<=0.90*total:
            return busy+workers,total
        time.sleep(15)

def build_observer():
    projected,total=admit(1)
    with (tools/"stage.log").open("wb") as log:
        subprocess.run([sys.executable,"-B",str(tools/"stage.py")],cwd=tools,env=env,stdout=log,
                       stderr=subprocess.STDOUT,check=True)
    sources=["lip_glue.c","main.c","rkl.c","update_stage.c","parabolic_update.c","obs_1221a.h"]
    patch=tools/"observation.diff"
    with patch.open("w",encoding="utf-8",newline="\n") as stream:
        for name in sources:
            original=base/"source"/name
            old=original.read_text(encoding="utf-8").splitlines(keepends=True) if original.exists() else []
            new=(build/name).read_text(encoding="utf-8").splitlines(keepends=True)
            stream.writelines(difflib.unified_diff(old,new,
                fromfile=f"a/{name}" if old else "/dev/null",tofile=f"b/{name}"))
    with (tools/"build.log").open("wb") as log:
        proc=subprocess.Popen([str(gcc/"mingw32-make.exe"),"-j","1"],cwd=build,env=env,
                              stdout=log,stderr=subprocess.STDOUT)
        print(f"observer build PID={proc.pid} projected={projected:.2f}/{total}",flush=True)
        if proc.wait():
            raise RuntimeError("observer compilation failed; see build.log")
    compiler=subprocess.check_output([str(gcc/"gcc.exe"),"--version"],env=env,text=True).splitlines()[0]
    manifest=dict(build_pid=proc.pid,compiler=compiler,diff_sha256=sha(patch),
                  executable_sha256=sha(build/"pluto.exe"))
    (raw/"build.json").write_text(json.dumps(manifest,indent=2))
    print("BUILD",json.dumps(manifest),flush=True)

def stage_run(ranks):
    dest=raw/f"cut_{ranks}"
    dest.mkdir()
    shutil.copytree(parent/"lip_tables",dest/"lip_tables")
    for name in ("pluto.ini","restart.out","grid.out","data.0014.dbl","wall_epochs.log"):
        shutil.copy2(parent/name,dest/name)
    prefix=[line for line in (parent/"dbl.out").read_bytes().splitlines(keepends=True)
            if int(line.split()[0])<=14]
    (dest/"dbl.out").write_bytes(b"".join(prefix))
    assert sha(dest/"data.0014.dbl")==sha(cut/"data.0014.dbl")
    return dest

def phase(path):
    with path.open("rb") as f:
        lines=[r for r in f if r.endswith(b"\n") and not r.startswith(b"#")]
    a=np.loadtxt(lines)
    return a[(a[:,0]>=6431)&(a[:,-1]==1)]

exact=[0,1,2,3,7,9,10,11,12,13,15,17,18,19,24]
def same_bits(a,b):
    return a.shape==b.shape and np.array_equal(a.copy().view(np.uint64),b.copy().view(np.uint64))

def verify(dest,ranks):
    a=phase(dest/"wall_epochs.log")
    b=phase((cut if ranks==15 else same)/"wall_epochs.log")
    prefix=lambda data: data[data[:,0]<=7803][:,exact]
    status=dict(ranks=ranks,first=int(a[0,0]),last=int(a[-1,0]),
                prefix_rows=len(prefix(a)),prefix_bits=same_bits(prefix(a),prefix(b)))
    if ranks==15:
        p=phase(parent/"wall_epochs.log")
        window=lambda data: data[data[:,0]<=7861][:,exact]
        first=np.flatnonzero(np.any(window(a)!=window(p),axis=1))
        status["first_cross_layout_miss"]=int(a[first[0],0]) if len(first) else None
        status["reproduced_frozen_miss"]=(
            status["first_cross_layout_miss"]==7861 and same_bits(window(a),window(b)))
    (dest/"gate.json").write_text(json.dumps(status,indent=2))
    print("GATE",json.dumps(status),flush=True)
    if a[-1,0]!=7870 or not status["prefix_bits"] or not status.get("reproduced_frozen_miss",True):
        raise RuntimeError(f"validation gate failed on {ranks} ranks")

def launch(ranks,dest,projection):
    launcher=env|{"LIP_RKL_RATE_AUDIT":"1","LIP_SOURCE_AUDIT":"1",
                  "LIP_SOURCE_AUDIT_SITES":"4.25,0.125;4.75,0.125;5.25,0.125;5.75,0.125;6.25,0.125;6.75,0.125"}
    command=[mpi,"-n",str(ranks),str(build/"pluto.exe"),"-dec",str(ranks),"1",
             "-restart","14","-maxsteps","7870"]
    with (dest/"stdout.log").open("wb") as log:
        proc=subprocess.Popen(command,cwd=dest,env=launcher,stdout=log,stderr=subprocess.STDOUT)
    (dest/"launch.json").write_text(json.dumps(dict(pid=proc.pid,ranks=ranks,projection=projection,command=command),indent=2))
    print(f"observer {ranks} ranks MPI PID={proc.pid} projected={projection}",flush=True)
    return proc

def wait_original_cut():
    while not (cut/"outcome.json").exists():
        time.sleep(15)

def main():
    raw.mkdir()
    build_observer()
    dirs={n:stage_run(n) for n in (15,16)}
    total,busy=host_busy()
    now=datetime.now()
    protected=now.date().isoformat()=="2026-12-21" and (6,55)<=(now.hour,now.minute)<=(7,30)
    simultaneous=not protected and busy+31<=0.90*total
    if not simultaneous:
        wait_original_cut()
    groups=[(15,16)] if simultaneous else [(15,),(16,)]
    for group in groups:
        projection=admit(sum(group))
        jobs={n:launch(n,dirs[n],projection) for n in group}
        failures=[]
        while jobs:
            for n,proc in list(jobs.items()):
                code=proc.poll()
                if code is None:
                    continue
                del jobs[n]
                (dirs[n]/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,exit_code=code)))
                try:
                    if code:
                        raise RuntimeError(f"observer {n} exited {code}")
                    verify(dirs[n],n)
                except (RuntimeError, ValueError, IndexError) as ex:
                    failures.append(str(ex))
                    print(f"FAIL {n}: {ex}",flush=True)
            if jobs:
                time.sleep(4)
        if failures:
            raise RuntimeError(failures)

if __name__=="__main__":
    main()
