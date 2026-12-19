from pathlib import Path
import itertools
local=Path(__file__).parent
import json
import numpy as np
root=Path("D:/sim_runs/T117/annulus_b21_hydro")
source=Path("D:/sim_runs/T117/annulus_b2")
projection_root=Path("D:/sim_runs/T117/annulus_b21")
cert=json.loads((projection_root/"references.json").read_text())
assert all(cert[str(sig)]["certified"] for sig in (1,-1))
exec((local/"annulus_b21_collect.py").read_text(encoding="utf-8-sig"))
