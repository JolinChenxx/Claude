"""Summarize the archived observer CSV, including energy added by conversion."""
import csv
import math
from pathlib import Path


def native_number(value):
    if "#INF" in value:
        return -math.inf if value.startswith("-") else math.inf
    if "#IND" in value or "#QNAN" in value or "#SNAN" in value:
        return math.nan
    return float(value)


root = Path(__file__).resolve().parent
columns = [
    "arm", "stage", "time_ns", "rho", "mr", "mz", "mphi", "Cu", "aux",
    "E_base", "E_pre", "E_kin", "E_internal_pre", "E_post", "pressure_post",
    "flag_pre", "flag_post", "delta_E_c2p", "delta_J_c2p",
    "rhs_radial", "rhs_axial", "stage_increment_from_base",
    "weighted_previous_plus_base", "current_rhs_increment", "initial_rhs_increment",
]
volume_m3 = math.pi * (9.0**2 - 8.5**2) * 0.25 * 1e-18
with (root / "stages.csv").open("w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(columns)
    for trace in sorted(root.glob("*/t123_trace_*.csv")):
        with trace.open(newline="") as source:
            rows = [r for r in csv.reader(source) if r[1] == "16859"]
        if not rows:
            continue
        for stage in sorted({int(r[2]) for r in rows if r[0] == "pre-c2p"}):
            records = [r for r in rows if int(r[2]) == stage]
            pre, = [r for r in records if r[0] == "pre-c2p"]
            post = next((r for r in records if r[0] == "post-c2p"), None)
            rho, mr, mz, mphi, energy, cu, aux = map(native_number, pre[6:])
            kinetic = 0.5 * (mr*mr + mz*mz + mphi*mphi) / rho
            e_post = native_number(post[10]) if post else None
            delta = e_post - energy if post else None
            op = next(r for r in records if r[0].startswith("rkl-") and r[3] == "4")
            base = native_number(op[4 if op[0] == "rkl-first" else 6])
            faces = {r[3]: native_number(r[-1]) for r in records if r[0] == "face-rhs" and r[4] == "4"}
            radial = faces.get("0")
            axial = faces["1"] - radial if "1" in faces and radial is not None else None
            if op[0] == "rkl-first":
                weight, tau, rhs = map(native_number, op[5:8])
                recurrence, current, initial = base, weight*tau*rhs, 0.0
            else:
                prev, prev2, base, mu, nu, mu_tilde, gamma, tau, rhs, rhs0 = map(native_number, op[4:])
                recurrence = mu*prev + nu*prev2 + (1.0-mu-nu)*base
                current, initial = tau*mu_tilde*rhs, gamma*tau*rhs0
            writer.writerow([
                trace.parent.name, stage, pre[3], rho, mr, mz, mphi, cu, aux,
                base, energy, kinetic, energy - kinetic, e_post,
                post[17] if post else None, pre[5], post[5] if post else None,
                delta, delta * 1e6 * volume_m3 if post else None,
                radial, axial, energy - base, recurrence, current, initial,
            ])


