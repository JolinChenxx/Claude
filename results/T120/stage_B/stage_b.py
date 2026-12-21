"""Run the registered T120 diagnostic it0 after fail-closed input checks."""
from datetime import datetime
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np
import yaml
from lipsim import batch, params
from lipsim.tables.build import read_bin

tools=Path("D:/sim_tools/T120")
high=Path("D:/sim_runs/T078/pe2_thin_g0wr_v1x9_r3/it15")
checkout=Path("D:/sim_tools/T078_fix_91561")
env=dict(os.environ)
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()


def record(path, contents):
    temporary=path.with_suffix(".tmp")
    temporary.write_text(json.dumps(contents,indent=2)+"\n",encoding="utf-8")
    temporary.replace(path)


def admit(ranks):
    while True:
        total,busy=host_busy()
        if busy+ranks<=.9*total:
            return [busy+ranks,total]
        time.sleep(15)


def fields(ini):
    return {row[0]:row[1:] for line in ini.splitlines()
            if (row:=line.split()) and not line.startswith(("[","#"))}


cfg=yaml.safe_load((tools/"it0.yaml").read_text())
spec,=cfg["numerics"]["runs"]
case=Path(spec["case"])
rd=Path(cfg["root"])/spec["id"]/"it0"
src=rd/"source"
tables=rd/"lip_tables"
exe=Path(cfg["pluto_exe"])
expected={
    "exe":"363d443afc654950ff396bac837d12f25531c019c454a60f9f31181cb3ffec0a",
    "eos.bin":"8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb",
    "opt.bin":"b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53",
}
assert digest(exe)==expected["exe"]
assert (spec["grid"],spec["nec"],spec["procs"],spec["tstop_ns"],
        spec["start_it"],spec["picard"],spec["src_on"],spec["rmax_par"])==("G0wr","thin",16,800,0,0,1,1000)
assert not ({"prev_run","fixed_source_dir","overrides"} & spec.keys())
config=params.resolve(yaml.safe_load(case.read_text()))
assert config["laser"]==dict(energy=.00032,diameter_1e2=31e-6,fwhm=60e-9)
assert config["target"]["spatter_speed"]==344
assert config["numerics"]["rings"]==24 and config["numerics"]["r_max_over_w"]==2.5
assert config["numerics"]["dt_ns"]==.05
high_cfg=params.resolve(yaml.safe_load(Path("D:/sim_runs/T078_it12_case.yaml").read_text()))
assert config["target"]==high_cfg["target"] and config["numerics"]==high_cfg["numerics"]
for name in ("eos.bin","opt.bin"):
    assert digest(Path(cfg["tables"])/name)==digest(high/"lip_tables"/name)==expected[name]
if shutil.disk_usage(Path("D:/")).free<20_000_000_000:
    raise RuntimeError("D: has less than 20 GB available for it0")
resume = "--resume-target" in sys.argv
if resume:
    assert src.is_dir() and (rd/"resolved_inputs.json").is_file() and not (rd/"launch.json").exists()
    saved=json.loads((rd/"resolved_inputs.json").read_text())
    assert saved["case_sha256"]==digest(case) and saved["batch_sha256"]==digest(tools/"it0.yaml")
    assert saved["target_module_sha256"]==digest(checkout/"src/lipsim/target/build.py")
else:
    rd.mkdir(parents=True)
    tables.mkdir()
    started=datetime.now().astimezone().isoformat()
    record(rd/"resolved_inputs.json",dict(started=started,iteration=0,
        parent=None,case=config,spec=spec,batch_sha256=digest(tools/"it0.yaml"),
        case_sha256=digest(case),binary_sha256=expected["exe"],table_sha256=expected,
        target_module_sha256=digest(checkout/"src/lipsim/target/build.py"),
        registry_sha256=params.registry_hash()))
    for name in ("eos.bin","opt.bin"):
        shutil.copyfile(Path(cfg["tables"])/name,tables/name)
    target_command=[sys.executable,"-B","-m","lipsim.target.build","--case",str(case),
                    "--out",str(src),"--t-end-ns","800"]
    projection=admit(1)
    with (rd/"target.log").open("wb") as stream:
        proc=subprocess.Popen(target_command,cwd=checkout,env=env,stdout=stream,stderr=subprocess.STDOUT)
        print(f"target PID={proc.pid} projected={projection}",flush=True)
        record(rd/"target_launch.json",dict(pid=proc.pid,command=target_command,projected=projection))
        rc=proc.wait()
    if rc:
        record(rd/"outcome.json",dict(stage="target",pid=proc.pid,exit_code=rc))
        raise RuntimeError("target builder failed")
