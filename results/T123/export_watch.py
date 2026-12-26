from pathlib import Path
import os,subprocess,time
root=Path("D:/sim_runs/T123")
repo=Path(r"D:/Codex/2026-11-11/wo/outputs/Claude")
exit_after=time.time()+8*3600
while time.time()<exit_after:
    pending=False
    for branch,targets in (("A2b_provisional",(278,328,358,528,788)),
                           ("A1b_reference",(228,178,238,278,328,358,528,788))):
        run=root/branch
        out=repo/"results/T123/gas"/("A2_provisional" if branch=="A2b_provisional" else branch)
        if not (run/"launch.json").exists():
            pending=True
            continue
        if all((out/f"it15_snap_{t}.npz").exists() for t in targets):
            continue
        if not (run/"outcome.json").exists():
            pending=True
        result=subprocess.run([os.environ["T123_PYTHON"],"-B","results/T123/export_gas.py",branch],cwd=repo)
        if result.returncode:
            print(f"{branch} export returned {result.returncode}",flush=True)
            pending=True
    changed=False
    for target in (228,178,188,208,238,278,328,358,528,788):
        for branch in ("A2b_provisional","A1b_reference"):
            if branch=="A2b_provisional" and target not in (278,328,358,528,788):
                continue
            folder="A2_provisional" if branch=="A2b_provisional" else branch
            p=Path(f"results/T123/gas/{folder}/it15_snap_{target}.npz")
            if not (repo/p).is_file() or (branch=="A1b_reference" and not (repo/p.parent/"it15_snap_228.npz").is_file()):
                continue
            tracked=subprocess.run(["git","ls-files","--error-unmatch",str(p)],cwd=repo,capture_output=True)
            if not tracked.returncode:
                continue
            subprocess.run(["git","add","--",str(p)],cwd=repo,check=True)
            subprocess.run(["git","-c","maintenance.auto=false","commit","-m",
                            f"[codex] T123: export {branch} solver {target} ns","--",str(p)],cwd=repo,check=True)
            changed=True
    if not changed and not (root/"export_push_pending").exists():
        if not pending:
            break
        time.sleep(60)
        continue
    marker=root/"export_push_pending"
    marker.touch()
    fetch=subprocess.run(["git","-c","http.sslBackend=openssl","fetch","origin","ws"],cwd=repo)
    pull=subprocess.run(["git","-c","maintenance.auto=false","rebase","origin/ws"],cwd=repo) if not fetch.returncode else fetch
    if not pull.returncode:
        if subprocess.run(["git","-c","http.sslBackend=openssl","-c","http.version=HTTP/1.1","push","origin","ws"],cwd=repo).returncode==0:
            marker.unlink()
        else:
            pending=True
    else:
        pending=True
    if not pending:
        break
    time.sleep(60)



