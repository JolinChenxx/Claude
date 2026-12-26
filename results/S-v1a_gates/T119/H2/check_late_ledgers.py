import csv
import json
import math
from pathlib import Path

ROOT = Path("D:/sim_runs/T119/H2/integrated_fold_observer")
CHANNELS = ("wall", "laser", "radiation", "condensation", "packet", "drop", "electron")
FIELDS = ("mass", "cu", "pr", "pz", "energy")

def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

result = {}
for case in ("v1j", "v1q", "v1r", "v1r_covered"):
    result[case] = {}
    parcel_reference = None
    for folder in sorted((ROOT / case).glob("r*")):
        ledgers = [rows(p) for p in sorted(folder.glob("source_ledger_*.csv"))]
        assert len(ledgers) == int(folder.name[1:]), folder
        keys = lambda records: [(r["step"], r["t_ns"], r["dt_s"]) for r in records]
        assert all(keys(r) == keys(ledgers[0]) for r in ledgers), folder
        residual = {}
        for field in FIELDS:
            greatest = 0.0
            for group in zip(*ledgers):
                gas = [float(r[f"gas_{ch}_{field}"]) for r in group for ch in CHANNELS]
                opposite = [float(r[f"opposite_{ch}_{field}"]) for r in group for ch in CHANNELS]
                assert all(a == -b for a, b in zip(gas, opposite)), (folder, field)
                actual = math.fsum(float(r[f"observed_{field}"]) for r in group)
                expected = math.fsum(gas)
                gross = math.fsum(abs(x) for x in gas)
                greatest = max(greatest, abs(actual - expected) / gross if gross else abs(actual - expected))
            residual[field] = greatest
        drop_mass = math.fsum(float(r["gas_drop_mass"]) for rank in ledgers for r in rank)
        summary = dict(owner_count=len(ledgers), committed_calls=len(ledgers[0]),
                       max_residual_scaled_by_transfer_gross=residual, gas_drop_mass_kg=drop_mass)
        if case.startswith("v1r"):
            series = rows(folder / "droplets.csv")
            if parcel_reference is None:
                parcel_reference = series
            assert series == parcel_reference, folder
            parcel = series[-1]
            launched, evaporated, airborne = (float(parcel[k]) for k in ("M_launched", "M_evaporated", "M_airborne"))
            summary.update(launched_kg=launched, evaporated_kg=evaporated, airborne_kg=airborne,
                           evaporation_vs_gas_kg=evaporated-drop_mass, airborne_closure_kg=launched-evaporated-airborne)
        result[case][folder.name] = summary
print(json.dumps(result, indent=2))
