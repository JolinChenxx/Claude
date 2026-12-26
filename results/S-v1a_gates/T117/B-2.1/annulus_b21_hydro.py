from pathlib import Path
import itertools
local=Path(__file__).parent
s=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
exec(s[:s.index("exe=build(")].replace('inherited_stencils")','annulus_b21_hydro")'))
exec(s[s.index("def batch("):s.index("def flux(")])
source=Path(r"D:/sim_runs/T117/annulus_b2")
task="PlasmaPlume-T117-annulus-b21-reference"
while subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTask -TaskName {task}).State"],text=True).strip()=="Running":
    time.sleep(10)
assert int(subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTaskInfo -TaskName {task}).LastTaskResult"],text=True).strip())==0
projection_root=Path(r"D:/sim_runs/T117/annulus_b21")
cert=json.loads((projection_root/"references.json").read_text())
assert all(cert[str(sig)]["certified"] for sig in (1,-1))
frozen=tools/"be_piston_ideal"
exe=frozen/"pluto.exe"
assert hashlib.sha256(exe.read_bytes()).hexdigest()=="04401f8279f16b1d4a6cc2f8c6b569ea0adc92ac5bdc32493ffa227bf352b863"
main=(frozen/"main.c").read_text(encoding="utf-8")
marker="    if (cmd_line.jet != -1) SetJetDomain (&data, cmd_line.jet, runtime.log_freq, grd);"
assert main.count(marker)==1
main2=main.replace(marker,"    if (first_step) t117_annulus_ledger(&data, grd, g_stepNumber, 0.0);\n"+marker)
marker2="    g_time += g_dt;"
assert main2.count(marker2)==1
main2=main2.replace(marker2,marker2+"\n    t117_annulus_ledger(&data, grd, g_stepNumber+1, g_dt);")
include='#include "pluto.h"'
assert main2.count(include)==1
main2=main2.replace(include,include+"\n"+(local/"annulus_ledger.inc").read_text())
anchor="        lip_wall_flux (&sweep, nbeg-1, nend, dt, grid);"
wall=(frozen/"wall_move.c").read_text(encoding="utf-8")
companion=build("annulus_b21_observation",[("wall_move.c",wall,wall+(local/"annulus_mask_audit.inc").read_text()),("main.c",main,main2),
                                      ("update_stage.c",anchor,anchor+"\n"+(local/"annulus_stage.inc").read_text())])
cases=[]
for sig,N,m in itertools.product((1,-1),(500,1000),(4,2)):
    name=f"case_{sig}_{N}_{m}"
    seed=source/name
    for tag in ("frozen","ledger"):
        dest=root/f"{name}_{tag}"
        dest.mkdir()
        shutil.copy2(seed/"pluto.ini",dest/"pluto.ini")
        shutil.copytree(seed/"lip_tables",dest/"lip_tables")
        cases.append((tag,(dest.name,(16,1),())))
batch(exe,[case for tag,case in cases if tag=="frozen"])
batch(companion,[case for tag,case in cases if tag=="ledger"])
exec((local/"annulus_b21_collect.py").read_text(encoding="utf-8-sig"))

