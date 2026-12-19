from pathlib import Path
import json
from amendment_h_table import ROOT, TOOLS, CASE, sha

local=Path(__file__).parent
code=(local/"gate1_pvte.py").read_text(encoding="utf-8-sig")
prefix=code[:code.index("# Check the independently pinned")]
prefix=prefix.replace("gate1_pvte_v2","amendment_h_ledger").replace("gate1_pvte_observer_v2","amendment_h_observer")
prefix=prefix.replace('inc("gate1_hydro.inc")','inc("amendment_h_hydro.inc")')
prefix=prefix.replace('first_step && !lip_wall_table_on()','first_step && (g_stepNumber==0 || !lip_wall_table_on())')
mask_code=(local/"amendment_h_mask.inc").read_text(encoding="ascii")
hook='''
before("wall_move.c","void lip_wall_epoch(Data *d, Grid *grid)",mask_code)
change("wall_move.c","  if ((long)g_stepNumber == ep_step && solid_c != NULL) return;",
       "  if ((long)g_stepNumber == ep_step && solid_c != NULL) { h_wall_repeats++; return; }")
before("wall_move.c","  epoch_record(grid, k, nchg, 1, first);","  h_mask_record(grid,k);")
'''
prefix=prefix.replace('exe=build("amendment_h_observer",patches)',hook+'\nexe=build("amendment_h_observer",patches)')
exec(prefix)
pair_task="PlasmaPlume-T117-amendment-H-pair"
while subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTask -TaskName {pair_task}).State"],text=True).strip()=="Running":
    time.sleep(10)
pair_result=subprocess.check_output([ps,"-NoProfile","-Command",f"(Get-ScheduledTaskInfo -TaskName {pair_task}).LastTaskResult"],text=True).strip()
assert int(pair_result)==0,"replacement pair did not clear"
pre=json.loads((ROOT/"preflight.json").read_text())
dest=root/"diagnostic_writer_46"
dest.mkdir()
assert sha(ROOT/"inputs/wall.bin")==pre["control_wall_sha256"]
shutil.copytree(ROOT/"inputs",dest/"lip_tables")
shutil.copy2(CASE/"pluto.ini",dest/"pluto.ini")
env.update(LIP_REPLAY="write", LIP_SOURCE_AUDIT="1", LIP_RKL_RATE_AUDIT="1",
           LIP_SOURCE_AUDIT_SITES="2.25,0.125;2.75,0.125;4.25,0.125;8.75,0.125")
batch(exe,[(dest.name,(16,1),())])
