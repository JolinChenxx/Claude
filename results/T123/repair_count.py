from pathlib import Path
import json,re
root=Path("D:/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15")
rx=re.compile(rb"ConsToPrim: rhoe < 0 or T < T_CUT_RHOE;\s+@step = (\d+)")
records={}
for p in root.glob("pluto*.log"):
    count=0
    first=None
    for row in p.open("rb"):
        m=rx.search(row)
        if not m:
            continue
        step=int(m[1])
        if first is None:
            first=step
        if step>55776:
            break
        count+=1
    records[p.name]=dict(first_repair=first,events_through_step_55776=count)
print(json.dumps(records,indent=2))
