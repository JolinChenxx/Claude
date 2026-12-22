from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from check_integrated_folds import check,parse
import math

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/v1q_exact_edge")
fixture = Path("D:/sim_runs/T116/coverage_pair_geometry/control")
geometry = Path("D:/sim_runs/T116/pair_mpi_geometry_fixture_retry/straddle")
root.mkdir()
mpi = Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
env = {k: v for k, v in os.environ.items() if not k.startswith("LIP_REPLAY")}
env.update(LIP_SOURCE_AUDIT="1", LIP_H2_AUDIT="1")
start = float((fixture / "remap_in/remap.txt").read_text())
stop=start+0.00001
length_unit=1e-4*1e-2
time_unit=length_unit/(1e5*1e-2)
plateau=start*time_unit
elapsed=plateau-4.2e-8
edge=0.25
guess=edge*length_unit/elapsed
neighbors={guess}
for direction in (0,math.inf):
    x=guess
    for _ in range(8):
        x=math.nextafter(x,direction)
        neighbors.add(x)
front=lambda v:v*elapsed/length_unit
speeds={"below":max(v for v in neighbors if front(v)<edge),
        "exact":next(v for v in sorted(neighbors) if front(v)==edge),
        "above":min(v for v in neighbors if front(v)>edge)}

def set_parameter(ini,key,value):
    ini,count=re.subn(rf"(?m)^{key}\s+\S+",f"{key} {value}",ini)
    assert count==1,key
    return ini

for case,speed in speeds.items():
    source=fixture
    params={"DROP_A0":0,"DROP_VD":repr(speed),"DROP_TPL":repr(plateau)}
    branch = root / case
    branch.mkdir()
    ini = set_parameter((source / "pluto.ini").read_text(), "tstop", f"{stop:.17g}")
    for key, value in params.items():
        ini = set_parameter(ini, key, value)
    baseline = None
    for ranks in (1, 16, 15):
        dest = branch / f"r{ranks:02d}"
        dest.mkdir()
        exe = tools / f"combined_fold_obs_{'serial' if ranks == 1 else 'mpi'}/pluto.exe"
        manifest = json.loads((exe.parent / "build.json").read_text())
        with exe.open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == manifest["sha256"]
        for name in ("lip_tables", "remap_in"):
            shutil.copytree(source / name, dest / name)
        (dest / "pluto.ini").write_text(ini)
        while True:
            total, busy = host_busy()
            if busy + ranks <= .9 * total:
                break
            time.sleep(15)
        cmd = [str(exe)] if ranks == 1 else [str(mpi), "-n", str(ranks), str(exe), "-dec", str(ranks), "1"]
        with (dest / "stdout.log").open("wb") as f:
            proc = subprocess.Popen(cmd, cwd=dest, env=env, stdout=f, stderr=subprocess.STDOUT)
            print(f"{case} ranks={ranks} PID={proc.pid} projected={busy + ranks:.2f}/{total:.0f}", flush=True)
            rc = proc.wait()
        (dest / "outcome.json").write_text(json.dumps(dict(pid=proc.pid, returncode=rc)))
        assert rc == 0, (case, ranks, rc)
        index = [line.split() for line in (dest / "dbl.out").read_text().splitlines()]
        fields = [(dest / f"data.{int(row[0]):04d}.dbl").read_bytes() for row in index]
        if baseline is None:
            baseline = index, fields
        assert baseline == (index, fields), (case, ranks, "DBL/index mismatch")
        evidence = check(branch)
        names = evidence[dest.name]["counts"]
        required = {"drop_W"}
        assert required <= names.keys(), (case, ranks, names)
        (branch / "verified.json").write_text(json.dumps(evidence, indent=2))
        print(f"PASS {case} ranks={ranks}: {names}", flush=True)

        records=[r for r in parse(dest/"h2_terms.bin") if r.site=="drop_W"]
        eligible_rows=sorted({slot%r.width for r in records
                              for slot,eligible in enumerate(r.entries[::9]) if eligible})
        expected=[0 if case=="below" else 1]
        assert eligible_rows==expected,(case,ranks,front(speed).hex(),eligible_rows,expected)
        row=dict(clock_plateau_s=plateau,drop_speed_m_s=speed,front_um=front(speed),
                 front_word=front(speed).hex(),eligible_axial_indices=eligible_rows)
        (dest/"verified_edge.json").write_text(json.dumps(row,indent=2))
        print(f"PASS {case} ranks={ranks}: front={front(speed).hex()} axial indices={eligible_rows}",flush=True)
