from pathlib import Path
import hashlib,json
local=Path(__file__).parent
text=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
code=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(code[:code.index("audit=r")].replace('shared_v2")','f_zero_46")'))
exec(text[text.index("def batch("):text.index("def flux(")])
gate="PlasmaPlume-T117-rkl-66"
while subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTask -TaskName {gate}).State"],text=True).strip()=="Running":
    time.sleep(10)
assert int(subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTaskInfo -TaskName {gate}).LastTaskResult"],text=True))==0
exe=tools/"mpi/pluto.exe"
observer=tools/"amendment_h_observer/pluto.exe"
def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
assert sha(exe)==json.loads((tools/"freeze.json").read_text())["binaries"]["mpi"]["sha256"]
assert sha(observer)=="674e79533102f204469d6890ea70e61a98ae4240360ff1e73724f42ef052d3d4"
seed=Path("D:/sim_runs/T117/inherited_f")
env.update(LIP_SOURCE_AUDIT="1", LIP_RKL_RATE_AUDIT="1",
           LIP_SOURCE_AUDIT_SITES="9.75,0.125;10.25,0.125;31.25,0.625")
for phase,binary in (("frozen",exe),("observed",observer)):
    cases=[]
    for ranks in (16,15):
        name=f"F_{ranks}_{phase}"
        source=seed/f"F_{ranks}"
        dest=root/name
        dest.mkdir()
        shutil.copytree(source/"lip_tables",dest/"lip_tables")
        shutil.copy2(source/"pluto.ini",dest/"pluto.ini")
        assert re.search(r"(?m)^tstop\s+46\s*$",(dest/"pluto.ini").read_text())
        cases.append((name,(ranks,1),()))
    batch(binary,cases)
