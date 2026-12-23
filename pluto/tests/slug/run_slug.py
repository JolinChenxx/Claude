"""Build, run and score the reduced two-way verification of docs/SLUG_LOOP.md (serial).
python pluto/tests/slug/run_slug.py --work DIR --pluto DIR(extracted PLUTO 4.4-p4) [--only build run score]"""
import argparse, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import reference as ref

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
ap = argparse.ArgumentParser(); ap.add_argument("--work", type=Path, required=True); ap.add_argument("--pluto", type=Path, required=True)
ap.add_argument("--only", nargs="*", default=["build", "run", "score"]); a = ap.parse_args()
W = a.work.resolve(); W.mkdir(exist_ok=True)
HYDRO = "wall_move.c fluid_interface_boundary.c plm_states.c rk_step.c update_stage.c mappers.c lip_g.h".split()
STUBS = ('#include "pluto.h"\nint lip_control_solid_global(Grid *g, int i, int j, double t);\ndouble lip_control_wall_time(void);\n'
         'int lip_control_solid_global(Grid *g, int i, int j, double t) { (void)g; (void)i; (void)j; (void)t; return 0; }\n'
         'double lip_control_wall_time(void) { return g_time; }\n')
RES = REPO / "results/SLUG_LOOP"


def build(name, problem, objs):
    src = W / f"{name}_src"; shutil.rmtree(src, ignore_errors=True); shutil.copytree(REPO / problem, src, ignore=shutil.ignore_patterns("*.py", "__pycache__"))
    for f in HYDRO: shutil.copy2(REPO / "pluto/lip" / f, src)
    shutil.copy2(HERE / "slug_loop.c", src); (src / "stubs.c").write_text(STUBS)
    r = subprocess.run([sys.executable, REPO / "scripts/build_pluto.py", "--problem", src, "--out", W / name, "--platform", "linux", "--pluto-dir", a.pluto,
                        "--jobs", "2", "--extra-obj", *objs], capture_output=True, text=True)
    print(name, r.stdout.strip()[:80], (W / name / "build.log").read_text()[-2500:] if r.returncode else ""); assert r.returncode == 0
    for w in [l for l in (W / name / "build.log").read_text().splitlines() if "slug_loop.c" in l and "warning" in l]: print("  ", w)
    for o in (W / name).glob("*.o"): o.unlink()


PB = {"E": 0.101325, "C": 42.0}; TEND = {"E": 60.0, "C": 40.0}; ZL = {"E": 20.0, "C": 12.0}


def ini(nz, zl, dt, tend, M):
    t = (REPO / "pluto/tests/piston/pluto.ini.in").read_text()
    for x, y in (("X1-grid   1   0.0   NR  u   0.04", "X1-grid   1   0.0   4  u   0.2"), ("X2-grid   1   -0.25 NZ  u   1.0", f"X2-grid   1   0.0 {nz}  u   {zl}"),
                 ("CFL_max_var    1.1", "CFL_max_var    1.0"), ("tstop          0.5", f"tstop          {tend}"), ("first_dt       1.e-5", f"first_dt       {dt}"),
                 ("CFL            0.3", "CFL            0.4"), ("tab        0.5  -1", "tab       -1.0  -1"), ("log        1000", "log        100000"), ("analysis   0.005  -1", f"analysis  -1.0  {M}")):
        assert x in t, x; t = t.replace(x, y)
    return t


# name: case, mode (0 lag, 1 midpoint, 2 prescribed), dz, dt, M, mass, V0, tend
JOBS = {f"{c}_mid_{D}": (c, 1, .05, .005, int(round(D / .005)), 4000., 0., TEND[c]) for c in "E" for D in (2.0, 1.0, 0.5)}
JOBS |= {f"E_lag_{D}": ("E", 0, .05, .005, int(round(D / .005)), 4000., 0., 60.) for D in (2.0, 1.0, 0.5)}
JOBS |= {"C_mid_0.5": ("C", 1, .05, .005, 100, 4000., 0., 40.), "E_mid_step": ("E", 1, .05, .005, 1, 4000., 0., 60.),
         "E_coarse": ("E", 1, .1, .01, 50, 4000., 0., 60.), "E_fine": ("E", 1, .025, .0025, 200, 4000., 0., 60.),
         "twin": ("E", 2, .05, .005, 100, 4000., 0., 60.)}
