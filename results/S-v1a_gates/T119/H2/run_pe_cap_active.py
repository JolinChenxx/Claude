from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from check_integrated_folds import check
from lipsim.tables.build import read_bin,write_bin
import hashlib
import numpy as np

tools = Path(__file__).resolve().parent
root = Path("D:/sim_runs/T119/H2/pe_capacity_active_fixture")
fixture = Path("D:/sim_runs/T116/coverage_pair_geometry/control")
geometry = Path("D:/sim_runs/T116/pair_mpi_geometry_fixture_retry/straddle")
root.mkdir()
mpi = Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
queue = Path("D:/sim_tools/T109/queue.py").read_text()
exec(queue[queue.index("def host_busy():"):queue.index("def reap():")])
env = {k: v for k, v in os.environ.items() if not k.startswith("LIP_REPLAY")}
env.update(LIP_SOURCE_AUDIT="1", LIP_H2_AUDIT="1", LIP_CAP_AUDIT="1")
start = float((fixture / "remap_in/remap.txt").read_text())
stop = start + .00005

def set_parameter(ini, key, value):
    ini, count = re.subn(rf"(?m)^{key}\s+\S+", f"{key} {value}", ini)
    assert count == 1, key
    return ini

for case, scale in [("cap_free",0.01),("cap_binding",8)]:
    source, params=fixture, {}
    branch = root / case
    branch.mkdir()
    ini = set_parameter((source / "pluto.ini").read_text(), "tstop", f"{stop:.17g}")
    for key, value in params.items():
        ini = set_parameter(ini, key, value)
    baseline = None
    baseline_cap = None
    for ranks in (1, 16, 15):
        dest = branch / f"r{ranks:02d}"
        dest.mkdir()
        exe = tools / f"combined_cap_obs_{'serial' if ranks == 1 else 'mpi'}/pluto.exe"
        manifest = json.loads((exe.parent / "build.json").read_text())
        with exe.open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == manifest["sha256"]
        for name in ("lip_tables", "remap_in"):
            shutil.copytree(source / name, dest / name)
        (dest / "pluto.ini").write_text(ini)
        table=dest/"lip_tables/target_source.bin"
        axes,fields=read_bin(table)
        # Freeze the nearest nonzero archived profile over the short fixture clock.
        live=np.flatnonzero(np.max(fields["mdot_pe"],axis=1)>0)
        source_row=int(live[np.argmin(np.abs(axes["t"][live]-start*1e-9))])
        band=(axes["t"]>=(start-0.1)*1e-9)&(axes["t"]<=(stop+0.1)*1e-9)
        fields["mdot_pe"][band]=fields["mdot_pe"][source_row]*scale
        fields["T_pe"][band]=fields["T_pe"][source_row]
        write_bin(table,axes,fields)
        (dest/"source_fixture.json").write_text(json.dumps(dict(
            synthetic_mdot_pe_scale=scale,archived_profile_s=float(axes["t"][source_row]),sha256=hashlib.sha256(table.read_bytes()).hexdigest()),indent=2))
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
        required = {"PE-m_gas", "par_W", "par_ev"}
        assert required == set(names), (case, ranks, names)
        (branch / "verified.json").write_text(json.dumps(evidence, indent=2))
        print(f"PASS {case} ranks={ranks}: {names}", flush=True)


        rows={}
        for path in sorted(dest.glob("cap_audit_*.csv")):
            for line in path.read_text().splitlines():
                step,ring,pre,cap,used=line.split(",")
                key=(int(step),int(ring))
                assert key not in rows
                p,c,u=map(float,(pre,cap,used))
                assert min(p,c).hex()==u.hex(),(case,ranks,key,pre,cap,used)
                rows[key]=(p,c,u)
        assert rows
        hits=sum(p>c for p,c,_ in rows.values())
        assert hits>0 if scale>1 else hits==0,(case,ranks,hits)
        if baseline_cap is None:
            baseline_cap=rows
        assert rows==baseline_cap,(case,ranks)
        canonical=[(key,[value.hex() for value in rows[key]]) for key in sorted(rows)]
        (dest/"capacity_verified.json").write_text(json.dumps(dict(
            admitted=len(rows),limited=hits,canonical_sha256=hashlib.sha256(
                json.dumps(canonical).encode("ascii")).hexdigest()),indent=2))
        print(f"PASS {case} ranks={ranks}: {hits} binding out of {len(rows)} live visits",flush=True)

