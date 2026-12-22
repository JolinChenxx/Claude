import hashlib,json,os,re,shutil,subprocess,time
from pathlib import Path
from fixture_build_helpers import tools,repo,host_busy
from verify import verify

root=Path("D:/sim_runs/T119/H2/closure_1222F_matrix")
root.mkdir()
fixture=Path("D:/sim_runs/T116/coverage_pair_geometry/control")
library=tools/"closure_native_fpu/tables.dll"
mpi=r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
start=float((fixture/"remap_in/remap.txt").read_text())
env0={k:v for k,v in os.environ.items() if not k.startswith("LIP_")}
env0.update(LIP_SOURCE_AUDIT="1",LIP_H2_AUDIT="1")

def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

for case,mass in (("limited",1.e-4),("free",1.e-14)):
    canonical=None
    fields=None
    for variant in ("combined","reference"):
        for ranks in (1,16,15):
            dest=root/f"{case}_{variant}_{ranks}"
            dest.mkdir()
            exe=tools/f"closure_{variant}_{'serial' if ranks==1 else 'mpi'}"/"pluto.exe"
            build=json.loads((exe.parent/"build.json").read_text())
            assert sha(exe)==build["sha256"]
            for name in ("lip_tables","remap_in"):
                shutil.copytree(fixture/name,dest/name)
            ini=(fixture/"pluto.ini").read_text()
            for key,value in (("tstop",start+0.00005),("DROP_M",3.0*mass)):
                ini,n=re.subn(rf"(?m)^{key}\s+\S+",f"{key} {value:.17g}",ini)
                assert n==1
            (dest/"pluto.ini").write_text(ini)
            hashes={str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob("*")) if p.is_file()}
            (dest/"inputs.json").write_text(json.dumps(dict(hashes=hashes,build=build,mass=mass),indent=2))
            while True:
                total,busy=host_busy()
                if busy+ranks<=.9*total: break
                time.sleep(15)
            cmd=[str(exe)] if ranks==1 else [mpi,"-n",str(ranks),str(exe),"-dec",str(ranks),"1"]
            cmd.extend(["-maxsteps","3"])
            with (dest/"stdout.log").open("wb") as out:
                proc=subprocess.Popen(cmd,cwd=dest,env=env0|{"LIP_CLOSURE_MASS":repr(mass)},stdout=out,stderr=subprocess.STDOUT)
                print(dest.name,proc.pid,f"projected={busy+ranks:.2f}/{total}",flush=True)
                rc=proc.wait()
            (dest/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,returncode=rc)))
            assert rc==0,(dest,rc)
            try:
                report=verify(dest,library)
                assert report["inventory_limited"]>0
                assert report["active"]>0 if case=="limited" else report["active"]==0 and report["unrestricted"]>0
                if canonical is None:
                    canonical=report["canonical_sha256"]
                assert report["canonical_sha256"]==canonical,(dest,report["canonical_sha256"],canonical)
                snapshot={p.name:sha(p) for p in dest.glob("data.*.dbl")}
                if fields is None: fields=snapshot
                assert snapshot==fields,(dest,snapshot,fields)
                report["snapshot_sha256"]=snapshot
            except AssertionError as e:
                (dest/"first_mismatch.json").write_text(json.dumps(dict(detail=repr(e.args)),indent=2))
                raise
            (dest/"verification.json").write_text(json.dumps(report,indent=2))
            print(f"PASS {dest.name}: active {report['active']}, unrestricted {report['unrestricted']}, inventory cap {report['inventory_limited']}",flush=True)