for s, v in (("plus", .15), ("minus", -.15)):
    JOBS |= {f"heavy_{s}": ("E", 1, .05, .005, 100, 4e9, v, 12.), f"presc_{s}": ("E", 2, .05, .005, 100, 4e9, v, 12.)}


def run(name):
    c, mode, dz, dt, M, m, v0, tend = JOBS[name]
    d = W / f"r_{name}"; shutil.rmtree(d, ignore_errors=True); (d / "lip_tables").mkdir(parents=True)
    (d / "pluto.ini").write_text(ini(round(ZL[c] / dz), ZL[c], dt, tend, M))
    (d / "slug.txt").write_text(f"{mode} {M} {dt!r} {m!r} {PB[c]!r} {v0!r} 10.0\n")
    r = subprocess.run([W / "slug/pluto"], cwd=d, capture_output=True, text=True); (d / "stdout.txt").write_text(r.stdout[-4000:] + r.stderr[-2000:])
    (d / "wall_epochs.log").unlink(missing_ok=True)
    print(name, "rc", r.returncode, "lines", len((d / "slug.log").read_text().splitlines()) if (d / "slug.log").exists() else None, flush=True)


def piston(job):
    exe, w = job; d = W / f"p_{exe}_{w}"; shutil.rmtree(d, ignore_errors=True); (d / "lip_tables").mkdir(parents=True)
    (d / "pluto.ini").write_text((REPO / "pluto/tests/piston/pluto.ini.in").read_text().replace("NR", "4").replace("NZ", "500").replace("dbl       -1.0", "dbl        0.1"))
    subprocess.run([sys.executable, REPO / "pluto/tests/piston/make_table.py", "--nz", "500", "--w", str(w), "--out", d / "lip_tables/wall.bin"], check=True, capture_output=True)
    subprocess.run([W / exe / "pluto"], cwd=d, capture_output=True, check=True)


def slug(n): return np.loadtxt(W / f"r_{n}/slug.log")
def gas(n): return np.loadtxt(W / f"r_{n}/gas.log", skiprows=1)


