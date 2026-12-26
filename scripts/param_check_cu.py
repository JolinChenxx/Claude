"""Registered copper data against the original tables, and the effect on the two quantities the target model uses:
absorptance A(T) and enthalpy h(T). Nothing in the register is changed.
Reference values: NIST-JANAF table Cu-001 (J/mol/K, kJ/mol); Matula, JPCRD 8, 1147 (1979), Table 2 and Eq. 17;
Johnson & Christy, PRB 6, 4370 (1972) (n, k at 1064 nm interpolated between 0.984 and 1.088 um)."""
import sys; from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.target.model import Material
M = 63.546e-3; m = Material()
JT = [300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1358]; JC = [24.462, 25.318, 25.912, 26.481, 26.996, 27.494, 28.049, 28.662, 29.479, 30.519, 32.143, 33.353]
RT = [293, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1357.6]; RR = [1.678, 2.402, 3.090, 3.792, 4.514, 5.262, 6.041, 6.858, 7.717, 8.626, 9.592, 10.171]
n, k = np.interp(1.064, [.984, 1.088], [.32, .36]), np.interp(1.064, [.984, 1.088], [6.421, 7.217]); A0 = 4 * n / ((n + 1) ** 2 + k * k)
rho = lambda T: 1e-8 * (np.interp(T, RT, RR) if T < 1357.6 else 21.01 + .009929 * (T - 1357.6))
Aref = lambda T, a: a + float(m._A_drude(rho(T))) - float(m._A_drude(rho(293)))
print("scalar        registered   reference   dev %")
for q, a, b in [("L_melt J/kg", m.Lm, (42.798 - 29.660) * 1e3 / M), ("L_vap J/kg", m.Lv, (392.257 - 91.580) * 1e3 / M), ("T_boil K", m.Tb, 2843.261), ("cp_liq", m.cp_l, 32.844 / M), ("A(293 K)", m.A_RT, A0)]:
    print(f"{q:12s} {a:12.5g} {b:12.5g} {100 * (a / b - 1):7.1f}")
print("cp solid: ", [(t, float(m.cp(t)), round(np.interp(t, JT, JC) / M, 1), f"{100 * (float(m.cp(t)) / (np.interp(t, JT, JC) / M) - 1):.1f}%") for t in (300, 600, 900, 1200, 1357)])
print("rho_e 1e-8:", [(t, round(float(m.resistivity(t)) * 1e8, 2), round(rho(t) * 1e8, 2)) for t in (293, 600, 900, 1200, 1357, 1400, 2000, 4000, 7000)])
print("T, A registered, A with Matula rho, A with Matula rho and J&C room value")
for t in (293, 1200, 1400, 2000, 3000, 5000, 7000): print(t, round(float(m.absorptance(t)), 4), round(Aref(t, m.A_RT), 4), round(Aref(t, A0), 4))
Tg, h = m.h_table(300.0)
for t in (1400, 3000, 7020):
    a = np.interp(t, Tg, h); b = ((42.798 - .045) + 32.844e-3 * (t - 1358)) * 1e3 / M
    print("enthalpy from 300 K to", t, "K, MJ/kg:", round(a / 1e6, 3), round(b / 1e6, 3), f"{100 * (a / b - 1):.1f}%")
