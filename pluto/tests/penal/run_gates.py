"""Gates P0-P6 of docs/PENAL_COUPLING.md with the real PLUTO 4.4-patch4 (serial, ideal gas).
python run_gates.py WORKDIR [--pluto-dir PLUTO]   -> WORKDIR/gates.json and one line per check"""
import argparse, json, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
G, P0 = 1.4, 1 / 1.4
LIM = {400: dict(s=.03, p=.06, v=.05, rho=.08, I=.05, m=.05), 800: dict(s=.02, p=.04, v=.03, rho=.05, I=.03, m=.03)}
PISTON = {+.2: dict(p=0.9397205673, rho=1.2157091796, s=1.1271742650, I=0.4698602836, W=0.0939720567),
          -.2: dict(p=0.5367481986, rho=0.8153726976, s=0.76, I=0.2683740993, W=-0.0536748199)}

def build(work, pluto):
    src = {f: HERE / f for f in ("init.c", "definitions.h", "split_source.c")}
    src |= {f: REPO / "pluto/lip" / f for f in ("lip_penal.c", "lip_penal.h")}
    for tag in ("on", "none"):
        pd = work / f"problem_{tag}"; pd.mkdir(parents=True, exist_ok=True)
        for f, p in src.items():
            if tag == "none" and f.startswith("lip_"): continue
            t = p.read_text()
            (pd / f).write_text(("#define NO_PENAL\n" if tag == "none" and f != "definitions.h" else "") + t)
        cmd = [sys.executable, str(REPO / "scripts/build_pluto.py"), "--problem", str(pd), "--out", str(work / f"build_{tag}"),
               "--eos", "ideal", "--platform", "linux", "--pluto-dir", str(pluto)] + (["--extra-obj", "lip_penal.o"] if tag == "on" else [])
        if subprocess.run(cmd).returncode: raise SystemExit("build failed")

def table(path, rf, zf, cover, w, tend, dtf, eta):
    """cover(t) -> alpha[nz, nr]; w = (w_r, w_z) in code units (km/s); the file holds m/s."""
    nz, nr = len(zf) - 1, len(rf) - 1; nt = int(np.ceil(tend / dtf)) + 2
    path.parent.mkdir(parents=True, exist_ok=True); off = []
    with open(path, "wb") as fp:
        fp.write(b"PENAL001" + struct.pack("<3i3d", nt, nr, nz, 0., dtf, eta))
        fp.write((.5 * (rf[1:] + rf[:-1])).tobytes()); fp.write((.5 * (zf[1:] + zf[:-1])).tobytes())
        at = fp.tell(); fp.write(b"\0" * 8 * nt)
        for k in range(nt):
            a = cover(k * dtf); c = np.flatnonzero(a > 0); v = a.ravel()[c]; off.append(fp.tell())
            rec = np.zeros(len(c), dtype=[("c", "<i4"), ("a", "<f4"), ("z", "<f4"), ("r", "<f4")])
            rec["c"], rec["a"], rec["z"], rec["r"] = c, v, 1e3 * v * w[1], 1e3 * v * w[0]
            fp.write(struct.pack("<i", len(c))); fp.write(rec.tobytes())
        fp.seek(at); fp.write(np.array(off, "<i8").tobytes())

def slab(rf, zf, za, zb, w, r0=0., r1=1e9):
    def f(t):
        fz = np.clip(np.minimum(zf[1:], zb + w * t) - np.maximum(zf[:-1], za + w * t), 0, None) / np.diff(zf)
        q = np.clip(rf, r0, r1) ** 2; fr = np.diff(q) / np.diff(rf ** 2)
        return np.clip(np.outer(fz, fr), 0, 1)
    return f

