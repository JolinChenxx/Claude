"""Local gates of docs/WALL_IMPLICIT.md (serial).
python pluto/tests/wall_implicit/run_gates.py --work DIR --tables DIR(eos.bin, opt.bin) --pluto DIR(extracted PLUTO) [--only build unit full]
Everything is written below --work; the summary goes to results/WALL_IMPLICIT/."""
import argparse, os, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "src"))
from lipsim.tables.build import write_bin  # noqa: E402

BASE = "46a0e058"          # last commit before the solver change
OBJ = "lip_glue.o lip_g.o lip_physics.o lip_tables.o wall_move.o".split()
ap = argparse.ArgumentParser()
ap.add_argument("--work", type=Path, required=True); ap.add_argument("--tables", type=Path, required=True)
ap.add_argument("--pluto", type=Path, required=True); ap.add_argument("--only", nargs="*", default=["build", "unit"])
a = ap.parse_args()
W = a.work.resolve(); W.mkdir(exist_ok=True)

INI = """[Grid]

X1-grid   1   0.0  {nr}  u  {r1}
X2-grid   1   0.0  {nz}  u  {z1}
X3-grid   1   0.0   1   u  1.0

[Time]

CFL              0.4
CFL_max_var      1.1
CFL_par          0.4
rmax_par         1000
tstop            {tstop}
first_dt         {dt0}

[Solver]

Solver         hllc

[Boundary]

X1-beg      axisymmetric
X1-end      reflective
X2-beg      reflective
X2-end      reflective
X3-beg      outflow
X3-end      outflow

[Static Grid Output]

uservar    0
dbl        {dbl}  -1   single_file
flt       -1.0  -1   single_file
vtk       -1.0  -1   single_file
tab       -1.0  -1
ppm       -1.0  -1
png       -1.0  -1
log        1
analysis  -1.0  -1

[Parameters]

{params}
"""


def params(**over):
    text = (REPO / "pluto/lip/definitions.h").read_text()
    names = {int(n): k for k, n in re.findall(r"#define\s+([A-Z][A-Z0-9_]*)\s+(\d+)\s+/\*", text) if k not in ("NTRACER", "DIMENSIONS")}
    val = {n: 0.0 for n in names.values()}
    val.update(E_PULSE=0.0, D_BEAM=31e-6, FWHM=60e-9, T_PEAK=60e-9, P_AMB=101325.0, T_AMB=300.0, T_FLOOR=300.0, DROP_TB=0.0)
    val.update(over)
    return "\n".join(f"{names[i]:12s} {val[names[i]]:g}" for i in sorted(names))


def build(name, source, fixture):
    """compile pluto/lip of `source` (None: working tree) as problem directory W/<name>_src into W/<name>"""
    src = W / f"{name}_src"; shutil.rmtree(src, ignore_errors=True); src.mkdir()
    if source:
        for f in subprocess.run(["git", "ls-tree", "--name-only", source, "pluto/lip/"], cwd=REPO, capture_output=True, text=True).stdout.split():
            (src / Path(f).name).write_bytes(subprocess.run(["git", "show", f"{source}:{f}"], cwd=REPO, capture_output=True).stdout)
    else:
        for f in (REPO / "pluto/lip").iterdir():
            shutil.copy2(f, src)
    if fixture:
        shutil.copy2(REPO / "pluto/tests/wall_implicit/fixture.c", src)
        m = (src / "main.c").read_text(); mark = '  print ("> Starting computation... \\n\\n");'
        assert mark in m
        (src / "main.c").write_text(m.replace(mark, '  { extern int wi_fixture(Data *, timeStep *, Grid *); if (getenv("WI_FIXTURE")) return wi_fixture(&data, &Dts, grd); }\n' + mark))
    obj = OBJ + ([] if source else ["lip_wi.o"]) + (["fixture.o"] if fixture else [])
    r = subprocess.run([sys.executable, REPO / "scripts/build_pluto.py", "--problem", src, "--out", W / name, "--platform", "linux", "--eos", "pvte", "--tc",
                        "--pluto-dir", a.pluto, "--jobs", "2", "--extra-obj", *obj], capture_output=True, text=True)
    print(name, r.stdout.strip()[:120], r.stderr[-1500:]); assert r.returncode == 0
    for o in (W / name).glob("*.o"): o.unlink()


