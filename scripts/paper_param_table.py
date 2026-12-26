"""Render the reader-facing SI parameters from the unchanged registry and publication labels."""
import argparse
import csv
from decimal import Decimal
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

SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
SCALAR_TITLES = {
    "13": "Physical constants.",
    "14": "Irradiation, initial state and observation settings.",
    "15": "Copper properties and surface parameters in the main case.",
}


def number(x, scale=1):
    value = (Decimal(str(x)) * Decimal(str(scale))).normalize()
    if value and (value.adjusted() < -3 or value.adjusted() >= 7):
        return f"{value.scaleb(-value.adjusted()):f} × 10{str(value.adjusted()).translate(SUPERSCRIPT)}"
    return format(value, "f")


def table(header, rows):
    data = [header, ["---"] * len(header), *rows]
    if any(len(row) != len(header) for row in data):
        raise ValueError(header)
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in data)


def render():
    registry = yaml.safe_load((REPO / "data/params/registry.yaml").read_text(encoding="utf-8"))
    with USE_FILE.open(encoding="utf-8-sig", newline="") as file:
        used = {r["name"] for r in csv.DictReader(file) if any(r[m] == "yes" for m in MODELS)}
    with PUBLICATION_FILE.open(encoding="utf-8-sig", newline="") as file:
        labels = list(csv.DictReader(file))
    seen = set()

    def value(name):
        if name not in used:
            raise ValueError(f"Unverified use of {name}")
        seen.add(name)
        return registry[name]["value"]

    def status(name):
        return "P" if name in PARTLY_CHECKED else ("V" if registry[name]["verified"] is True else "U")

    out = ["# Model parameters",
           "Table S13 gives physical constants. Table S14 lists irradiation and imaging settings. "
           "Table S15 gives copper and surface parameters. Table S16 gives temperature-dependent properties. "
           "Table S17 describes the gas mixture and Table S18 the molecular data. Table S19 lists Stark widths. "
           "Ranges describe the input data or adopted sensitivity settings. "
           "They do not bound the error in the calculated observables. In the source column V means checked "
           "against the cited source, P means partially checked and U means unverified. A check of an input "
           "does not validate a model assumption. A unit of 1 denotes a dimensionless quantity."]
    for idx, title in SCALAR_TITLES.items():
        rows = []
        for r in labels:
            if r["table"] != idx:
                continue
            key = r["name"]
            if key in seen:
                raise ValueError(f"Duplicate parameter {key}")
            rows.append([r["quantity"], "$" + r["symbol"] + "$", number(value(key), r["scale"]),
                         r["unit"], r["note"], status(key)])
        out.extend([f"## Table S{idx}. {title}",
                    table(["Quantity", "Symbol", "Value", "Unit", "Basis or range", "Source"], rows)])
        if idx == "14":
            bands = value("filter_scenarios_nm")
            focus = value("defocus_um_scenarios")
            limits = {k: f"{c-w}–{c+w}" for k, (c, w) in bands.items()}
            out.append(f"The main band is {limits['b']} nm. The instantaneous checks used {limits['a']} and "
                       f"{limits['c']} nm. The main defocus was {focus['high']} µm. Separate checks used "
                       f"{focus['low']} and {focus['baseline']} µm. Section 1.5 describes the gain and masking.")
    out += ["## Table S16. Temperature-dependent copper properties.",
            "Heat capacity and conductivity are tabulated separately for solid and liquid. "
            "A dash means there is no node at that temperature. Interpolate each column between its own nodes. "
            "The resistivity uses the slope of the final segment above 2000 K. All four columns are partially checked."]
    curves = []
    for key, field, scale in (("cu_cp_solid", "cp", 1), ("cu_k_solid", "k", 1),
                              ("cu_k_liquid", "k", 1), ("cu_resistivity", "rho_e", "1e8")):
        curve = value(key)
        curves.append({t: number(x, scale) for t, x in zip(curve["T"], curve[field], strict=True)})
    out.append(table(["T (K)", "Solid heat capacity (J kg⁻¹ K⁻¹)", "Solid conductivity (W m⁻¹ K⁻¹)",
                      "Liquid conductivity (W m⁻¹ K⁻¹)", "Resistivity (10⁻⁸ Ω m)"],
                     [[number(t), *(col.get(t, "–") for col in curves)] for t in sorted(set().union(*curves))]))
    out.append("The solid heat capacity is approximate and differs by about 10% from the alternative curve near melting. "
               "Adopted conductivity ranges are ±5% for solid and ±15% for liquid. Resistivity ranges are ±5% "
               "and ±10%, respectively. Table S12 gives the repeat calculations.")
    out += ["## Table S17. Gas composition and collision parameters.",
            "Dry-air mole fractions precede normalization. We omit trace gases and divide the three entries by their sum, 0.99964. "
            "The NO diameter and polarizability are nominal values omitted from transport (Sec. 1.3). Molar masses, "
            "mole fractions and polarizabilities are partially checked. Collision diameters are estimates. "
            "The adopted ranges for the last two columns are ±15%."]
    # PyYAML interprets an unquoted NO key as False.
    def species(key):
        return {("NO" if k is False else k): v for k, v in value(key).items()}

    air, masses = species("air_mole_fractions"), species("atomic_weights_air")
    diam, pol = species("hs_diameter"), species("polarizability")
    names = {"N2": "N₂", "O2": "O₂"}
    out.append(table(["Species", "Atomic molar mass (g mol⁻¹)", "Input mole fraction",
                      "Diameter (10⁻¹⁰ m)", "Polarizability volume (10⁻³⁰ m³)"],
                     [[names.get(k, k), masses.get(k, "–"), air.get(k, "–"),
                       number(diam[k], "1e10"), number(pol[k], "1e30")] for k in diam]))
    out.append(f"The electron momentum-transfer cross sections for neutral copper and air are "
               f"{number(value('sigma_en_Cu'))} and {number(value('sigma_en_air'))} m², respectively. "
               "Both are order-of-magnitude estimates. Copper molar mass is given in Table S15.")
    out += ["## Table S18. Molecular constants for the equilibrium mixture.",
            "The last column pairs electronic excitation energy in eV with degeneracy in parentheses. "
            "Dissociation energies have assigned ranges of ±0.001 eV for N₂ and O₂ and ±0.002 eV for NO. "
            "The constants are partially checked."]
    rows = []
    for k in ("N2", "O2", "NO"):
        mol = value("mol_" + k)
        rows.append([names.get(k, k), mol["D0_eV"], mol["we_cm"], mol["Be_cm"], mol["sigma"],
                     ", ".join(f"{number(e)} ({g})" for e, g in mol["elec"])])
    out.append(table(["Species", "Dissociation energy (eV)", "Vibrational constant (cm⁻¹)",
                      "Rotational constant (cm⁻¹)", "Symmetry number", "Electronic levels"], rows))
    lines = value("stark_cu1_lines")
    out += ["## Table S19. Neutral copper line widths.",
            f"Full widths at half maximum at an electron density of {number(lines['ne_ref_m3'])} m⁻³ [@HFS]. "
            "The measurements span 5800–7700 K. Use at higher temperatures is an extrapolation.",
            table(["Wavelength (nm)", "Width (pm)", "Reported uncertainty (pm)"],
                  zip(lines["wl_nm"], lines["w_fwhm_pm"], (0.7, 9, 30), strict=True))]
    # These rules are described once in the methods. The old standalone hard-sphere
    # table and fixed sonic fallback are not additional inputs to this calculation.
    described = {"nist_asd_tables", "phase_explosion_v2_model", "knight_M1", "unsold_bf",
                 "droplet_size_model", "droplet_heat_model", "recondensation_model", "fb_over_ff",
                 "kappa_e_model", "kappa_h_model", "diff_cuair_model", "diff_cuair_limiter",
                 "diff_cuair_model_v2", "t0_convention", "pulse_shape_baseline"}
    out.append(f"The free–free Gaunt factor is {number(value('gaunt_ff'))}. Section 1.3 gives the transport "
               "and continuum models. Sections 1.2 and 1.5 describe the release rule and spectral data.")
    if seen | described != used:
        raise ValueError(f"Review parameter coverage: {used ^ (seen | described)}")
    return "\n\n".join(out) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=REPO / "docs/SI_PARAMETERS.md")
    args = parser.parse_args()
    args.out.write_text(render(), encoding="utf-8", newline="\n")
