from pathlib import Path
local=Path(__file__).parent
text=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
code=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(code[:code.index("audit=r")].replace('shared_v2")','gate1_pvte_v2")').replace("root.mkdir()","assert root.is_dir()"))
exec(text[text.index("def batch("):text.index("def flux(")])
exe=tools/"gate1_pvte_observer_v2/pluto.exe"
assert hashlib.sha256(exe.read_bytes()).hexdigest()=="6f4751f7304f4a77dbb3382f96ede38b3a394d1d6512046d157205a41e5b2e2a"
env["LIP_SOURCE_AUDIT"]="1"
env["LIP_SOURCE_AUDIT_SITES"]="9.75,0.125;10.25,0.125;31.25,0.625"
cases=[]
for ranks,tag in ((16,"g5_mirror_F_parallel"),(15,"g5_mirror_F_shift_parallel")):
    seed=Path("D:/sim_runs/T113")/tag
    parent=Path("D:/sim_runs/T117/inherited_f")/f"F_{ranks}"
    dst=root/parent.name
    dst.mkdir()
    shutil.copytree(parent/"lip_tables",dst/"lip_tables")
    shutil.copy2(parent/"pluto.ini",dst/"pluto.ini")
    for name in ("data.0017.dbl","dbl.out","grid.out","restart.out","wall_epochs.log"):
        shutil.copy2(seed/name,dst/name)
    cases.append((dst.name,(ranks,1),("-restart","17")))
batch(exe,cases)
