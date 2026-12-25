"""SI parameter table from data/params/registry.yaml (copper-in-air case; ps-Ti entries left out).

Usage: python scripts/paper_param_table.py [--out docs/SI_PARAMETERS.md]
"""
import argparse
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[1]
GRADE = {"A": "Physical constants", "B": "Atomic and molecular data", "C": "Material and transport properties",
         "D": "Conditions stated in the experimental paper", "E": "Independent measurements", "F": "Declared choice of closure", "N": "Numerical parameters"}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, default=REPO / "docs/SI_PARAMETERS.md"); a = ap.parse_args()
    reg = yaml.safe_load(open(REPO / "data/params/registry.yaml", encoding="utf-8"))
    P = {k: v for k, v in reg.items() if not k.lower().startswith("psti")}
    fix = lambda x: {("NO" if k is False else k): fix(w) for k, w in x.items()} if isinstance(x, dict) else x     # YAML 1.1 reads the key NO as False
    one = lambda x: " ".join(str(fix(x)).split()).replace("|", "/")
    out = ["# SI table: model parameters", "", "Written by `scripts/paper_param_table.py` from `data/params/registry.yaml`; do not edit by hand. "
           "\"Checked\": compared with the original source. Entries marked no are open and are not to be printed as checked.", ""]
    for g, name in GRADE.items():
        rows = [(k, v) for k, v in P.items() if v["grade"] == g]
        if not rows: continue
        out += [f"## {name}", "", "| Name | Value | Unit | Uncertainty | Source | Checked |", "|---|---|---|---|---|---|"]
        out += [f"| `{k}` | {one(v['value'])} | {one(v['unit'])} | {one(v['uncertainty'])} | {one(v['source'])} | {'yes' if v['verified'] is True else 'no'} |" for k, v in rows] + [""]
    a.out.write_text("\n".join(out), encoding="utf-8")
    no = {k: v for k, v in P.items() if v["verified"] is not True}
    print(len(reg), "entries,", len(P), "in the table,", len(no), "not checked; left out:", [k for k in reg if k not in P])
    for k, v in no.items(): print(v["grade"], k, "|", one(v["value"])[:60], one(v["unit"]), "|", one(v["source"])[:110])


if __name__ == "__main__":
    main()