def case(name, exe, ini, implicit, files=None):
    d = W / name; shutil.rmtree(d, ignore_errors=True); (d / "lip_tables").mkdir(parents=True)
    for t in ("eos.bin", "opt.bin"): shutil.copy2(a.tables / t, d / "lip_tables")
    z = np.zeros((2, 2)); one = np.ones((2, 2))
    write_bin(d / "lip_tables/target_source.bin", {"t": np.array([0.0, 1.0]), "r": np.array([0.0, 1.0])},
              {"mdot": z, "Tv": 3000 * one, "rhov": one, "uv": z, "A": z, "Ts": 300 * one})
    if implicit: (d / "lip_tables/implicit.txt").write_text("stiff_cells 1\n")
    (d / "pluto.ini").write_text(ini)
    for n, b in (files or {}).items():
        (d / n).parent.mkdir(exist_ok=True); (d / n).write_bytes(b if isinstance(b, bytes) else b.encode())
    return d, exe


def run(d, exe, args=(), env=None, timeout=900):
    r = subprocess.run([W / exe / "pluto", *args], cwd=d, env={**os.environ, **(env or {})}, capture_output=True, text=True, timeout=timeout)
    (d / "stdout.txt").write_text(r.stdout + r.stderr)
    return r


def fields(d):
    """every dbl file of a run, by name"""
    return {f.name: f.read_bytes() for f in sorted(d.glob("data.*.dbl"))}


def same(x, y, names=None):
    names = names or sorted(set(x) | set(y))
    return len(names), sum(x.get(n) != y.get(n) for n in names)


def remap(rho, T, Y, R, n):
    """remap_in/ files: InitDomain plants this state (p from the solver's own table through lipsim)"""
    from lipsim.tables.build import read_bin
    from scipy.interpolate import RegularGridInterpolator
    ax, f = read_bin(a.tables / "eos.bin")
    vals = list(ax.values())                                                   # log10 rho, log10 T, Y
    pr = RegularGridInterpolator(vals, np.log10(f["p"]))
    prs = 10 ** pr(np.stack([np.log10(rho), np.log10(T), Y], -1)) / 1e6                                  # Pa -> MPa (code)
    e = np.linspace(0, R, n + 1); lines = ["# grid", "# DIMENSIONS: 2", "# GEOMETRY:   CYLINDRICAL"]
    for edge in (e, e, np.array([0.0, 1.0])):
        lines += [f"{len(edge) - 1} "] + [f" {i + 1}   {edge[i]:.12e}    {edge[i + 1]:.12e}" for i in range(len(edge) - 1)]
    z = np.zeros_like(rho); out = {"remap_in/grid0.out": "\n".join(lines) + "\n", "remap_in/remap.txt": "0.0\n"}
    for name, v in dict(rho=rho, vx1=z, vx2=z, prs=prs, tr1=Y, tr2=z).items(): out[f"remap_in/{name}.dbl"] = v.astype("<f8").tobytes()
    return out


if "build" in a.only:
    build("new", None, True)
if "unit" in a.only:
    ini = INI.format(nr=12, r1=3.0, nz=12, z1=3.0, tstop=1.0, dt0=1e-4, dbl="-1.0", params=params())
    jobs = {"operator": {}, "random": {}, "order": {}, "incell": {}, "pocket": {"WI_END": "0.006"}, "speed": {"WI_END": "0.006"}, "wall1": {}, "wall4": {}, "fallback": {}}
    def one(m):
        text, files, mode = ini, {}, m
        if m.startswith("wall"):                      # a full-height ring wall at r = 1.5 um, 1 or 4 cells thick
            mode, files = "wall", {"lip_tables/crown.txt": "0 10\n1000 10\n"}
            text = INI.format(nr=12, r1=3.0, nz=12, z1=3.0, tstop=1.0, dt0=1e-4, dbl="-1.0",
                              params=params(CROWN_ON=1, CRATER_D=0, CRATER_R=1.5, CROWN_W=0.25 * int(m[4:]), CROWN_TB=0))
        d, e = case(f"u_{m}", "new", text, True, files)
        r = run(d, e, env={"WI_FIXTURE": mode, **jobs[m]})
        return m, r.returncode, "\n".join(l for l in r.stdout.splitlines() if re.match(r"W\d|!", l)) + r.stderr[-500:]
    with ThreadPoolExecutor(2) as ex:
        for m, rc, out in ex.map(one, jobs): print(f"== {m} rc={rc}\n{out}", flush=True)

if "base" in a.only:
    build("base", BASE, False)
