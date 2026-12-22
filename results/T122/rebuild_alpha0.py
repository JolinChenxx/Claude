from __future__ import annotations
import json, shutil, sys
from pathlib import Path
import yaml
TOOLS=Path(r"D:\sim_tools\T078_fix_91561")
sys.path.insert(0,str(TOOLS/"src"))
SEED=Path(r"D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15")
RUN=Path(r"D:\sim_runs\T122_audit\alpha0")
TABLES=Path(r"D:\sim_runs\tables\v1d_kz")
BASE=TOOLS/"configs/cases/v1rsxgpe2_pr_high.yaml"
CASE=Path(r"D:\sim_runs\T122_audit\case_alpha0.yaml")
ALPHA=0.0
if RUN.exists():
    files=list(RUN.rglob("*"))
    allowed={RUN/"lip_tables/eos.bin", RUN/"lip_tables/opt.bin"}
    if any(q.is_file() and q not in allowed for q in files): raise FileExistsError(f"refusing to overwrite staged files in {RUN}")
else:
    (RUN/"source").mkdir(parents=True)
    (RUN/"lip_tables").mkdir(parents=True)
cfg=yaml.safe_load(BASE.read_text(encoding="utf-8"))
cfg["numerics"]["picard_relax"]=ALPHA
CASE.write_text(yaml.safe_dump(cfg,sort_keys=False,allow_unicode=True),encoding="utf-8")
for fn in ("eos.bin","opt.bin"):
    shutil.copy2(TABLES/fn,RUN/"lip_tables"/fn)
from lipsim.target.build import main as build_target
args=["--case",str(CASE),"--out",str(RUN/"source"),"--shielding",str(SEED),"--t-end-ns","800","--relax-pwall"]
print("BUILD",json.dumps({"run":str(RUN),"seed":str(SEED),"alpha":ALPHA,"args":args}),flush=True)
build_target(args)
sm=json.loads((RUN/"source/source_meta.json").read_text(encoding="utf-8"))
shutil.copy2(RUN/"source/target_source.bin",RUN/"lip_tables/target_source.bin")
from lipsim import params as P
from lipsim.batch import make_ini,write_crown_table,write_crater_table
resolved=P.resolve(yaml.safe_load(CASE.read_text(encoding="utf-8")))
ini=make_ini(resolved,"G0wr","thin",800.0,1,1000.0,float(sm.get("vaporised_mass_kg",0.0)),float(sm.get("melt_depth_mean_m",0.0)),float(sm.get("melt_radius_m",0.0)))
(RUN/"pluto.ini").write_text(ini,encoding="utf-8")
write_crown_table(RUN/"lip_tables/crown.txt")
write_crater_table(RUN/"source/melt_history.csv",RUN/"lip_tables/crater.txt")
print("STAGED",json.dumps({"run":str(RUN),"picard_iteration":sm.get("picard_iteration"),"case":sm.get("case"),"alpha":ALPHA,"target_source_sha256":sm.get("bin_sha256")},sort_keys=True),flush=True)

