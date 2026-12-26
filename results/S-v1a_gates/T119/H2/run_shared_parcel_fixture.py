from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from check_integrated_folds import check

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/shared_parcel_fixture")
fixture = Path("D:/sim_runs/T116/coverage_pair_geometry/control")
geometry = Path("D:/sim_runs/T116/pair_mpi_geometry_fixture_retry/straddle")
root.mkdir()
mpi = Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
env = {k: v for k, v in os.environ.items() if not k.startswith("LIP_REPLAY")}
env.update(LIP_SOURCE_AUDIT="1", LIP_H2_AUDIT="1",LIP_SHARED_PARCEL_FIXTURE="1")
start = float((fixture / "remap_in/remap.txt").read_text())
stop = start + .00005

def set_parameter(ini, key, value):
    ini, count = re.subn(rf"(?m)^{key}\s+\S+", f"{key} {value}", ini)
    assert count == 1, key
    return ini

for case, source, params in [("v1r_shared",fixture,{"DROP_M":"2e-14"})]:
    baseline_parcels=None
    branch = root / case
    branch.mkdir()
    ini = set_parameter((source / "pluto.ini").read_text(), "tstop", f"{stop:.17g}")
    for key, value in params.items():
        ini = set_parameter(ini, key, value)
    baseline = None
    for ranks in (1, 16, 15):
        dest = branch / f"r{ranks:02d}"
        dest.mkdir()
        exe = tools / f"combined_share_obs_{'serial' if ranks == 1 else 'mpi'}/pluto.exe"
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
        required = {"par_W", "par_ev"} if case.startswith("v1r") else {"drop_W"}
        assert required <= names.keys(), (case, ranks, names)
        (branch / "verified.json").write_text(json.dumps(evidence, indent=2))
        print(f"PASS {case} ranks={ranks}: {names}", flush=True)

        sidecars=[(dest/f"parcel_fixture_{i}.csv").read_bytes() for i in range(ranks)]
        assert len(set(sidecars)) == 1
        if baseline_parcels is None:
            baseline_parcels=sidecars[0]
        assert sidecars[0]==baseline_parcels
        rows=[line.split(",") for line in sidecars[0].decode("ascii").splitlines()]
        coefs=[r for r in rows if r[:2]==["coefficient","0"]]
        assert len(coefs)==2 and coefs[0][3]==coefs[1][3],coefs
        first_debit=next(r for r in rows if r[:3]==["debit","0","0"])
        assert float(first_debit[4])==1e-42 and float(first_debit[5])==0.0,first_debit
        assert not any(r[0]=="coefficient" and int(r[1])>0 and r[2]=="0" for r in rows)
        report=dict(initial_same_axial_row=int(coefs[0][3]),first_debit_kg=float(first_debit[4]),
                    first_remaining_kg=float(first_debit[5]),parcel_calls=sum(r[0]=="commit" for r in rows))
        (dest/"shared_parcels_verified.json").write_text(json.dumps(report,indent=2))
        print(f"PASS shared parcel exhaustion ranks={ranks}: {report}",flush=True)