if "full" in a.only:                                   # W0, W7, W8: complete solver runs, 24 x 24 cells
    n, R = 24, 6.0
    x = (np.arange(n) + 0.5) / n; r, z = np.meshgrid(x, x)
    dense = remap(1.0 + 0.5 * np.cos(np.pi * r), 6000 + 3000 * np.cos(np.pi * z), 0.4 + 0.3 * np.cos(np.pi * r), R, n)
    thin = 10 ** (-4.0 + 4.0 * np.clip((r - 0.2) / 0.5, 0, 1)); tt = 9000 - 4000 * r
    low = remap(thin, tt, 0.5 + 0.3 * np.cos(np.pi * z), R, n)
    def ini(end, wall=False):
        p = params(CROWN_ON=1, CRATER_D=0, CRATER_R=3.0, CROWN_W=0.25, CROWN_TB=0) if wall else params()
        return INI.format(nr=n, r1=R, nz=n, z1=R, tstop=end, dt0=1e-5, dbl="-1.0  5", params=p).replace("-1.0  5  -1   single", "-1.0  5   single")
    crown = {"lip_tables/crown.txt": "0 3\n1000 3\n"}
    J = {"dense_base": ("base", 0.05, False, dense, False), "dense_off": ("new", 0.05, False, dense, False), "dense_on": ("new", 0.05, True, dense, False),
         "low_base": ("base", 0.2, False, low, False), "low_off": ("new", 0.2, False, low, False), "low_on": ("new", 0.2, True, low, False),
         "wall_base": ("base", 0.2, False, low, True), "wall_off": ("new", 0.2, False, low, True), "wall_on": ("new", 0.2, True, low, True)}
    J.update(dwall_base=("base", 0.05, False, dense, True), dwall_on=("new", 0.05, True, dense, True))
    def go(k):
        exe, end, on, files, wall = J[k]
        d, e = case(f"f_{k}", exe, ini(end, wall), on, {**files, **(crown if wall else {})})
        rc = run(d, e, args=("-maxsteps", "400")).returncode
        log = (d / "wall_implicit.log").read_text().splitlines()[1:] if (d / "wall_implicit.log").exists() else []
        tail = [l for l in (d / "dbl.out").read_text().splitlines()][-1]
        return k, f"rc={rc} last dump: {tail[:60]} steps with stiff cells={len(log)} fallbacks={sum(l.endswith(' 1') for l in log)}"
    with ThreadPoolExecutor(2) as ex:
        for k, t in ex.map(go, J): print(k, t, flush=True)
    F = {k: fields(W / f"f_{k}") for k in J}
    for x, y in (("dense_base", "dense_off"), ("dense_base", "dense_on"), ("low_base", "low_off"), ("wall_base", "wall_off"), ("dwall_base", "dwall_on")):
        print(f"W0/W8 {x} vs {y}: files=%d different=%d" % same(F[x], F[y]))
    for x, y in (("low_off", "low_on"), ("wall_off", "wall_on")):   # information: size of the change made by the switch at t = 0.2 ns
        q = [np.frombuffer(F[k][sorted(F[k])[-1]], "<f8").reshape(-1, n * n) for k in (x, y)]
        print(f"info {x} vs {y} at the end: rho %.2e p %.2e (largest relative difference)" % tuple(np.max(np.abs(q[1][v] / q[0][v] - 1)) for v in (0, 4)))
    for k in ("low_on", "wall_on", "low_off"):         # W7: restart from a middle dump, in a copy of the run
        src, d = W / f"f_{k}", W / f"r_{k}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(src, d)
        stiff = [int(l.split()[0]) for l in (src / "wall_implicit.log").read_text().splitlines()[1:]] if (src / "wall_implicit.log").exists() else []
        dump = [(int(l.split()[0]), int(l.split()[3])) for l in (src / "dbl.out").read_text().splitlines()][:-1]
        both = [q for q, step in dump if step in stiff and step + 1 in stiff]      # stiff cells in the steps on both sides
        m = both[len(both) // 2] if both else len(dump) // 2
        for f in d.glob("data.*.dbl"):
            if int(f.name[5:9]) > m: f.unlink()
        (d / "wall_implicit.log").unlink(missing_ok=True)
        rc = run(d, "new", args=("-restart", str(m), "-maxsteps", "400")).returncode
        later = [q for q in F[k] if int(q[5:9]) > m]
        steps = len((d / "wall_implicit.log").read_text().splitlines()) - 1 if (d / "wall_implicit.log").exists() else 0
        print(f"W7 {k} restart at dump {m} rc={rc}: files=%d different=%d stiff steps after restart={steps}, stiff on both sides of the dump={bool(both)}" % same(F[k], fields(d), later))

if "piston" in a.only:                                 # W8: existing ideal-gas wall tests, unmodified source against this branch
    hydro = "wall_move.c fluid_interface_boundary.c plm_states.c rk_step.c update_stage.c mappers.c lip_g.h lip_wi.h lip_glue.h rkl.c parabolic_update.c tc_flux.c".split()
    def pbuild(name, source):
        src = W / f"{name}_src"; shutil.rmtree(src, ignore_errors=True); shutil.copytree(REPO / "pluto/tests/piston", src)
        for f in hydro[:6] + ["lip_g.h"] + ([] if source else ["lip_wi.h", "lip_wi.c"]):
            b = subprocess.run(["git", "show", f"{source}:pluto/lip/{f}"], cwd=REPO, capture_output=True).stdout if source else (REPO / "pluto/lip" / f).read_bytes()
            (src / f).write_bytes(b)
        # the piston problem predates these two hooks of wall_move.c and no longer links without them (base included)
        (src / "stubs.c").write_text('#include "pluto.h"\nint lip_control_solid_global(Grid *g, int i, int j, double t) { (void)g; (void)i; (void)j; (void)t; return 0; }\n'
                                     'double lip_control_wall_time(void) { return g_time; }\n')
        r = subprocess.run([sys.executable, REPO / "scripts/build_pluto.py", "--problem", src, "--out", W / name, "--platform", "linux", "--pluto-dir", a.pluto,
                            "--jobs", "2", "--extra-obj", "wall_move.o", "stubs.o", *([] if source else ["lip_wi.o"])], capture_output=True, text=True)
        print(name, r.stdout.strip()[:60], (W / name / "build.log").read_text()[-1500:] if r.returncode else ""); assert r.returncode == 0
        for o in (W / name).glob("*.o"): o.unlink()
    pbuild("pbase", BASE); pbuild("pnew", None)
    def prun(job):
        exe, name, w, env = job
        d = W / f"p_{name}_{exe}"; shutil.rmtree(d, ignore_errors=True); (d / "lip_tables").mkdir(parents=True)
        t = (REPO / "pluto/tests/piston/pluto.ini.in").read_text().replace("NR", "4").replace("NZ", "500").replace("dbl       -1.0", "dbl        0.1")
        (d / "pluto.ini").write_text(t)
        if w: subprocess.run([sys.executable, REPO / "pluto/tests/piston/make_table.py", "--nz", "500", "--w", str(w), "--out", d / "lip_tables/wall.bin"], check=True, capture_output=True)
        if name == "one_cell_sheet":                   # resting sheet, one cell thick, r < 0.02, plus the block z < 0
            nz, dz = 500, 1.25 / 500; rc_, zc = (np.arange(4) + 0.5) * 0.01, -0.25 + (np.arange(500) + 0.5) * dz
            m = ((zc[:, None] < 0) | ((abs(zc[:, None] - 0.30125) < 0.5 * dz) & (rc_[None] < 0.02))).astype(np.uint8)
            zero = np.zeros(m.shape, "<f4").tobytes()
            (d / "lip_tables/wall.bin").write_bytes(b"SV1AWAL2" + struct.pack("<4i2d", 2, 12, 4, nz, 0.0, 0.05) + rc_.astype("<f8").tobytes()
                                                   + zc.astype("<f8").tobytes() + (m.tobytes() + zero + zero) * 12)
            print("sheet cells", int(m[zc > 0].sum()))
        rc = run(d, exe, env=env).returncode
        return name, exe, rc, d
    cases = [("advance", 0.2, {}), ("retreat", -0.2, {}), ("static", None, {"STATIC_WALL": "1", "STATIC_VZ": "0.2"}), ("static_leak", None, {"STATIC_WALL": "1", "PISTON_V0": "0.1"}),
             ("one_cell_sheet", None, {"PISTON_V0": "0.1"})]
    out = {}
    with ThreadPoolExecutor(2) as ex:
        for name, exe, rc, d in ex.map(prun, [(e, n, w, v) for n, w, v in cases for e in ("pbase", "pnew")]): out[name, exe] = rc, d
    for n, w, _ in cases:
        (r0, d0), (r1, d1) = out[n, "pbase"], out[n, "pnew"]
        logs = (d0 / "piston.log").read_bytes() == (d1 / "piston.log").read_bytes()
        print(f"W8 {n}: rc={r0},{r1} files=%d different=%d ledger_identical={logs}" % same(fields(d0), fields(d1)))
        if w: print(subprocess.run([sys.executable, REPO / "pluto/tests/piston/analyse.py", d1, str(w)], capture_output=True, text=True).stdout.replace("\n", "; ")[:700])