meta=json.loads((src/"source_meta.json").read_text())
assert meta["picard_iteration"]==0 and meta["shielding_from"] is None
assert not meta["wall_pressure_from_previous_run"] and meta["phase_explosion"]=="near_critical_v2"
binary=src/"target_source.bin"
assert digest(binary)==meta["bin_sha256"]
axes,terms=read_bin(binary)
with np.load(src/"target_source.npz") as npz:
    assert npz["trans_used"].shape==npz["pwall_used"].shape==(axes["t"].size,24)
    assert np.all(npz["trans_used"]==1.) and np.all(npz["pwall_used"]==0.)
    assert axes["t"][0]==0 and abs(axes["t"][-1]-800e-9)<1e-18
    assert np.allclose(np.diff(axes["t"]),.05e-9,rtol=1e-10,atol=0)
    assert np.array_equal(axes["r"],np.linspace(0,2.5*(31e-6/2),24))
    assert set(terms)=={"mdot","Tv","rhov","uv","Ts","A","mdot_pe","T_pe","Mpe_cum","Kpe_cum"}
    assert all(np.array_equal(v,npz[k]) and np.isfinite(v).all() for k,v in (axes|terms).items())

shutil.copyfile(binary,tables/binary.name)
batch.write_crown_table(tables/"crown.txt",crater_only=True)
batch.write_crater_table(src/"melt_history.csv",tables/"crater.txt")
ini=batch.make_ini(config,spec["grid"],spec["nec"],spec["tstop_ns"],spec["src_on"],
    spec["rmax_par"],float(meta["vaporised_mass_kg"]),float(meta["melt_depth_mean_m"]),
    float(meta["melt_radius_m"]))
high_fields=fields((high/"pluto.ini").read_text())
low_fields=fields(ini)
derived={"E_PULSE","D_BEAM","DROP_M","DROP_A0","CRATER_D","CRATER_R","CROWN_W"}
differences={key for key in high_fields.keys()|low_fields.keys() if high_fields.get(key)!=low_fields.get(key)}
assert differences<=derived and {"E_PULSE","D_BEAM"}<=differences,(differences,derived)
assert [float(low_fields[k][0]) for k in ("E_PULSE","D_BEAM","FWHM","DROP_VD","NEC_LIMIT","tstop","analysis","dbl")]==[
    .00032,31e-6,60e-9,344.,0.,800.,.5,2.5]
(rd/"pluto.ini").write_text(ini,encoding="ascii")
preflight=dict(target_binary_sha256=digest(binary),fixed_drop_vd_m_s=344.,
    trans_used=1.,pwall_used_pa=0.,target_shape=[int(axes["t"].size),24],ini_changes=sorted(differences),
    sha256={path.relative_to(rd).as_posix():digest(path) for path in
            [*src.iterdir(),*tables.iterdir(),rd/"pluto.ini",rd/"resolved_inputs.json"]})
record(rd/"preflight.json",preflight)
assert preflight["sha256"]["lip_tables/target_source.bin"]==preflight["target_binary_sha256"]
assert preflight["sha256"]["lip_tables/eos.bin"]==expected["eos.bin"]
assert preflight["sha256"]["lip_tables/opt.bin"]==expected["opt.bin"]
assert digest(exe)==expected["exe"]
projection=admit(16)
cmd=[cfg["mpiexec"],"-n","16",str(exe),"-dec","16","1"]
start=time.monotonic()
with (rd/"pluto.log").open("wb") as stream:
    solver=subprocess.Popen(cmd,cwd=rd,env=env,stdout=stream,stderr=subprocess.STDOUT)
    record(rd/"launch.json",dict(pid=solver.pid,command=cmd,projected=projection,
        started=datetime.now().astimezone().isoformat(),preflight_sha256=digest(rd/"preflight.json")))
    print(f"PLUTO MPI PID={solver.pid} projected={projection}",flush=True)
    rc=solver.wait()
outcome=dict(stage="hydro",pid=solver.pid,exit_code=rc,wall_seconds=time.monotonic()-start)
record(rd/"outcome.json",outcome)
if rc:
    raise RuntimeError(f"hydro exited {rc}")
feedback=batch.merge_surftrans(rd)
if feedback is None:
    raise RuntimeError("completed hydro did not produce strict feedback")
outcome["feedback_sha256"]=digest(feedback)
record(rd/"outcome.json",outcome)

