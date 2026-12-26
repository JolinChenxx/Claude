from pathlib import Path
import csv
local=Path("D:/sim_tools/T117")
text=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
code=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(code[:code.index("audit=r")].replace("root.mkdir()","pass"))
exec(text[text.index("def batch("):text.index("def flux(")])
root=Path("D:/sim_runs/T119/H2/combined_production_native_split")
root.mkdir()
exe=Path("D:/sim_tools/T119/H2/combined_mpi/pluto.exe")
manifest=json.loads(Path("D:/sim_tools/T119/H2/build.json").read_text())
assert hashlib.sha256(exe.read_bytes()).hexdigest()==manifest["builds"]["combined"]["mpi"]["sha256"]
env={k:v for k,v in env.items() if not k.startswith("LIP_REPLAY")}
seed=Path(r"D:/sim_runs/T117/inherited_f/F_16")
def stage(name,src,idx):
    dest=root/name
    dest.mkdir()
    shutil.copytree(src/"lip_tables",dest/"lip_tables")
    for f in ("pluto.ini","grid.out","dbl.out","restart.out","wall_epochs.log",f"data.{idx:04d}.dbl"):
        shutil.copy2(src/f,dest/f)
    return dest
ref=stage("continuous",seed,18)
ini=(ref/"pluto.ini").read_text()
ini=re.sub(r"(?m)^tstop\s+\S+","tstop 45.15",ini)
ini=re.sub(r"(?m)^dbl\s+.*$","dbl 0.04 -1 single_file",ini)
(ref/"pluto.ini").write_text(ini)
batch(exe,[("continuous",(16,1),("-restart","18"))])
rows=[line.split() for line in (ref/"dbl.out").read_text().splitlines()]
eligible=[r for r in rows if 45.02<float(r[1])<45.12 and (ref/f"data.{int(r[0]):04d}.dbl").exists()]
assert eligible,rows[-6:]
idx=int(eligible[0][0])
split=stage("split",ref,idx)
batch(exe,[("split",(16,1),("-restart",str(idx)))])
def final(d):
    row=(d/"dbl.out").read_text().splitlines()[-1].split()
    return row,(d/f"data.{int(row[0]):04d}.dbl").read_bytes(),np.loadtxt(d/"wall_epochs.log")[-1]
a,x,u=final(ref)
b,y,v=final(split)
assert float(a[1])==45.15 and a[1:4]==b[1:4] and x==y
assert np.isfinite(np.frombuffer(x,dtype="<f8")).all() and np.max(np.abs(u-v))<=1e-10
for rank in range(16):
    def ledger(d):
        with (d/f"source_ledger_{rank}.csv").open(newline="") as file:
            return list(csv.DictReader(file))
    cut=int(eligible[0][3])
    assert [row for row in ledger(ref) if int(row["step"])>=cut]==ledger(split),rank
print(f"PASS production native split checkpoint {idx}, step {eligible[0][3]}, final {a[1]}, identical fields and owner ledgers; epoch max={np.max(np.abs(u-v)):.17g}",flush=True)