def score():
    rows = []
    def gate(g, what, val, lim, ge=False):
        ok = bool(val >= lim) if ge else bool(val <= lim)
        rows.append((g, what, val, lim, ok)); print(f"{g:3s} {'pass' if ok else 'FAIL'}  {what}: {val:.4g} (limit {'>=' if ge else '<='} {lim:g})")
    changed = subprocess.run(["git", "status", "--short", "pluto/lip"], cwd=REPO, capture_output=True, text=True).stdout + \
        subprocess.run(["git", "diff", "--name-only", "908b9a40", "--", "pluto/lip"], cwd=REPO, capture_output=True, text=True).stdout
    gate("S0", "changed files under pluto/lip", len(changed.split()), 0)
    nd = nf = 0
    for w in (0.2, -0.2):
        A, B = W / f"p_piston0_{w}", W / f"p_piston1_{w}"
        for f in sorted([*A.glob("data.*.dbl"), *A.glob("data.*.tab"), A / "piston.log", A / "wall_epochs.log"]):
            nf += 1; nd += f.read_bytes() != (B / f.name).read_bytes()
    gate("S0", f"piston test, files that differ of {nf}", nd, 0); assert nf > 10
    R, X, V, J = {}, 1, 2, 3
    for c in "EC":
        L = R[c] = ref.lagrange(TEND[c], PB[c]); Lh = ref.lagrange(TEND[c], PB[c], n=1000); sw = ref.simple_wave(12.0, PB[c])
        k = (L[:, 0] > 0.5) & (L[:, 0] < 12.0); y = sw(L[k, 0]); Je = ref.M_SLUG * y[1] + PB[c] * L[k, 0]
        gate("S1", f"{c} reference velocity against simple wave", np.max(np.abs(L[k, V] - y[1])) / abs(y[1][-1]), 1e-3)
        gate("S1", f"{c} reference impulse against simple wave", np.max(np.abs(L[k, J] / Je - 1)), 1e-3)
        for q, nm in ((X, "X"), (V, "V")):
            s = np.interp(Lh[:, 0], L[:, 0], L[:, q]); scale = abs(L[-1, q] - L[0, q])
            gate("S1", f"{c} reference 1000 against 2000 cells, {nm}", np.max(np.abs(Lh[:, q] - s)) / scale, 1e-3)
    at = lambda c, t, q: np.interp(t, R[c][:, 0], R[c][:, q])
    AR = 0.5 * 0.2 ** 2
    for c in "EC":
        g, s = gas(f"{c}_mid_0.5"), slug(f"{c}_mid_0.5"); Jt, Wt = s[:, 5].sum(), s[:, 6].sum()
        gate("S2", f"{c} gas mass drift", np.max(np.abs(g[:, 2] / g[0, 2] - 1)), 1e-12)
        gate("S2", f"{c} gas momentum against impulses", np.max(np.abs(g[:, 3] - g[0, 3] - g[:, 7] - g[:, 5])) / np.max(np.abs(g[:, 5])), 1e-10)
        gate("S2", f"{c} gas energy against work", np.max(np.abs(g[:, 4] - g[0, 4] - g[:, 6])) / np.max(np.abs(g[:, 6])), 1e-10)
        m, V1, t1 = 4000.0, s[-1, 3], s[-1, 1]
        gate("S3", f"{c} slug momentum", abs(m * V1 - (Jt - PB[c] * t1)) / abs(m * V1), 1e-12)
        dE = (g[0, 4] - g[-1, 4]) / AR
        gate("S3", f"{c} energy: gas loss - slug - backing", abs(dE - 0.5 * m * V1 ** 2 - PB[c] * (s[-1, 2] - 10)) / abs(Wt), 1e-3)
    f = slug("E_mid_step"); orders = {}
    for md in ("mid", "lag"):
        e = {}
        for D in (2.0, 1.0, 0.5):
            s = slug(f"E_{md}_{D}"); t = np.arange(0, 60.01, 2.0)
            e[D] = [np.max(np.abs(np.interp(t, s[:, 1], s[:, q]) - np.interp(t, f[:, 1], f[:, q]))) for q in (2, 3)] + [abs(s[:, 8].sum())]
        o = [np.log2(np.array(e[x]) / np.array(e[y])) for x, y in ((2.0, 1.0), (1.0, 0.5))]; orders[md] = e, o
        print(f"    {md}: errors X, V, R at 2, 1, 0.5 ns", [["%.3g" % v for v in e[D]] for D in e], "orders", [np.round(x, 2).tolist() for x in o])
    for i, nm in enumerate(("X", "V", "energy residual R")): gate("S4", f"midpoint order, {nm}, 1 -> 0.5 ns", orders["mid"][1][1][i], 1.8, ge=True)
    for c in "EC":
        s = slug(f"{c}_mid_0.5"); t = s[:, 1]
        for q, nm in ((X, "X"), (V, "V")):
            gate("S5", f"{c} {nm} against reference", np.max(np.abs(s[:, q + 1] - at(c, t, q))) / abs(R[c][-1, q] - R[c][0, q]), 1e-2)
        pr = np.diff(at(c, t, J)) / np.diff(t); ps = s[1:, 5] / s[1:, 7]
        gate("S5", f"{c} interface pressure against reference, L1", np.sum(np.abs(ps - pr)) / np.sum(pr), 2e-2)
    L1 = {}
    for n in ("E_coarse", "E_mid_0.5", "E_fine"):
        s = slug(n); L1[n] = [np.mean(np.abs(s[:, q + 1] - at("E", s[:, 1], q))) for q in (X, V)]
    print("    time-L1 errors X, V at dz 0.1, 0.05, 0.025:", {k: ["%.3g" % x for x in v] for k, v in L1.items()})
    for x, y in (("E_coarse", "E_mid_0.5"), ("E_mid_0.5", "E_fine")):
        for i, nm in enumerate("XV"): gate("S6", f"mesh ratio {nm}, {x} -> {y}", L1[y][i] / L1[x][i], 0.85)
    for sg, v in (("plus", .15), ("minus", -.15)):
        h, p = slug(f"heavy_{sg}"), slug(f"presc_{sg}")
        gate("S7", f"{sg} heavy slug against prescribed, X, impulse, work", max(np.max(np.abs(h[:, 2] - p[:, 2])) / abs(v * 12), abs(h[:, 5].sum() / p[:, 5].sum() - 1), abs(h[:, 6].sum() / p[:, 6].sum() - 1)), 1e-5)
        k = (h[:, 1] > 2.01) & (h[:, 1] < 10.01); pe = ref.piston_pressure(v)
        gate("S7", f"{sg} interface pressure 2-10 ns against exact {pe:.4f} MPa", abs(h[k, 5].sum() / h[k, 7].sum() - pe) / abs(pe - ref.P0), 4e-2)
    tw = slug("twin"); gate("S8", "fixed wall pressure", np.max(np.abs(tw[1:, 5] / tw[1:, 7] / ref.P0 - 1)), 1e-10)
    bad = res = 0.0
    for n in JOBS: g = gas(n); bad += g[-1, 8:12].sum(); res = max(res, g[-1, 12])
    gate("S9", "floors, created, failed routes, failed conversions, all runs", bad, 0); gate("S9", "largest transaction residual", res, 1e-12)
    print("    cells covered/uncovered E, C:", [gas(f"{c}_mid_0.5")[-1, 13:15].tolist() for c in "EC"])
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "gates.csv").write_text("gate,quantity,measured,limit,pass\n" + "".join(f'{g},"{w}",{v:.6g},{l:g},{int(o)}\n' for g, w, v, l, o in rows))
    for c in "EC":
        s, g = slug(f"{c}_mid_0.5"), gas(f"{c}_mid_0.5"); t = s[:, 1]; n = len(t); pr = np.r_[np.nan, np.diff(at(c, t, J)) / np.diff(t)]
        one = (ref.P0 - PB[c]) / ref.M_SLUG
        cols = [t, s[:, 2] - 10, s[:, 3], at(c, t, X) - 10, at(c, t, V), 0.5 * one * t ** 2, one * t, np.r_[np.nan, s[1:, 5] / s[1:, 7]], pr, np.full(n, ref.P0),
                (g[:n, 3] - g[0, 3]) / AR, g[:n, 7] / AR, -g[:n, 5] / AR, 4000 * s[:, 3], PB[c] * t, (g[0, 4] - g[:n, 4]) / AR, 2000 * s[:, 3] ** 2, PB[c] * (s[:, 2] - 10)]
        np.savetxt(RES / f"slug_{c}.csv", np.array(cols).T, delimiter=",", fmt="%.10g", comments="", header="t_ns,x_loop_um,v_loop_kms,x_reference_um,v_reference_kms,x_oneway_um,v_oneway_kms,"
                   "p_loop_MPa,p_reference_MPa,p_fixed_wall_MPa,gas_momentum,end_wall_impulse,impulse_on_slug,slug_momentum,backing_impulse,gas_energy_loss,slug_kinetic_energy,backing_work")
    print("failed gates:", [(r[0], r[1]) for r in rows if not r[4]])


if "build" in a.only:
    build("slug", "pluto/tests/slug", ["slug_loop.o"])
    build("piston0", "pluto/tests/piston", ["wall_move.o", "stubs.o"]); build("piston1", "pluto/tests/piston", ["slug_loop.o", "stubs.o"])
if "run" in a.only:
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(piston, [(e, w) for e in ("piston0", "piston1") for w in (0.2, -0.2)])); list(ex.map(run, JOBS))
if "score" in a.only: score()
