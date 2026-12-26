from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

import numpy as np
from check_dump14_observer import compare

tools = Path(__file__).resolve().parent
raw = Path("D:/sim_runs/T119/H2")
root = raw / "dump14_observed"
native = raw / "dump14_discrimination"
parent = Path("D:/sim_runs/T117/amendment_h/diagnostic_writer_46")
mpi = Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
env = {k: v for k, v in os.environ.items() if not k.startswith("LIP_")}
root.mkdir(exist_ok=True)

def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()

def start(ranks, dest, exe, projection, total):
    dest.mkdir()
    clean = native / f"{variant}_{ranks}"
    shutil.copytree(parent / "lip_tables", dest / "lip_tables")
    for name in ("pluto.ini", "restart.out", "grid.out", "data.0014.dbl", "wall_epochs.log"):
        shutil.copy2(parent / name, dest / name)
    assert sha(dest / "data.0014.dbl") == sha(clean / "data.0014.dbl")
    prefix = [row for row in (parent / "dbl.out").read_bytes().splitlines(keepends=True)
              if int(row.split()[0]) <= 14]
    (dest / "dbl.out").write_bytes(b"".join(prefix))
    cmd = [str(mpi), "-n", str(ranks), str(exe), "-dec", str(ranks), "1",
           "-restart", "14", "-maxsteps", "7870"]
    with (dest / "stdout.log").open("wb") as f:
        proc = subprocess.Popen(cmd, cwd=dest, env=env, stdout=f, stderr=subprocess.STDOUT)
    (dest / "launch.json").write_text(json.dumps(dict(pid=proc.pid, command=cmd,
        projected=projection, total=total, seed_sha256=sha(dest / "data.0014.dbl"),
        exe_sha256=sha(exe)), indent=2))
    print(f"{variant} observed {ranks} PID={proc.pid} projected={projection:.2f}/{total:.0f}", flush=True)
    return proc

def phases(folder):
    rows = np.loadtxt(folder / "wall_epochs.log")
    cols = [0, 1, 2, 3, 7, 9, 10, 11, 12, 13, 15, 17, 18, 19, 24]
    return rows[(rows[:, 0] >= 6431) & (rows[:, -1] == 1)][:, cols].copy()

variant = "reference"
exe = tools / f"{variant}_dump14_observer/pluto.exe"
assert sha(exe) == json.loads((exe.parent / "build.json").read_text())["sha256"]
assert (root / "combined/verified_observer.json").is_file()
branch = root / variant
branch.mkdir(exist_ok=True)
cuts = (16, 15)
for ranks in cuts:
    clean = native / f"{variant}_{ranks}"
    while not (clean / "outcome.json").is_file():
        assert not list(native.glob("*/first_miss.json"))
        time.sleep(10)
    assert json.loads((clean / "outcome.json").read_text())["returncode"] == 0
assert not list(native.glob("*/first_miss.json"))
while True:
    total, busy = host_busy()
    if busy + sum(cuts) <= .9 * total:
        break
    time.sleep(15)
jobs = {ranks: start(ranks, branch / f"cut_{ranks}", exe, busy + sum(cuts), total)
        for ranks in cuts}
while jobs:
    for ranks, proc in list(jobs.items()):
        rc = proc.poll()
        if rc is None:
            continue
        del jobs[ranks]
        dest = branch / f"cut_{ranks}"
        (dest / "outcome.json").write_text(json.dumps(dict(pid=proc.pid, returncode=rc)))
        assert rc == 0, (variant, ranks, rc)
        a, b = phases(native / f"{variant}_{ranks}"), phases(dest)
        assert np.array_equal(a.view(np.uint64), b.view(np.uint64)), (variant, ranks, "observer changed phase clock")
    if jobs:
        time.sleep(5)
compare(branch)

