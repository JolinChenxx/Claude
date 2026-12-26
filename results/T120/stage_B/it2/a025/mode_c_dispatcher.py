"""Export the terminal accepted low it2 pressure and run the registered one-way liquid members."""
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np
repo=Path(r"D:/Codex/2026-11-11/wo/outputs/Claude")
sys.path.insert(0,str(repo/"src"))
from lipsim.io import pluto
import collect

run=Path("D:/sim_runs/T120/low_pe2_thin_G0wr_v1x9/it2_a025")
root=Path("D:/sim_runs/T120/mode_c_it2_a025")
tools=Path("D:/sim_tools/T120")
crown="/home/linuxuser/src/T095/crown_mc"
wsl=r"C:\Windows\System32\wsl.exe"
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
env=dict(os.environ,PYTHONPATH=str(repo/"src"))
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()

def linux_path(path):
    p=path.as_posix()
    if not p.startswith("D:/"):
        raise ValueError("liquid run and assets must stay on D:")
    return "/mnt/d/"+p[3:]

def evidence(path,data):
    path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")

def command(name,args):
    with (root/f"{name}.log").open("wb") as log:
        subprocess.run([sys.executable,"-B",*args],cwd=repo,env=env,stdout=log,
                       stderr=subprocess.STDOUT,check=True)

def wait_parent():
    while True:
        file=run/"outcome.json"
        if file.exists():
            outcome=json.loads(file.read_text())
            if outcome["exit_code"]:
                raise RuntimeError(f"low parent failed: {outcome}")
            if "feedback_sha256" in outcome:
                assert outcome["feedback_sha256"]==sha(run/"surface_transmission.npz")
                return outcome
        time.sleep(30)

def spawn(name,drive,level,end,mode,running):
    directory=root/name
    directory.mkdir()
    total,busy=host_busy()
    while busy+8*(1+sum(p.poll() is None for _,p in running))>.9*total:
        time.sleep(15)
        total,busy=host_busy()
    args=[wsl,"-d","Ubuntu-24.04","--cd",linux_path(directory),"--",
          "sh",linux_path(tools/"exec_crown.sh"),
          "env","OMP_NUM_THREADS=8","CROWN_FIELDS=2","CROWN_POOLGEOM=2",
          f"CROWN_GAS={linux_path(root/'gas_low_it2.bin')}",
          f"CROWN_CRATER={linux_path(run/'lip_tables/crater.txt')}",crown,
          linux_path(root/f"drive_{drive}.bin"),linux_path(run/"source/melt_history.csv"),
          str(level),str(end),mode]
    with (directory/"run.log").open("wb") as log:
        proc=subprocess.Popen(args,env=env,stdout=log,stderr=subprocess.STDOUT)
    for _ in range(40):
        if (directory/"crown.pid").exists() or proc.poll() is not None:
            break
        time.sleep(.25)
    pid_file=directory/"crown.pid"
    linux_pid=int(pid_file.read_text()) if pid_file.exists() else None
    launch=dict(wsl_pid=proc.pid,solver_pid=linux_pid,drive=drive,level=level,
                end_ns=end,mode=mode,command=args,projected=busy+8,logical_cpus=total)
    evidence(directory/"launch.json",launch)
    print(name,launch,flush=True)
    return proc

def verify(name,proc,end,mode):
    directory=root/name
    code=proc.wait()
    result=dict(exit_code=code)
    try:
        rows=np.loadtxt(directory/"crown.log",skiprows=1,ndmin=2)
        result.update(last_solver_ns=float(rows[-1,0]),rows=len(rows))
        if code or not np.isfinite(rows).all() or rows[-1,0]!=end:
            raise RuntimeError(f"{name} incomplete or nonfinite")
        if mode=="C":
            log=np.loadtxt(directory/"modeC.log",skiprows=1,ndmin=2)
            if not np.isfinite(log).all() or np.any(np.diff(log[:,0])<=0):
                raise RuntimeError(f"{name} invalid mode C log")
            result.update(last_mode_c_sample_ns=float(log[-1,0]),above_face_samples=int((log[:,2]>0).sum()))
    finally:
        evidence(directory/"outcome.json",result)

