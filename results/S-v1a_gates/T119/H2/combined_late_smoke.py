from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/late_active_smoke")
fixture = Path("D:/sim_runs/T116/coverage_pair_geometry/control")
root.mkdir()
manifest = json.loads((tools / "build.json").read_text())
mpi = Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
env = {k: v for k, v in os.environ.items() if not k.startswith("LIP_REPLAY")}
env.update(LIP_SOURCE_AUDIT="1")
start = float((fixture / "remap_in/remap.txt").read_text())
ini, count = re.subn(r"(?m)^tstop\s+\S+", f"tstop {start + .00005:.17g}",
                     (fixture / "pluto.ini").read_text())
assert count == 1
baseline = None
for variant, layout, ranks in [
    ("reference", "serial", 1), ("reference", "mpi", 16),
    ("reference", "mpi", 15), ("combined", "serial", 1),
    ("combined", "mpi", 16), ("combined", "mpi", 15),
]:
    exe = tools / f"{variant}_{layout}" / "pluto.exe"
    with exe.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == manifest["builds"][variant][layout]["sha256"]
    dest = root / f"{variant}_{ranks}"
    dest.mkdir()
    for name in ("lip_tables", "remap_in"):
        shutil.copytree(fixture / name, dest / name)
    (dest / "pluto.ini").write_text(ini)
    while True:
        total, busy = host_busy()
        if busy + ranks <= .9 * total:
            break
        time.sleep(15)
    cmd = [str(exe)] if ranks == 1 else [str(mpi), "-n", str(ranks), str(exe), "-dec", str(ranks), "1"]
    with (dest / "stdout.log").open("wb") as f:
        proc = subprocess.Popen(cmd, cwd=dest, env=env, stdout=f, stderr=subprocess.STDOUT)
        print(f"{dest.name} PID={proc.pid} projected={busy + ranks:.2f}/{total:.0f}", flush=True)
        rc = proc.wait()
    (dest / "outcome.json").write_text(json.dumps(dict(pid=proc.pid, returncode=rc)))
    assert rc == 0, (dest.name, rc)
    index = [line.split() for line in (dest / "dbl.out").read_text().splitlines()]
    fields = [(dest / f"data.{int(row[0]):04d}.dbl").read_bytes() for row in index]
    if baseline is None:
        baseline = index, fields
    assert baseline == (index, fields), f"first cross-layout or cross-build output mismatch: {dest.name}"
    print(f"PASS {dest.name}: replay-off index and DBL identity; {len(index)} dumps", flush=True)
