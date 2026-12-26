from pathlib import Path
import json
import struct
import numpy as np

root = Path("D:/sim_runs/T117/frame63_cut_v2")
def unpack(s):
    return struct.unpack(">d",bytes.fromhex(s))[0]
def read_case(name):
    folder=root/name
    records={}
    for log in folder.glob("pluto.*.log"):
        for line in log.read_text().splitlines():
            if line.startswith("T117_FRAME63 26669 "):
                _, step, stage, face, *data=line.split()
                records.setdefault((stage,face),[]).append(data)
    return records
shared=read_case("shared_9")
local=read_case("local_16")
result={}
for key, entries in sorted(shared.items()):
    baseline=local[key][0]
    current=entries[0]
    a,b=map(lambda row:np.array([unpack(s) for s in row]),(current,baseline))
    result["/".join(key)]=dict(shared_copies=len(entries),same_bits=current==baseline,
        timestep=[a[1],b[1]],flags=a[2:4].tolist(),
        max_primitive=float(np.max(np.abs((a-b)[4:-1].reshape(-1,5)[:,:2]))),
        max_flux=float(np.max(np.abs((a-b)[8:-1:5]))),
        split_pressure_difference=float(a[-1]-b[-1]))
a,b=[root/name for name in ("shared_9","local_16")]
for folder in (a,b):
    assert json.loads((folder/"outcome.json").read_text())["exit_code"]==0
    assert (folder/"data.0026.dbl").exists()
for k in ("1/20","2/20"):
    assert result[k]["same_bits"] and result[k]["shared_copies"]==2
x,y=(np.fromfile(folder/"data.0026.dbl",dtype="<f8").reshape(-1,270,188) for folder in (a,b))
result["owned_fields"]={"bitwise":bool(np.array_equal(x.view("u8"),y.view("u8"))),
                         "max_abs_by_field":np.max(np.abs(x-y),axis=(1,2)).tolist()}
def epochs(folder):
    rows=[line.split() for line in (folder/"wall_epochs.log").read_text().splitlines()
          if line and not line.startswith("#") and int(line.split()[0])>=26668]
    return np.array(rows,dtype=float)
ea,eb=epochs(a),epochs(b)
assert np.array_equal(ea[:,[0,1,2,3,9,10,11,12,13,-1]],eb[:,[0,1,2,3,9,10,11,12,13,-1]])
result["epochs"]={"terminal":ea[-1].tolist(),"max_abs_by_column":np.max(np.abs(ea-eb),axis=0).tolist()}
assert np.all(ea[:,[11,12,13]]==0) and np.max(ea[:,14])<=1e-12
(root/"local_comparison.json").write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
