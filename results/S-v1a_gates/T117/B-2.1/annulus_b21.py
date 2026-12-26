from pathlib import Path
from fractions import Fraction
import math
import hashlib
import json
local=Path(__file__).parent
s=(local/"shared_v2.py").read_text(encoding="utf-8")
exec(s[:s.index("audit=r")].replace('shared_v2")','annulus_b21")').replace('root.mkdir()', 'root.mkdir(exist_ok=True)'))
exe=tools/"be_piston_ideal/pluto.exe"
assert hashlib.sha256(exe.read_bytes()).hexdigest()=="04401f8279f16b1d4a6cc2f8c6b569ea0adc92ac5bdc32493ffa227bf352b863"
spec=repo/"results/S-v1a_gates/astra_1219K_annulus_spec.md"
assert hashlib.sha256(spec.read_bytes()).hexdigest().startswith("6304a3b86a736961")
original_root=Path(r"D:/sim_runs/T117/annulus_b2")
refbin=original_root/"annulus_reference.exe"
print(f"Reusing B-2 reference executable SHA256 {hashlib.sha256(refbin.read_bytes()).hexdigest()}",flush=True)
exec((local/"annulus_b21_check.py").read_text(encoding="utf-8"))