def main():
    outcome=wait_parent()
    collect.run=run
    valid=collect.snapshot()
    total,busy=host_busy()
    while busy+1>.9*total:
        time.sleep(15)
        total,busy=host_busy()
    assert len(valid)==321 and valid[0][1]==0. and valid[-1][1]==800.
    resume="--resume-projection" in sys.argv
    root.mkdir(exist_ok=resume)
    assert sha(Path(r"\\wsl.localhost\Ubuntu-24.04\home\linuxuser\src\T095\crown_mc"))==(
        "e20395486b8122b4602331041d8ccaa2238bbc5279a3bb4884530edf0c4e803d")
    if not resume:
        command("T100_export",[str(repo/"scripts/export_it15_fields.py"),str(run),"--grid",str(run/"grid.out"),
                           "--out",str(root/"T100_low_it2")])
    window=root/"T100_low_it2/it15_p_window.npz"
    with np.load(window) as pressure:
        assert np.array_equal(pressure["t"],[v[1] for v in valid])
        assert np.isfinite(pressure["p"]).all()
    drive=str(repo/"scripts/spatter_drive.py")
    if not resume:
        command("gas_table",[drive,"gas","--window",str(window),"--crater",str(run/"lip_tables/crater.txt"),
                         "--out",str(root/"gas_low_it2")])
    assert (root/"gas_low_it2.bin").stat().st_size>0
    projected=root/"F_projected.npz"
    command("projection",[str(repo/"scripts/p2sr_merit.py"),"project",str(run),"--out",str(projected)])
    for label,source,key in (("F",projected,"pwall"),("X",run/"source/target_source.npz","pwall_used")):
        command(f"face_{label}",[drive,"face","--src",str(source),"--key",key,"--out",str(root/f"drive_{label}")])
    with np.load(root/"drive_X.npz") as x, np.load(root/"drive_F.npz") as f:
        with np.load(run/"source/target_source.npz") as used:
            expected=np.maximum(np.column_stack([
                np.interp(x["t"],used["t"],column) for column in used["pwall_used"].T
            ])-101325.0,0.0)
            assert np.array_equal(x["r"],used["r"])
            assert np.array_equal(x["pwall"],expected)
        assert np.any(f["pwall"]>0.)
        assert f["t"][0]==x["t"][0]==0 and abs(f["t"][-1]-800e-9)<1e-18
    evidence(root/"inputs.json",dict(parent=outcome,iteration=2,X_pool_sha256=sha(run/"source/melt_history.csv"),
        pressure_window_sha256=sha(window),crater_sha256=sha(run/"lip_tables/crater.txt"),
        hashes={p.name:sha(p) for p in root.glob("*.bin")}))
    running=[]
    for label in ("F","X"):
        for mode in ("A","C"):
            name=f"smoke_{label}_{mode}"
            if (root/name).exists() and "--resume-projection" in sys.argv:
                name+="_retry"
            verify(name,spawn(name,label,10,100,mode,running),100,mode)
    for level in (12,11):
        for label in ("F","X"):
            name=f"{label}_L{level}_mC"
            running.append((name,spawn(name,label,level,800,"C",running)))
    failed=[]
    while running:
        for name,proc in running[:]:
            if proc.poll() is None:
                continue
            try:
                verify(name,proc,800,"C")
            except (RuntimeError,ValueError,OSError) as exc:
                failed.append(str(exc))
                print(str(exc),flush=True)
            running.remove((name,proc))
        if running:
            time.sleep(20)
    evidence(root/"outcome.json",dict(errors=failed))
    if failed:
        raise RuntimeError(failed)

if __name__=="__main__":
    main()

