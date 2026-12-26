from pathlib import Path
import csv
import json
import sys
from hashlib import file_digest
sys.path.insert(0,str(Path("results/S-v1a_gates/T118").resolve()))
from replay_exact import HEADER, read_rpl2, read_receipt_audit, reconcile_reader
root=Path("D:/sim_runs/T118/H1/active_pair_declared_start")
unit=(1e-4*1e-2)/(1e5*1e-2)
summary=[]
for rank in range(2):
    lane=root/"writer"/f"replay_{rank}.bin"
    with lane.open("rb") as f:
        header=HEADER.unpack(f.read(HEADER.size))
    span=header[3:5]
    owned=header[-3:-1]
    calls,packets=read_rpl2(lane,rank,2,owned,span,unit,header[-1])
    source=read_receipt_audit(root/"writer"/f"replay_receipts_{rank}.csv",owned,unit)
    received=read_receipt_audit(root/"matched"/f"replay_receipts_{rank}.csv",owned,unit)
    assert [a[0] for a in source[0]]==[a[0] for a in received[0]]
    residual=reconcile_reader(calls,packets,received,span,lambda step,ring:3)
    summary.append(dict(rank=rank,span=span,records=len(calls),shares=len(received[1]),relative_by_component=[str(value) for value in residual]))
print(json.dumps(dict(lanes=summary,writer=json.loads((root/"writer/outcome.json").read_text()),
                      reader=json.loads((root/"matched/outcome.json").read_text())),indent=2))
