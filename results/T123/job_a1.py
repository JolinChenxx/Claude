import hashlib,json,os,re,shutil,struct,subprocess,time
from pathlib import Path
import numpy as np

root=Path("D:/sim_runs/T123")
src=Path("D:/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15")
tables=Path("D:/sim_runs/T111/freeze199_optics/computed")
exe=Path("D:/sim_tools/pluto_lip/build_v1x9/mpi/pluto.exe")
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])
env={k:v for k,v in os.environ.items() if not k.startswith("LIP_")}
env["OMP_NUM_THREADS"]="1"
def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def stage(name,index,terminal_ns=None):
    p=root/name
    p.mkdir()
    shutil.copytree(src/"lip_tables",p/"lip_tables")
    shutil.copytree(src/"source",p/"source")
    for filename in ("eos.bin","opt.bin","pop.bin"):
        shutil.copy2(tables/filename,p/"lip_tables"/filename)
    for filename in ("pluto.ini","grid.out",f"data.{index:04d}.dbl"):
        shutil.copy2(src/filename,p/filename)
    lines=(src/"dbl.out").read_bytes().splitlines(keepends=True)
    rows=[line for line in lines if int(line.split()[0])<=index]
    t=float(rows[-1].split()[1])
    step=int(rows[-1].split()[3])
    (p/"dbl.out").write_bytes(b"".join(rows))
    restart=(src/"restart.out").read_bytes()
    matches=[off for off in range(0,len(restart),128)
        if struct.unpack_from("<2i",restart,off)==(step,index)]
    assert len(matches)==1
    (p/"restart.out").write_bytes(restart[:matches[0]+128])
    shutil.copy2(src/f"lip_restart.{step}.txt",p/f"lip_restart.{step}.txt")
    for filename,fac,sep in [("budget.csv",1,b","),("droplets.csv",1e9,b",")]+[
            (s.name,1e9,None) for s in src.glob("surftrans_*.txt")]:
        origin=src/filename
        if not origin.exists():
            continue
        with origin.open("rb") as f,(p/filename).open("wb") as out:
            for line in f:
                try:
                    include=float(line.split(sep,1)[0])*fac<=t+1e-5
                except (ValueError,IndexError):
                    include=True
                if include:
                    out.write(line)
    hashes={f:{"old":sha(src/f),"new":sha(p/f)} for f in
            ["pluto.ini","grid.out",f"data.{index:04d}.dbl"]+
            [f"lip_tables/{k}" for k in ("eos.bin","opt.bin","crown.txt","crater.txt","target_source.bin")]}
    assert all(v["old"]==v["new"] for f,v in hashes.items() if f not in ("lip_tables/eos.bin","lip_tables/opt.bin"))
    (p/"preflight.json").write_text(json.dumps(dict(index=index,time_ns=t,step=step,hashes=hashes,
                                                   pop_sha256=sha(p/"lip_tables/pop.bin"),exe_sha256=sha(exe)),indent=2))
    if terminal_ns is not None:
        ini=p/"pluto.ini"
        value,count=re.subn(r"(?m)^tstop\s+\S+", f"tstop {terminal_ns}", ini.read_text())
        assert count==1
        ini.write_text(value)
        (p/"provisional_ini.json").write_text(json.dumps(dict(tstop_ns=terminal_ns, sha256=sha(ini))))
    return p
def launch(p,index,stop=None,ranks=32):
    while True:
        total,busy=host_busy()
        if busy+ranks<=.90*total:
            break
        print(f"cap wait {busy:.2f}/{total:.0f}",flush=True)
        time.sleep(15)
    args=[mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1","-restart",str(index)]
    if stop is not None:
        args+=["-maxsteps",str(stop)]
    with (p/"stdout.log").open("wb") as out:
        job=subprocess.Popen(args,cwd=p,env=env,stdout=out,stderr=subprocess.STDOUT)
        (p/"launch.json").write_text(json.dumps(dict(pid=job.pid,command=args,projected=busy+ranks,
                                                    started=time.time()),indent=2))
        print(f"{p.name} MPI PID={job.pid} projected {busy+ranks:.2f}/{total:.0f}",flush=True)
        rc=job.wait()
    (p/"outcome.json").write_text(json.dumps(dict(pid=job.pid,exit_code=rc),indent=2))
    if rc:
        raise RuntimeError(f"{p.name} exited {rc}")


p=root/"overlap"
while not (p/"data.0011.dbl").is_file() or (p/"data.0011.dbl").stat().st_size!=(src/"data.0011.dbl").stat().st_size:
    pid=json.loads((p/"launch.json").read_text())["pid"]
    check=subprocess.run([ps,"-NoProfile","-Command",f"if (Get-Process -Id {pid} -ErrorAction SilentlyContinue) {{ exit 0 }} else {{ exit 1 }}"],capture_output=True)
    if check.returncode:
        raise RuntimeError("overlap exited before completing dump 11")
    time.sleep(10)
a=np.fromfile(src/"data.0011.dbl",dtype="<f8")
b=np.fromfile(p/"data.0011.dbl",dtype="<f8")
diff=float(np.max(abs(a-b)))
(p/"overlap.json").write_text(json.dumps(dict(compare_dump=11,max_abs=diff,unequal=int(np.count_nonzero(a!=b)))))
print(f"overlap max_abs={diff}",flush=True)
if diff:
    raise RuntimeError("overlap differs from archived it15")
launch(stage("A1_reference",11),11)
