from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

import numpy as np

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/dump14_discrimination")
parent = Path("D:/sim_runs/T117/amendment_h/diagnostic_writer_46")
frozen = Path("D:/sim_runs/T117/obs_1221A_3b")
manifest = json.loads((tools / "build.json").read_text())
mpi = Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
env = {k: v for k, v in os.environ.items() if not k.startswith("LIP_")}
env.update(LIP_SOURCE_AUDIT="1", LIP_RKL_RATE_AUDIT="1",
           LIP_SOURCE_AUDIT_SITES="4.25,0.125;4.75,0.125;5.25,0.125;5.75,0.125;6.25,0.125;6.75,0.125")
root.mkdir()

def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()

seed = sha(parent / "data.0014.dbl")
assert all(seed == sha(frozen / f"cut_{ranks}/data.0014.dbl") for ranks in (15, 16))
exact = [0, 1, 2, 3, 7, 9, 10, 11, 12, 13, 15, 17, 18, 19, 24]
baseline = None
for variant in ("combined", "reference"):
    exe = tools / f"{variant}_mpi/pluto.exe"
    assert sha(exe) == manifest["builds"][variant]["mpi"]["sha256"]
    for ranks in (16, 15):
        dest = root / f"{variant}_{ranks}"
        dest.mkdir()
        shutil.copytree(parent / "lip_tables", dest / "lip_tables")
        for name in ("pluto.ini", "restart.out", "grid.out", "data.0014.dbl", "wall_epochs.log"):
            shutil.copy2(parent / name, dest / name)
        prefix = [row for row in (parent / "dbl.out").read_bytes().splitlines(keepends=True)
                  if int(row.split()[0]) <= 14]
        (dest / "dbl.out").write_bytes(b"".join(prefix))
        while True:
            total, busy = host_busy()
            if busy + ranks <= .9 * total:
                break
            time.sleep(15)
        cmd = [str(mpi), "-n", str(ranks), str(exe), "-dec", str(ranks), "1",
               "-restart", "14", "-maxsteps", "7870"]
        with (dest / "stdout.log").open("wb") as f:
            proc = subprocess.Popen(cmd, cwd=dest, env=env, stdout=f, stderr=subprocess.STDOUT)
            launch = dict(pid=proc.pid, projected=busy + ranks, total=total,
                          command=cmd, seed_sha256=seed, executable_sha256=sha(exe))
            (dest / "launch.json").write_text(json.dumps(launch, indent=2))
            print(f"{dest.name} PID={proc.pid} projected={busy + ranks:.2f}/{total:.0f}", flush=True)
            rc = proc.wait()
        (dest / "outcome.json").write_text(json.dumps(dict(pid=proc.pid, returncode=rc)))
        assert rc == 0, (dest.name, rc)
        rows = np.loadtxt(dest / "wall_epochs.log")
        phases = rows[(rows[:, 0] >= 6431) & (rows[:, -1] == 1)][:, exact].copy()
        assert np.array_equal(phases[:, 0], np.arange(6431, 7871)), (dest.name, phases[[0, -1], 0])
        if baseline is None:
            baseline = phases
        mismatches = np.argwhere(phases.view(np.uint64) != baseline.view(np.uint64))
        if mismatches.size:
            i, j = mismatches[0]
            failure = dict(step=int(phases[i, 0]), column=exact[j],
                           actual=float(phases[i, j]).hex(), expected=float(baseline[i, j]).hex())
            (dest / "first_miss.json").write_text(json.dumps(failure, indent=2))
            raise AssertionError((dest.name, failure))
        print(f"PASS {dest.name}: complete phase-1 clock and exact gate columns through 7870", flush=True)
