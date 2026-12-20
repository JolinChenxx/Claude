import math
from check_item9 import compare_rows

def row(step, phase, time):
    values=[0.0]*25
    values[0],values[1],values[24]=map(float,(step,time,phase))
    return tuple(values)

plan=dict(seed_step=7, seed_epoch_hex=(15.0).hex(), terminal_step=11,
          later_analysis_steps=[8,10,11])
parent=[row(7,2,15),row(7,0,15),row(7,1,15),row(8,2,20),row(8,0,20),
        row(8,1,20),row(9,1,25),row(10,2,35),row(10,1,35),row(11,2,46)]
restart=parent[1:]
assert compare_rows(parent,restart,plan)["rows"]==7

ulp=list(restart)
modified=list(ulp[1])
modified[1]=math.nextafter(modified[1],math.inf)
ulp[1]=tuple(modified)
cases={
    "missing_seed_phase1": (parent, restart[:1]+restart[2:], "seed 7"),
    "duplicate_seed": (parent[:1]+parent, restart, "seed 7"),
    "missing_analysis": (parent, restart[:2]+restart[3:], "analysis rows"),
    "shared_missing_analysis": (parent[:3]+parent[4:], restart[:2]+restart[3:], "analysis rows"),
    "reordered_analysis": (parent, restart[:2]+restart[3:5]+restart[2:3]+restart[5:], "expected (8, 2)"),
    "one_ulp_time": (parent, ulp, "column 1"),
}
for name,(p,r,reason) in cases.items():
    try:
        compare_rows(p,r,plan)
    except ValueError as error:
        assert reason in str(error),(name,error)
        print(name,": rejected:",error)
    else:
        raise RuntimeError(f"{name} unexpectedly passed")
