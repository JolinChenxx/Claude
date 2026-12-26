from pathlib import Path
import json
from amendment_h_table import ROOT, TOOLS, CASE, sha
from amendment_h_audit import audit_epochs, seal_writer

local=Path(__file__).parent
code=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(code[:code.index("audit=r")].replace("root.mkdir()",f"root=Path({str(ROOT)!r})\nassert root.is_dir()"))
exe=TOOLS/"mpi/pluto.exe"
pre=json.loads((root/"preflight.json").read_text())
assert sha(exe)==pre["frozen_sha256"]
assert sha(root/"inputs/wall.bin")==pre["control_wall_sha256"]
ini=(CASE/"pluto.ini").read_text()
assert re.search(r"(?m)^tstop\s+46\s*$",ini)
def setup(name):
    dest=root/name
    dest.mkdir()
    shutil.copytree(root/"inputs",dest/"lip_tables")
    (dest/"pluto.ini").write_text(ini)
    return dest

env["LIP_SOURCE_AUDIT"]="1"
env["LIP_SOURCE_AUDIT_SITES"]="2.25,0.125;2.75,0.125;4.25,0.125;8.75,0.125"
env["LIP_RKL_RATE_AUDIT"]="1"
writer=setup("diagnostic_writer_46")
env["LIP_REPLAY"]="write"
run([mpi,"-n","16",str(exe),"-dec","16","1"],writer,writer/"stdout.log",16)
geometry,epochs=audit_epochs(writer)
(root/"writer_geometry.json").write_text(json.dumps(geometry,indent=2))
manifest,streams=seal_writer(writer,epochs)
(root/"sealed_diagnostic.json").write_text(json.dumps(dict(files=manifest,streams=streams),indent=2))
print(f"PASS writer geometry and packet/open-interval preflight: {streams}",flush=True)

reader=setup("matched_reader_46")
env["LIP_REPLAY"]="read"
env["LIP_REPLAY_DIR"]=str(writer)
run([mpi,"-n","16",str(exe),"-dec","16","1"],reader,reader/"stdout.log",16)
for name,entry in manifest.items():
    assert sha(writer/name)==entry["sha256"]
read_geometry,read_epochs=audit_epochs(reader)
(root/"reader_geometry.json").write_text(json.dumps(read_geometry,indent=2))
print("PASS matched diagnostic read and epoch geometry; full F reconciliation remains separate",flush=True)