def run(work, name, n, z=(-.25, 1.), R=.04, nr=4, tend=.5, u=(0., 0.), body=None, w=(0., 0.), cad=.25, eta=.01, bc=("reflective", "outflow"), exe="on", an=.005):
    d = work / name; d.mkdir(parents=True, exist_ok=True); h = 1 / n; nz = round((z[1] - z[0]) * n)
    ini = (HERE.parent / "penal/pluto.ini.in").read_text()
    for k, v in dict(R=R, NR=nr, Z0=z[0], Z1=z[1], NZ=nz, TEND=tend, BCL=bc[0], BCR=bc[1], VZ=u[1], VR=u[0], AN=an).items():
        ini = ini.replace(f"@{k}@", str(v))
    (d / "pluto.ini").write_text(ini)
    rf, zf = np.linspace(0, R, nr + 1), np.linspace(z[0], z[1], nz + 1)
    if body:
        dtf = cad * h / max(abs(w[1]), .2)
        table(d / "lip_tables/penal.bin", rf, zf, slab(rf, zf, body[0], body[1], w[1], *body[2:]), w, tend, dtf, eta * h)
    r = subprocess.run([str(work / f"build_{exe}/pluto"), "-i", "pluto.ini"], cwd=d, capture_output=True, text=True)
    (d / "stdout.txt").write_text(r.stdout + r.stderr)
    out = dict(name=name, n=n, rc=r.returncode, dir=d, rf=rf, z=.5 * (zf[1:] + zf[:-1]), zf=zf, h=h)
    try:
        raw = np.fromfile(sorted(d.glob("data.*.dbl"))[-1], "<f8").reshape(-1, nz, nr)
        out |= dict(zip(("rho", "vr", "vz", "v3", "p", "tr"), raw)); out["gas"] = np.genfromtxt(d / "gas.csv", delimiter=",", names=True)
        if body: out["pen"] = np.genfromtxt(d / "penal.csv", delimiter=",", names=True)
        out["done"] = abs(out["gas"]["t"][-1] - tend) < 1e-9 and np.isfinite(raw).all()
    except Exception as e: out["done"] = False; out["err"] = repr(e)
    return out

def front(z, p, half):
    k = np.flatnonzero((p[:-1] - half) * (p[1:] - half) <= 0)
    return [z[i] + (half - p[i]) / (p[i + 1] - p[i]) * (z[i + 1] - z[i]) for i in k]

def piston(o, w):
    q, T, L, z = PISTON[w], .5, LIM[o["n"]], o["z"]; res = []
    if not o["done"]: return [("completed", 1, 0)]
    p, v, r, tr = (o[k][:, 0] for k in ("p", "vz", "rho", "tr")); zp = w * T
    if w > 0:
        f = front(z, p, .5 * (P0 + q["p"])); end = f[-1] if f else np.nan; res.append(("shock speed", abs(end / T / q["s"] - 1), L["s"]))
    else: end = q["s"] * T
    m = (z > zp + .25 * (end - zp)) & (z < zp + .75 * (end - zp)); h = o["h"]
    ext = np.clip(np.minimum(o["zf"][1:], 9) - np.maximum(o["zf"][:-1], zp), 0, h)
    I = (r * v * ext).sum() + P0 * T; E = ((p / .4 + .5 * r * v * v) * ext).sum() - 1. * P0 / .4; M = (r * ext).sum() - 1.
    return res + [("p", abs(p[m].mean() - q["p"]) / abs(q["p"] - P0), L["p"]), ("v", abs(v[m].mean() / w - 1), L["v"]),
        ("rho", abs(r[m].mean() - q["rho"]) / abs(q["rho"] - 1), L["rho"]), ("impulse", abs(I / q["I"] - 1), L["I"]),
        ("work", abs(E / q["W"] - 1), L["I"]), ("exterior mass", abs(M) / (abs(w) * T), L["m"]), ("Cu", np.abs(tr - .25).max(), 1e-11)]

def wall_ref(u):
    """reflected shock and rarefaction for a stream u meeting and leaving a wall (rho0 = c0 = 1)"""
    M = .25 * (G + 1) * u + np.sqrt((.25 * (G + 1) * u) ** 2 + 1)
    return P0 * (1 + 2 * G / (G + 1) * (M * M - 1)), P0 * (1 - .5 * (G - 1) * u) ** (2 * G / (G - 1)), M - u

def barrier(o, T, a, b, u=.5):
    if not o["done"]: return [("completed", 1, 0)]
    ph, pl, s = wall_ref(u); z, p, r, L = o["z"], o["p"][:, 0], o["rho"][:, 0], LIM[o["n"]]
    m = (z > a - .75 * s * T) & (z < a - .25 * s * T); tail = 1 - .2 * u; k = (z > b + .25 * tail * T) & (z < b + .75 * tail * T)
    i = (z > a) & (z < b)
    return [("windward p", abs(p[m].mean() - ph) / (ph - P0), L["p"]), ("lee p", abs(p[k].mean() - pl) / (P0 - pl), L["p"]),
            ("mass in slab", abs((r[i] - 1).sum() * o["h"]) / (u * T), L["m"])]

