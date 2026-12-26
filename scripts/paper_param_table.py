"""SI parameter table from data/params/registry.yaml (copper-in-air case; ps-Ti entries left out).

Usage: python scripts/paper_param_table.py [--out docs/SI_PARAMETERS.md]
"""
import argparse
import csv
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[1]
PUBLICATION_FILE = REPO / "results/PAPER_1228/param_publication.csv"
USE_FILE = REPO / "results/PAPER_1228/param_use.csv"
MODELS = ("plume", "camera", "liquid")
PARTLY_CHECKED = {
    "cu_rho_liquid", "polarizability", "cu_T_crit", "cu_L_melt", "cu_L_vap",
    "cu_T_boil", "cu_cp_solid", "cu_cp_liquid", "cu_resistivity", "cu_A1064_RT",
    "A_Cu", "atomic_weights_air", "air_mole_fractions", "mol_N2", "mol_O2",
    "mol_NO", "cu_rho_solid", "cu_k_solid", "cu_k_liquid",
    "cu_surface_tension_liquid", "knight_M1",
}
GRADE = {"A": "Physical constants", "B": "Atomic and molecular data", "C": "Material and transport properties",
         "D": "Conditions stated in the experimental paper", "E": "Independent measurements", "F": "Declared choice of closure", "G": "Calibration choices", "N": "Numerical parameters"}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, default=REPO / "docs/SI_PARAMETERS.md"); a = ap.parse_args()
    reg = yaml.safe_load(open(REPO / "data/params/registry.yaml", encoding="utf-8"))
    with USE_FILE.open(encoding="utf-8-sig", newline="") as file:
        audit = list(csv.DictReader(file))
    used_in = {row["name"]: ", ".join(model for model in MODELS if row[model] == "yes")
               for row in audit}
    candidates = {k: v for k, v in reg.items()
                  if not k.lower().startswith("psti") and v["grade"] in GRADE}
    if len(used_in) != len(audit) or used_in.keys() != candidates.keys():
        raise ValueError("Parameter-use CSV must cover each candidate registry entry exactly once")
    P = {k: v for k, v in candidates.items() if used_in[k]}
    # Publication labels may differ from the registry. Keep all numerical inputs.
    with PUBLICATION_FILE.open(encoding="utf-8-sig", newline="") as file:
        seen = set()
        for row in csv.DictReader(file):
            key = row.pop("name")
            if key in seen or key not in P or row["grade"] and row["grade"] not in GRADE:
                raise ValueError(f"Invalid publication override for {key}")
            if row["value"] and not isinstance(P[key]["value"], str):
                raise ValueError(f"Cannot override numerical input {key}")
            seen.add(key)
            P[key] = dict(P[key], **{k: v for k, v in row.items() if v})
    fix = lambda x: {("NO" if k is False else k): fix(w) for k, w in x.items()} if isinstance(x, dict) else x     # YAML 1.1 reads the key NO as False
    one = lambda x: " ".join(str(fix(x)).split()).replace("|", "/")
    out = ["# Supplementary model parameters", "",
           "Checked indicates comparison with the original source. Adopted ranges describe input choices. "
           "They do not quantify experimental uncertainty. See the copper data comparison for partial checks.", ""]
    for g, name in GRADE.items():
        rows = [(k, v) for k, v in P.items() if v["grade"] == g]
        if not rows: continue
        out += [f"## {name}", "", "| Name | Value | Unit | Range or uncertainty | Source | Used in | Checked |",
                "|---|---|---|---|---|---|---|"]
        for k, v in rows:
            checked = "partly, see note" if k in PARTLY_CHECKED else ("yes" if v["verified"] is True else "no")
            out.append(f"| `{k}` | {one(v['value'])} | {one(v['unit'])} | {one(v['uncertainty'])} | "
                       f"{one(v['source'])} | {used_in[k]} | {checked} |")
        out.append("")
    out += ["## Liquid model", "", "Material constants in the liquid calculation.", "",
            "| Property | Value | Unit |", "|---|---|---|",
            "| Copper density | 8000 | kg/m³ |",
            "| Copper dynamic viscosity | 4 × 10⁻³ | Pa·s |",
            "| Copper–gas interfacial tension | 1.30 | N/m |",
            "| Gas density | 1 | kg/m³ |",
            "| Gas dynamic viscosity | 1 × 10⁻⁴ | Pa·s |", ""]
    with a.out.open("w", encoding="utf-8", newline="\n") as file:
        file.write("\n".join(out))
    print("Omitted (no use):", ", ".join(k for k in candidates if k not in P))


if __name__ == "__main__":
    main()
