"""Summarize the full offline archive without changing the frozen tables."""
import gzip
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
def load(layout):
    with gzip.open(root/f"pe_shadow_{layout}.jsonl.gz","rt") as stream:
        return [json.loads(line) for line in stream]

left,right=load(16),load(15)
assert len(left)==len(right)==126
first={}
controls={}
for layout,rows in ((16,left),(15,right)):
    count={"Knight":0,"PE":0,"merge":0}
    for row in rows:
        for ring,entry in row["rings"].items():
            for channel in ("Knight","PE"):
                count[channel]+=int(f"{channel}_admitted" in entry["operands"])
            count["merge"]+=int("captured_merge" in entry)
            for channel,old,new in (
                ("PE",entry.get("independent_old_pe"),entry.get("independent_shadow_pe")),
                ("merged gas",entry.get("old_merged_gas_extensive"),entry.get("serial_merged_gas_extensive")),
                ("writer prediction",entry.get("old_replay_off_writer_prediction"),
                 entry.get("serial_replay_off_writer_prediction")),
            ):
                if old!=new:
                    first.setdefault(f"{layout} {channel}",dict(step=row["step"],ring=int(ring),old=old,serial=new))
            gas=entry.get("old_merged_gas_extensive")
            writer=entry.get("old_replay_off_writer_prediction")
            if gas!=writer:
                first.setdefault(f"{layout} rounding forms differ",dict(step=row["step"],ring=int(ring),
                                                                          merged_gas=gas,writer_prediction=writer))
    assert count=={"Knight":6678,"PE":500,"merge":1008},count
    controls[str(layout)]=count
for a,b in zip(left,right,strict=True):
    assert (a["step"],a["serial"],a["serial_norm"])==(b["step"],b["serial"],b["serial_norm"])
    if a["old"]!=b["old"]:
        first.setdefault("old layout reduction",dict(step=a["step"],cut16=a["old"],cut15=b["old"],serial=a["serial"]))
assert first["old layout reduction"]["step"]==7684
print(json.dumps(dict(counts=controls,first_differences=first,
                      equal_serial_reductions_and_quotients=126),indent=2))
