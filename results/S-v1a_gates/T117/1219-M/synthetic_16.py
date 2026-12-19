from pathlib import Path
local=Path(__file__).parent
text=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
exec(text[:text.index("exe=build(")].replace('inherited_stencils")','synthetic_16")'))
exec(legacy[legacy.index("def wall("):legacy.index("\ncases=")])
exec(text[text.index("def batch("):text.index('gate="PlasmaPlume')])
exe=tools/"inherited_synthetic/pluto.exe"
assert hashlib.sha256(exe.read_bytes()).hexdigest()=="227ab420294f0b031a36b9a20f65a066f2bc333c88c5129fdaa9c5757d6cd4fb"
prior=Path("D:/sim_runs/T117/inherited_stencils")
cases=[]
for axis,speed in itertools.product((0,1),(0,20)):
    old=prior/f"synthetic_{axis}_{speed}_1"
    new=f"synthetic_{axis}_{speed}_16"
    target=root/new
    target.mkdir()
    shutil.copytree(old/"lip_tables",target/"lip_tables")
    shutil.copy2(old/"pluto.ini",target/"pluto.ini")
    control=root/f"control_{axis}_{speed}"
    control.mkdir()
    shutil.copy2(old/"pluto.0.log",control/"pluto.0.log")
    cases.append((new,(16,1) if axis==0 else (1,16),()))
batch(exe,cases)
for axis,speed in itertools.product((0,1),(0,20)):
    compare(f"control_{axis}_{speed}",f"synthetic_{axis}_{speed}_16",axis,True)
print("PASS all four 16-rank synthetic cases",flush=True)