def closure(o):
    if not o["done"]: return [("completed", 1, 0)]
    g, q = o["gas"], o["pen"]; dm, de = g["mz"][-1] - g["mz"][0], g["energy"][-1] - g["energy"][0]
    return [("z momentum", abs(dm / q["I_gas_z"][-1] - 1), 1e-10), ("energy", abs(de / q["work"][-1] - 1), 1e-10),
            ("mass", abs(g["mass"][-1] / g["mass"][0] - 1), 1e-12)]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("work", type=Path); ap.add_argument("--pluto-dir", type=Path, required=True); ap.add_argument("--jobs", type=int, default=4); a = ap.parse_args()
    W = a.work.resolve(); build(W, a.pluto_dir.resolve()); J = {}
    ring = dict(z=(-.2, .8), R=.6, nr=60, tend=.2, body=(.2, .4, .1, .2), w=(0., .2), bc=("outflow", "outflow"))
    for x in ("on", "none"): J[f"P0_{x}"] = dict(n=100, z=(-.2, .8), R=.6, nr=60, tend=.2, u=(.05, .3), exe=x)
    flow = dict(tend=.3, z=(-.25, 1.), u=(0., .5), bc=("outflow", "outflow"))
    for n in (400, 800):
        J[f"P1_{n}"] = dict(n=n, body=(.35, .45), **flow)
        J[f"P5a_{n}"] = dict(n=n, body=(.4, .4 + 1 / n), **flow); J[f"P5b_{n}"] = dict(n=n, body=(.4, .4 + .3 / n), **flow)
        for w in (.2, -.2):
            for t, e in (("", .01), ("_lo", .001), ("_hi", .1)): J[f"P3{t}_{w:+}_{n}"] = dict(n=n, body=(-9., 0.), w=(0., w), eta=e)
            J[f"P3_cad_{w:+}_{n}"] = dict(n=n, body=(-9., 0.), w=(0., w), cad=1.)
    J["P2"] = dict(n=400, body=(.1, .3), w=(0., .5), u=(0., .5), tend=.3, bc=("outflow", "outflow"))
    J["P6_slab"] = dict(n=400, body=(.2, .4), w=(0., .2), tend=.3, bc=("outflow", "outflow")); J["P6_ring"] = dict(n=100, **ring)
    with ThreadPoolExecutor(a.jobs) as ex: O = dict(zip(J, ex.map(lambda k: run(W, k, **J[k]), J)))
    R = {}
    same = all((O["P0_on"]["dir"] / f).read_bytes() == (O["P0_none"]["dir"] / f).read_bytes() for f in ("data.0001.dbl", "gas.csv"))
    R["P0"] = [("bitwise different", float(not same), 0)]
    for n in (400, 800):
        R[f"P1 1/{n}"] = barrier(O[f"P1_{n}"], .3, .35, .45)
        R[f"P5 one cell 1/{n}"] = barrier(O[f"P5a_{n}"], .3, .4, .4 + 1 / n); R[f"P5 0.3 cell 1/{n}"] = barrier(O[f"P5b_{n}"], .3, .4, .4 + 1 / n)
        for w in (.2, -.2):
            for t in ("", "_cad", "_lo", "_hi"): R[f"P3{t} {w:+} 1/{n}"] = piston(O[f"P3{t}_{w:+}_{n}"], w)
            b, l = (O[f"P3{t}_{w:+}_{n}"] for t in ("", "_lo"))
            if b["done"] and l["done"]:
                q = PISTON[w]; k = (b["z"] > .2) & (b["z"] < .3)
                R[f"P4 {w:+} 1/{n}"] = [("plateau p", abs(b["p"][k].mean() - l["p"][k].mean()) / abs(q["p"] - P0), .01),
                    ("impulse", abs(b["pen"]["I_gas_z"][-1] / l["pen"]["I_gas_z"][-1] - 1), .01)]
    o = O["P2"]; R["P2"] = [("velocity", np.abs(o["vz"] - .5).max(), 1e-12), ("pressure", np.abs(o["p"] - P0).max(), 1e-12)] if o["done"] else [("completed", 1, 0)]
    for k in ("slab", "ring"): R[f"P6 {k}"] = closure(O[f"P6_{k}"])
    js = {}
    for k in sorted(R):
        js[k] = {q: dict(value=float(v), limit=l, passed=bool(v <= l)) for q, v, l in R[k]}
        print(f"{k:22s}", "PASS" if all(x["passed"] for x in js[k].values()) else "FAIL", "; ".join(f"{q} {v:.3g}/{l:g}{'' if v <= l else ' X'}" for q, v, l in R[k]))
    for k, o in O.items():
        js.setdefault("runs", {})[k] = dict(done=bool(o["done"]), rc=o["rc"], steps=int(o["gas"]["step"][-1]) if "gas" in o else None,
            rho_min=float(o["rho"].min()) if "rho" in o else None, p_min=float(o["p"].min()) if "p" in o else None)
    print(json.dumps(js["runs"])); (W / "gates.json").write_text(json.dumps(js, indent=1))

if __name__ == "__main__": main()
