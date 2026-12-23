"""scripts/score_e1.py on a synthetic member whose books close by construction. Every guard is then shown one damaged input."""
import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

from test_e1_kernels import SAT, ideal
from test_score_sync import CASE, NC, RC, ROOT, edit_json, failed, write_budget

sys.path.insert(0, str(ROOT / "scripts"))
import e1_channels  # noqa: E402
import score_e1 as s1  # noqa: E402
import score_sync as sc  # noqa: E402
from lipsim import params as P  # noqa: E402
from lipsim.target.model import Material, ring_area  # noqa: E402

T, NR, KW = 2.0, 24, dict(shape=(NC, 24), horizons=(2.0,))
R = (np.arange(NR) + 0.5) * 1.15e-6
A = ring_area(R)
DZ = np.full(8, 1e-7)
S_ = -5.18976052e6
CFG = P.resolve(yaml.safe_load(CASE.read_text(encoding="utf-8")))
LASER = s1.laser(CFG)
INI = f"X1-grid    2  0.0  40  u  20.0  24  u  32.0\ntstop   {T:g}\nDROP_M   0.0\nDROP_A0   0.0\nP_AMB 101325\n" + "".join(f"{k} {v!r}\n" for k, v in LASER.items())
EDGES = np.arange(NC + 1) * 0.5e-6
OV = s1.overlaps(R, EDGES)
REC = np.dtype([("duration", "<f8"), ("p", "<f8", (NC,)), ("trans", "<f8", (NC,)), ("open", "u1", (NC,)), *((k, "<f8", (len(OV[0]),)) for k in s1.SEGMENT)])
FIXED = 72 + 8 * 15 * NR + NC
Q = {k: i for i, k in enumerate(s1.RECEIPT)}
LED = ("t_ns E_g_J M_Cu_kg M_g_kg E_g0_J M_Cu0_kg M_g0_kg s_J_kg L_inc_J L_g_J L_esc_J R_g_J R_withheld_J D_kg D_J U_kg U_Cu U_J F_kg F_J covered_n uncovered_n "
       "K_kg K_J K_kin_J P_kg P_J P_kin_J C_kg C_J C_kin_J W_J L_t_J X_W_J X_C_kg X_C_J rejected_P_kg rejected_P_J veto_P_kg over_capacity_kg W_limited_J W_limited_n "
       "C_limited_kg C_limited_n C_trace_n clamp_n repair_n rho_outside_n leak_abs_kg leak_abs_Cu leak_abs_J O_kg O_Cu O_J load_max pvte_max pvte_min "
       "res_E_native_J res_Cu_kg res_M_kg tally_defect").split()


def head(kind, n, count):
    return struct.pack("<8s4i", s1.MAGIC, kind, n, count, 2)


def make(d, eos, mode="E1a", scale=1.0):
    """One complete run folder: 2 ns, constant exchange from interval 5 on, ring 23 sealed in the last five intervals."""
    dt_ns = s1.DT[mode]
    N, dt = round(T / dt_ns), dt_ns * 1e-9
    src, run = d / "source", d / "run"
    tab = run / "lip_tables"
    src.mkdir(parents=True)
    tab.mkdir(parents=True)
    on = np.arange(N) * dt_ns >= 0.25 - 1e-9
    pk = np.zeros((N, 7, NR))
    for i, x in enumerate((4000.0, 0.1 * scale, 7100.0, 200.0, 3e6, 1000.0, 0.0)):
        pk[:, i] = x
    pk[:, 6, :5] = 1e4 * scale * on[:, None]
    # two segments per interval; Knight below 11 um, where the pressure is low; condensation elsewhere; the rim shuts ring 23 at the end
    col, ring, Aov = OV
    low = RC < 11e-6
    seg = np.zeros((N, 2), REC)
    seg["duration"] = dt / 2
    seg["p"], seg["trans"], seg["open"] = np.where(low, 2e6, 8e6) * scale, 0.6, 1
    seg["p"][:, 1] *= 1.01
    seg["open"][-5:, :, np.unique(col[ring == NR - 1])] = 0
    on = seg["open"][:, :, col] * Aov * dt / 2
    seg["W_J"] = np.where(ring < 12, -1e9, 2e9) * on
    seg["C_kg"] = np.where(low[col], 0, 50.0) * on
    seg["C_J"], seg["C_kin_J"] = 1e6 * seg["C_kg"], 1e4 * seg["C_kg"]
    now = np.concatenate([seg["open"][:, 0], seg["open"][-1:, 0]])
    add = lambda v: np.stack([np.bincount(ring, x, NR) for x in v.sum(1)])
    q = np.zeros((N, 14, NR))
    op = add(on)
    q[:, Q["open_m2s"]] = op
    for k, f in (("p_mean", "p"), ("trans_mean", "trans")):
        q[:, Q[k]] = [np.interp(R, RC, x) for x in seg[f].mean(1)]
    q[:, Q["P_kg"]] = pk[:, 6] * op
    u2 = 0.5 * (pk[:, 6] / 200.0) ** 2
    q[:, Q["P_J"]], q[:, Q["P_kin_J"]] = q[:, Q["P_kg"]] * (3e6 + u2), q[:, Q["P_kg"]] * u2
    for k in s1.SEGMENT:
        q[:, Q[k]] = add(seg[k])
    w = {"N": N, "nr": NR, "ov": OV, "x": RC, "pk": dict(zip(s1.PACKET, pk.transpose(1, 0, 2))), "m": {"t_from": np.arange(N) * dt}, "seg": lambda n: seg[n]}
    for k, x in e1_channels.rebuild(w, e1_channels.Vapour(eos, S_), e1_channels.pulse(INI)).items():
        q[:, Q[k]] = x
    assert q[:, Q["K_kg"], :8].min() > 0 and q[:, Q["L_J"]].min() > 0
    # target: all heat in the first cell, no bottom flux
    rho, e = Material().rho, {k: q[:, Q[k + "_J"]] - S_ * q[:, Q[k + "_kg"]] for k in "KPC"}
    store = np.cumsum(q[:, Q["L_J"]] + q[:, Q["W_J"]] - e["K"] - e["P"] + e["C"], axis=0)
    H = np.zeros((N, NR, len(DZ)))
    H[..., 0] = store / (rho * A * DZ[0])
    depth = np.cumsum(q[:, Q["K_kg"]] + q[:, Q["P_kg"]] - q[:, Q["C_kg"]], axis=0) / (rho * A)
    D, Rm = np.append(0, np.linspace(0, 1e-6, N)), np.append(0, np.linspace(0, 3e-6, N))
    z = {"n": np.arange(1, N + 1), "D": D[1:], "R": Rm[1:], "fv": np.full(N, 1e-15), "courant": np.full(N, 0.1), "segments": np.full(N, 2),
         **{k: q[:, i] for k, i in Q.items()}, **{k: pk[:, i] for i, k in enumerate(s1.PACKET)}, "blocked": np.zeros((N, NR), int), "d": depth,
         "T_top": np.full((N, NR), 5000.0), "melt": np.full((N, NR), 1e-6), "excess_J_m2": np.zeros((N, NR)), "lag_J": 1e-3 * q[:, Q["L_J"]],
         "store_J": store, "residual_J": np.zeros((N, NR)), "H_sha": np.stack([np.frombuffer(hashlib.sha256(h.tobytes()).digest(), "u1") for h in H])}
    dtype = [(k, x.dtype.str, x.shape[1:]) for k, x in z.items()]
    rows = np.zeros(N, dtype)
    for k, x in z.items():
        rows[k] = x
    rows.tofile(src / "e1_rows.bin")
    np.concatenate([np.zeros(2 + H[0].size), [N, 0], H[-1].ravel(), [N, 1], H[-1].ravel()]).tofile(src / "e1_states.bin")
    # gas: totals at 0, half time and end
    shutil.copy(eos, tab / "eos.bin")
    (tab / "opt.bin").write_bytes(b"opt")
    (tab / "crown.txt").write_text("0 0\n1000 0\n")
    (tab / "gasbins.txt").write_text("0.5\n")
    (run / "pluto.ini").write_text(INI)
    led = []
    for n in (0, N // 2, N):
        g = {**dict.fromkeys(LED, 0.0), **{k: float(q[:n, i].sum()) for k, i in Q.items() if i < 10}, "L_t_J": float(q[:n, Q["L_J"]].sum())}
        x = n / N
        g |= dict(t_ns=T * x, E_g0_J=1e-3, M_g0_kg=8e-9, s_J_kg=S_, L_g_J=4e-7 * scale * x, L_esc_J=1e-7 * x, R_g_J=2e-9 * x, F_kg=1e-16 * x, F_J=1e-10 * x, X_W_J=1e-10 * x,
                  X_C_kg=1e-17 * x, X_C_J=1e-11 * x, O_kg=3e-17 * x, O_Cu=2e-17 * x, O_J=5e-11 * x, U_J=1e-22 * x, W_limited_n=3 * x, tally_defect=1e-14 if n == N else -1.0)
        g["L_inc_J"] = g["L_g_J"] + g["L_t_J"] + g["L_esc_J"]
        net = g["K_kg"] + g["P_kg"] - g["C_kg"] - g["X_C_kg"]
        g["M_Cu_kg"], g["M_g_kg"] = net - g["O_Cu"], 8e-9 + net + g["F_kg"] - g["O_kg"]
        g["E_g_J"] = 1e-3 + g["L_g_J"] - g["R_g_J"] - g["W_J"] - g["X_W_J"] + g["K_J"] + g["P_J"] - g["C_J"] - g["X_C_J"] + g["F_J"] - g["O_J"] - g["U_J"]
        led.append(g)
    write_ledger(d, led)
    budget = [dict(t_ns=g["t_ns"], E_internal=g["E_g_J"], E_kinetic=0.0, M_Cu=g["M_Cu_kg"], M_total=g["M_g_kg"], E_inc=g["L_inc_J"], E_gas_abs=g["L_g_J"], E_targ_abs=g["L_t_J"],
                   E_esc=g["L_esc_J"], E_rad=g["R_g_J"], M_src=g["K_kg"] + g["P_kg"] - g["C_kg"] - g["X_C_kg"], E_src=g["K_J"] + g["P_J"] - g["C_J"] - g["X_C_J"], E_wall=g["W_J"] + g["X_W_J"],
                   M_drop_airborne=0.0, M_recondensed=g["C_kg"] + g["X_C_kg"], M_pe=g["P_kg"], Ekin_pe=g["P_kin_J"], M_wall_refill=g["F_kg"], E_wall_refill=g["F_J"]) for g in led]
    write_budget(d, tuple(budget[0]), budget)
    m = round(0.5 / dt_ns)
    k = np.arange(round(T / 0.5))
    np.concatenate([[NC, 0.5], RC, np.column_stack([k, k * 0.5, k * 0.5 + 0.5, np.full(len(k), 0.5), np.full(len(k), m), np.full((len(k), NC), 0.6),
                                                    np.full((len(k), NC), 2e6 * scale)]).ravel()]).tofile(run / "gasbins.bin")
    (run / "e1_walls.csv").write_text(f"step,t_wall_ns,knot,D_um,R_um\n0,0,0,0,0\n9,{(N // 2) * dt_ns + 0.01!r},{N // 2},{float(D[N // 2] * 1e6)!r},{float(Rm[N // 2] * 1e6)!r}\n")
    cell = dict(rho=1.2, vx1=0.0, vx2=0.0, vx3=0.0, prs=0.1, tr1=0.5, tr2=0.0, T=300.0)
    for n in (0, 1):
        np.repeat(list(cell.values()), 100).tofile(run / f"data.{n:04d}.dbl")
    (run / "dbl.out").write_text("".join(f"{n} {n * T} 0.01 {n * 80} single_file little {' '.join(cell)}\n" for n in (0, 1)))
    # wire
    h = {f: sc.sha(tab / f) for f in ("eos.bin", "opt.bin", "crown.txt")}
    eos_h, opt_h = (bytes.fromhex(h[f]) for f in ("eos.bin", "opt.bin"))
    f8 = lambda *x: np.asarray(np.concatenate([np.ravel(y) for y in x]), "<f8").tobytes()
    A_now = np.stack([np.bincount(ring, Aov * x[col], NR) for x in now])
    req = [head(0, N, NC) + struct.pack("<5d", dt, *SAT) + eos_h + opt_h + f8(RC, EDGES), head(1, -1, NR) + bytes(48) + f8(np.zeros(14 * NR), A_now[0]) + now[0].tobytes()]
    rep = [head(0, N, NR)[:-4] + struct.pack("<i", 7) + f8([S_, 3.38e8], R) + eos_h + struct.pack("<q", len(Aov)) + col.astype("<i4").tobytes() + ring.astype("<i4").tobytes() + f8(Aov)]
    for n in range(N + 1):
        rep.append(struct.pack("<8s4i", s1.MAGIC, 0, n, NR, 7 * (n < N)) + f8([D[n], Rm[n]], pk[n] if n < N else []))
        if n < N:
            t = [n * dt, (n + 1) * dt]
            req.append(head(1, n, NR) + struct.pack("<3q3d", 2 * n, 2, 2, *t, dt) + f8(q[n], A_now[n + 1]) + now[n + 1].tobytes() + seg[n].tobytes())
    req.append(head(2, N, len(LED)) + f8([N * dt], [led[-1][k] for k in LED]) + bytes(64))
    rep.append(struct.pack("<8s4i", s1.MAGIC, 0, N, 0, 0))
    write_wire(d, req, rep)
    # manifests
    source = {"e1_server.py": "11" * 32, "e1_target.py": "22" * 32}
    (src / "e1_meta.json").write_text(json.dumps(dict(rows_dtype=dtype, r_m=R.tolist(), dz_m=DZ.tolist(), tables_registered=True, source_sha256=source, case=CFG,
                                                      tables_sha256={k: h[k] for k in s1.PINNED})))
    (src / "e1_summary.json").write_text(json.dumps(dict(complete=True, passed=True, ended="complete", failed=[], intervals=N, intervals_total=N, open_gates={}, totals={"Q_bot_J": 0.0})))
    keys = {"port": 5, "intervals": N, "dt_s": dt}
    (tab / "e1.txt").write_text("".join(f"{k} {v!r}\n" for k, v in keys.items()))
    exe = "ab" * 32
    (d / "run_manifest.json").write_text(json.dumps(dict(
        mode=mode, conduction_fix=True, tstop_ns=T, dt_ns=dt_ns, wall_heat=False, knight_settle=False, procs=16, tables_registered=True, test_hooks=False, commit="8" * 40, exe_sha256=exe,
        archived_ini_sha256="cd", case_sha256="ef", changed_files=[], pluto_command=["mpiexec", "-n", "16", "pluto.exe"], pluto_rc=0, server_rc=0,
        sha256={"pluto.exe": exe, **{"src/lipsim/target/" + k: v for k, v in source.items()}}, inputs={**h, "pluto.ini": sc.sha(run / "pluto.ini"), "e1.txt": keys})))
    return d


def write_ledger(d, led):
    (d / "run/e1_ledger.csv").write_text("\n".join([",".join(LED)] + [",".join(f"{g[k]:.17g}" for k in LED) for g in led]) + "\n")


def write_wire(d, req, rep, hashes=True):
    if hashes:   # the damage is in the content, not in the transport
        req[-1] = req[-1][:-64] + hashlib.sha256(b"".join(req[:-1])).digest() + hashlib.sha256(b"".join(rep[:-1])).digest()
    (d / "run/e1_receipts.bin").write_bytes(b"".join(req))
    (d / "run/e1_served.bin").write_bytes(b"".join(rep))
    msg = [m for x, y in zip(req, rep) for m in ((b"H", struct.pack("<Q", len(x)) + hashlib.sha256(x).digest()), (b"S", y))]
    (d / "source/e1_journal.bin").write_bytes(b"".join(k + struct.pack("<I", len(b)) + b for k, b in msg))
    for k in range(16):
        close = f"> lip_e1: connection closed by both sides, {sum(map(len, req))} bytes sent, {sum(map(len, rep))} received\n" * (k == 0)
        (d / f"run/pluto.{k}.log").write_text(f"> lip_e1: terminal state confirmed, 40 intervals, 80 source segments\n{close}> Done\n")


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    d = tmp_path_factory.mktemp("e1")
    eos = ideal(d / "eos.bin")
    a, b = make(d / "a", eos, scale=1.004), make(d / "b", eos, "E1b")
    r = d / "r"   # a perfect replay
    shutil.copytree(a / "run", r / "run")
    shutil.move(r / "run/e1_served.bin", r / "run/lip_tables/e1_served.bin")
    man = json.loads((a / "run_manifest.json").read_text())
    man["mode"], man["target_replay_rc"], man["server_rc"] = "E1replay", 0, None
    man["inputs"] |= {"e1_served.bin": sc.sha(a / "run/e1_served.bin"), "e1.txt": {**man["inputs"]["e1.txt"], "replay": 1}}
    (r / "run_manifest.json").write_text(json.dumps(man))
    (r / "target_replay.json").write_text(json.dumps(dict(store_J=0.0, totals=0.0, passed=True)))
    return a, b, r


@pytest.fixture(autouse=True)
def tables(monkeypatch, runs):
    monkeypatch.setattr(s1, "PINNED", {"eos.bin": sc.sha(runs[0].parent / "eos.bin"), "opt.bin": hashlib.sha256(b"opt").hexdigest()})


@pytest.fixture
def a(runs, tmp_path):
    return Path(shutil.copytree(runs[0], tmp_path / "a"))


def test_sound_member_pair_and_replay(runs):
    a, b, r = runs
    for d in (a, b):
        it, res, status = s1.cmd_e1(d, **KW)
        assert status == "PASS", it.text()
        assert res["complete"] and len(res["report"]["rings"]) == NR and np.shape(res["report"]["wall_heat_J_per_bin_and_ring"]) == (4, NR)
        assert res["report"]["rings"][0]["emission_switches_ns"] == pytest.approx([0.25])
        assert max(abs(res["terms"][k]) for k in ("R_E", "target_J", "gas_native_J", "gas_shifted_J")) < 1e-17
    it, res, status = s1.cmd_e1_pair(a, b, **KW)
    assert status == "PASS", it.text()
    assert set(res["comparison"]["gates"]) == set(s1.LIMITS)
    it, _, status = s1.cmd_e1_replay(r, a, **KW)
    assert status == "PASS", it.text()


# ---------------------------------------------------------------- damaged inputs
def led(k, f, row=-1):
    """Change one ledger column, also in the terminal message: the books then disagree, not the copies."""
    def g(d):
        L = sc.table(d / "run/e1_ledger.csv")
        x = [dict(zip(LED, r)) for r in L]
        x[row][k] = f(x[row][k])
        write_ledger(d, x)
        if row == -1:
            relay(d, lambda req, rep: req.__setitem__(-1, req[-1][:32] + np.array([x[-1][n] for n in LED], "<f8").tobytes() + bytes(64)))
    return g


def relay(d, change):
    """Edit the messages; both journals follow."""
    N = json.loads((d / "source/e1_summary.json").read_text())["intervals_total"]
    q, p = (d / "run/e1_receipts.bin").read_bytes(), (d / "run/e1_served.bin").read_bytes()
    k, h, w = 40 + 8 * 7 * NR, 128 + 8 * (2 * NC + 1), 40 + 8 * NR + 32 + 8 + 16 * len(OV[0])
    req, at = [q[:h]], h
    for i in range(N + 1):
        n = FIXED + REC.itemsize * struct.unpack_from("<q", q, at + 32)[0]
        req.append(q[at:at + n])
        at += n
    req.append(q[at:])
    rep = [p[:w]] + [p[w + i * k:w + (i + 1) * k] for i in range(N)] + [p[w + N * k:-24], p[-24:]]
    change(req, rep)
    write_wire(d, req, rep)


def receipt(n, k, f, ring=0):
    """Change one receipt value everywhere it is recorded (message, target row), so that only its content is wrong."""
    def g(d):
        def change(req, rep):
            b, o = bytearray(req[n + 2]), 72 + 8 * (Q[k] * NR + ring)
            struct.pack_into("<d", b, o, f(struct.unpack_from("<d", b, o)[0]))
            req[n + 2] = bytes(b)
        relay(d, change)
        rows(k, lambda x: x.__setitem__((n, ring), f(x[n, ring])))(d)
    return g


def rows(k, change):
    def g(d):
        meta = json.loads((d / "source/e1_meta.json").read_text())
        z = s1.target_rows(d / "source", meta)
        change(z[k])
        z.tofile(d / "source/e1_rows.bin")
    return g


def cut(f, n):
    return lambda d: (d / f).write_bytes((d / f).read_bytes()[:-n])


def man(**kw):
    return lambda d: edit_json(d / "run_manifest.json", **kw)


def summary(**kw):
    return lambda d: edit_json(d / "source/e1_summary.json", **kw)


def relog(d, a, b):
    f = d / "run/pluto.0.log"
    f.write_text(f.read_text().replace(a, b))


def ten_digits(d):
    """The laser as an archived pluto.ini has it."""
    f = d / "run/pluto.ini"
    f.write_text(f.read_text().replace(repr(LASER["T_PEAK"]), f"{LASER['T_PEAK']:.10g}"))
    m = json.loads((d / "run_manifest.json").read_text())
    m["inputs"]["pluto.ini"] = sc.sha(f)
    (d / "run_manifest.json").write_text(json.dumps(m))


def patch(f, pos, x):
    def g(d):
        b = bytearray((d / f).read_bytes())
        b[pos:pos + len(x)] = x
        (d / f).write_bytes(bytes(b))
    return g


def drop_interval(d):
    relay(d, lambda req, rep: (req.pop(9), rep.pop(9)))


def late_clock(d):
    def change(req, rep):
        b = bytearray(req[10])
        struct.pack_into("<d", b, 48, struct.unpack_from("<d", b, 48)[0] * 1.001)
        req[10] = bytes(b)
    relay(d, change)


def lost_segment(d):
    def change(req, rep):
        b = bytearray(req[10])
        struct.pack_into("<q", b, 24, struct.unpack_from("<q", b, 24)[0] + 1)
        req[10] = bytes(b)
    relay(d, change)


def record(n, change, count=None):
    """Change the segment records of interval n; count(records) returns another array of them, and the message states its length."""
    def g(d):
        def f(req, rep):
            b = bytearray(req[n + 2])
            x = np.frombuffer(bytes(b[FIXED:]), REC).copy()
            x = change(x)
            struct.pack_into("<q", b, 32, len(x))
            req[n + 2] = bytes(b[:FIXED]) + x.tobytes()
        relay(d, f)
    return g


def put(k, at, f):
    def g(x):
        x[k][at] = f(x[k][at])
        return x
    return g


def flip_next_mask(d):
    def f(req, rep):
        b = bytearray(req[10])
        b[FIXED - 1 - (NC - 3)] ^= 1
        req[10] = bytes(b)
    relay(d, f)


def other_overlaps(d):
    relay(d, lambda req, rep: rep.__setitem__(0, rep[0][:-8] + struct.pack("<d", 1.0001 * struct.unpack("<d", rep[0][-8:])[0])))


def field(k, x):
    def g(d):
        f = d / "run/data.0001.dbl"
        v = np.fromfile(f).reshape(8, -1)
        v[k, 7] = x
        v.tofile(f)
    return g


BAD = {
    "other overlaps": (other_overlaps, "solver side"),
    "hashes": (patch("run/e1_receipts.bin", -1, b"\1"), "solver side"),
    "record lost": (record(8, lambda x: x[:1]), "segment records add up to the interval"),
    "record repeated": (record(8, lambda x: x[[0, 0, 1]]), "segment records add up to the interval"),
    "record replaced by its neighbour": (record(8, lambda x: x[[0, 0]]), "segment records = mean pressure"),
    "duration": (record(8, put("duration", 0, lambda v: 1.001 * v)), "segment records = exposure"),
    "pressure of one column": (record(8, put("p", (0, 5), lambda v: 1.001 * v)), "Knight mass rebuilt overlap by overlap"),
    "transmission of one column": (record(8, put("trans", (0, 5), lambda v: 0.999 * v)), "absorbed light rebuilt overlap by overlap"),
    "column under the rim": (record(8, put("open", (0, 5), lambda v: 0)), "segment records: nothing under the rim"),
    "column reopened": (record(39, put("open", (0, NC - 9), lambda v: 1)), "segment records = exposure"),
    "flag": (record(8, put("open", (0, 5), lambda v: 2)), "segment records: flags and values"),
    "wall heat of one overlap": (record(8, put("W_J", (0, 5), lambda v: 1.001 * v)), "segment records = receipts of W and C"),
    "wall heat moved to a neighbour ring": (record(8, lambda x: (x["W_J"].__setitem__((0, slice(None)), np.roll(x["W_J"][0], 1)), x)[1]), "segment records = receipts of W and C"),
    "condensate energy alone": (record(8, put("C_J", (0, 0), lambda v: 1e-12)), "segment records: flags and values"),
    "next mask": (flip_next_mask, "segment records = announced area"),
    "solver died": (man(pluto_rc=1), "solver exit code 0"),
    "solver died after the terminal state": (man(pluto_rc=3221225477), "solver exit code 0"),
    "a rank did not finish": (cut("run/pluto.7.log", 5), "every rank finished"),
    "a rank log is missing": (lambda d: (d / "run/pluto.15.log").unlink(), "ending"),
    "connection reset": (lambda d: relog(d, "by both sides", "WITHOUT an answer"), "connection closed by both sides"),
    "bytes lost": (lambda d: relog(d, " bytes sent", "0 bytes sent"), "connection closed by both sides"),
    "server refused": (man(server_rc=2), "server exit code 0"),
    "test build": (man(test_hooks=True), "production build"),
    "no build record": (man(test_hooks=None), "production build"),
    "old build": (man(conduction_fix=False), "build with conduction fix"),
    "wrong interval": (man(dt_ns=0.025), "mode and interval"),
    "test tables": (man(tables_registered=False), "registered tables"),
    "other server source": (man(**{"sha256__src/lipsim/target/e1_server.py": "33" * 32}), "server sources = manifest"),
    "session incomplete": (summary(complete=False), "server session complete"),
    "terminal message missing": (cut("run/e1_receipts.bin", 32 + 8 * len(LED)), "solver side"),
    "receipt journal truncated": (cut("run/e1_receipts.bin", 8), "solver side"),
    "served journal truncated": (cut("run/e1_served.bin", 24), "solver side"),
    "server reported a failure": (lambda d: relay(d, lambda req, rep: rep.__setitem__(7, rep[7][:8] + struct.pack("<i", 1) + rep[7][12:])), "solver side"),
    "interval missing": (drop_interval, "solver side"),
    "target journal truncated": (cut("source/e1_journal.bin", 5), "target record"),
    "laser rounded": (ten_digits, "same laser on both sides"),
    "request hash differs": (patch("source/e1_journal.bin", 5 + 8, b"\1\2"), "both journals identical"),
    "request length differs": (patch("source/e1_journal.bin", 5, b"\1"), "both journals identical"),
    "reply differs": (patch("source/e1_journal.bin", 45 + 700, b"\1"), "both journals identical"),
    "journal of a failed session": (patch("source/e1_journal.bin", 0, b"C"), "both journals identical"),
    "clock gap": (late_clock, "clock without gaps"),
    "segment lost": (lost_segment, "segments without gaps"),
    "negative mass": (receipt(8, "K_kg", lambda x: -x), "receipt signs"),
    "not finite": (receipt(8, "K_J", lambda x: np.nan), "exchange finite"),
    "sealed ring exchanges": (receipt(39, "W_J", lambda x: 1e-12, 23), "sealed rings exchange nothing"),
    "too much area": (receipt(8, "open_m2s", lambda x: 1.01 * x), "exposure within the ring"),
    "phase explosion beyond the offer": (receipt(8, "P_kg", lambda x: 1.001 * x), "phase explosion = offer x exposure"),
    "phase explosion energy": (receipt(8, "P_J", lambda x: 1.001 * x), "phase explosion energy"),
    "wall heat lost on the way": (receipt(8, "W_J", lambda x: 1.001 * x), "receipts = gas ledger"),
    "ledger row not the terminal state": (lambda d: (d / "run/e1_ledger.csv").write_text((d / "run/e1_ledger.csv").read_text().replace("1.0000000000000001e-14", "2e-14")
                                                     .replace("1e-14", "2e-14")), "terminal state = last ledger row"),
    "clamp": (led("clamp_n", lambda x: 1.0), "clamp_n is zero"),
    "clamp cancelled later": (led("clamp_n", lambda x: 1.0, 1), "clamp_n is zero"),
    "repair": (led("repair_n", lambda x: 1.0), "repair_n is zero"),
    "density outside": (led("rho_outside_n", lambda x: 2.0), "rho_outside_n is zero"),
    "unplaced gas": (led("U_kg", lambda x: 1e-20), "U_kg is zero"),
    "leaking wall": (led("leak_abs_kg", lambda x: 1e-17), "leakage through solid faces"),
    "tally": (led("tally_defect", lambda x: -1.0), "solver's own tally"),
    "offer lost": (led("rejected_P_kg", lambda x: 1e-18), "offers admitted or rejected"),
    "budget differs": (led("L_g_J", lambda x: 1.001 * x), "ledger = budget.csv"),
    "gas energy": (led("E_g_J", lambda x: x + 2e-8), "gas energy, native"),
    "first law": (led("E_g_J", lambda x: x + 5e-8), "first law / all absorbed light"),
    "gas Cu": (led("M_Cu_kg", lambda x: 0.9 * x), "Cu mass, gas side"),
    "gas mass": (led("M_g_kg", lambda x: x + 1e-15), "total mass, target + gas"),
    "laser": (led("L_esc_J", lambda x: 2 * x), "laser split"),
    "outflow forgotten": (led("O_J", lambda x: x + 2e-8), "gas energy, native"),
    "target row missing": (lambda d: (d / "source/e1_rows.bin").write_bytes((d / "source/e1_rows.bin").read_bytes()[:-(len((d / "source/e1_rows.bin").read_bytes()) // 40)]), "target row per interval"),
    "other receipts in the target": (rows("K_J", lambda x: x.__imul__(1.0001)), "target used the receipts"),
    "other packet in the target": (rows("J_P", lambda x: x.__imul__(1.0001)), "target served its packets"),
    "enthalpy field": (lambda d: (lambda x: (x.__setitem__(2 * (2 + 8 * NR) - 3, 9e5), x.tofile(d / "source/e1_states.bin")))(np.fromfile(d / "source/e1_states.bin")), "final enthalpy field"),
    "target heat lost": (summary(totals={"Q_bot_J": 5e-8}), "target energy"),
    "recession not booked": (rows("d", lambda x: x.__imul__(0.9)), "Cu mass, target side"),
    "solver residual": (rows("fv", lambda x: x.__setitem__(3, 1e-8)), "finite-volume residual"),
    "recession too fast": (rows("courant", lambda x: x.__setitem__(3, 1.0)), "recession per interval / cell"),
    "lag": (rows("lag_J", lambda x: x.__imul__(20)), "lag defect"),
    "wall ahead of its knot": (lambda d: (d / "run/e1_walls.csv").write_text((d / "run/e1_walls.csv").read_text().replace("9,1.01", "9,0.9")), "wall follows the served knots"),
    "tracer above one": (field(5, 1 + 1e-9), "0 <= Y <= 1"),
    "negative pressure": (field(4, -1.0), "stored states finite and positive"),
    "field file missing": (lambda d: (d / "run/data.0001.dbl").unlink(), "field files"),
    "extra table": (lambda d: (d / "run/lip_tables/sync.txt").write_text("x"), "lip_tables complete"),
    "table changed": (lambda d: (d / "run/lip_tables/opt.bin").write_bytes(b"xxx"), "input hashes = manifest"),
    "bins incomplete": (cut("run/gasbins.bin", 8), "bins readable"),
}


@pytest.mark.parametrize("name", BAD)
def test_damage(name, a):
    change, item = BAD[name]
    change(a)
    it, _, status = s1.cmd_e1(a, **KW)
    assert status == "FAIL" and item in failed(it), it.text()


def test_ineligible_scheme(runs, tmp_path, monkeypatch, capsys):
    """A target scheme that failed its own gate: every item stays visible, no member, pair or replay qualifies, exit as failure."""
    _, b, r = runs
    gate = {"profile": {"value": 0.0108, "limit": 0.01, "verdict": "FAIL", "test": "t.py::x"}}
    for name, change in (("open", dict(open_gates=gate)), ("old", None)):
        a = Path(shutil.copytree(runs[0], tmp_path / name / "a"))
        f = a / "source/e1_summary.json"
        s = json.loads(f.read_text())
        s.pop("open_gates")
        f.write_text(json.dumps(s | (change or {})))
        it, res, status = s1.cmd_e1(a, **KW)
        assert status == "ineligible - inherited PE profile FAIL" and len(failed(it)) == 1, it.text()
        assert res["complete"] and any(x["item"] == "first law / all absorbed light" and x["pass"] for x in it.rows)
        assert s1.cmd_e1_pair(a, b, **KW)[2] == s1.cmd_e1_replay(r, a, **KW)[2] == status
    monkeypatch.setattr(s1, "cmd_e1", lambda d, **_: (it, res, status))
    assert sc.main(["e1", str(a)]) == 1 and "e1: ineligible - inherited PE profile FAIL" in capsys.readouterr().out


def test_unregistered_horizon(a):
    assert "registered end time" in failed(s1.cmd_e1(a, shape=KW["shape"])[0])


@pytest.mark.parametrize("scale,status,item", [(1.04, "REFINEMENT PENDING", "gas_absorbed"), (1.12, "FAIL", "pwall_rel_l2")])
def test_pair_limits(scale, status, item, runs, tmp_path):
    a = make(tmp_path / "x", runs[0].parent / "eos.bin", scale=scale)
    it, res, got = s1.cmd_e1_pair(a, runs[1], **KW)
    assert got == status, it.text()
    assert item in ([r["value"] for r in it.rows if r["item"] == "refinement pending"] or [""])[0].split() + list(failed(it))
    if status != "FAIL":
        c = make(tmp_path / "c", runs[0].parent / "eos.bin", "E1c")
        assert s1.cmd_e1_pair(a, runs[1], finer=c, **KW)[2] == "PASS"


def test_pair_refuses_other_inputs(runs, tmp_path):
    a, b, _ = runs
    x = shutil.copytree(a, tmp_path / "x")
    edit_json(x / "run_manifest.json", exe_sha256="99" * 32, sha256__exe="99" * 32)
    assert {"same exe_sha256", "same sources"} <= failed(s1.cmd_e1_pair(x, b, **KW)[0])
    assert s1.cmd_e1_pair(b, a, **KW)[2] == "FAIL"   # order
    x = shutil.copytree(a, tmp_path / "y")
    receipt(8, "K_kg", lambda v: -v)(x)
    assert s1.cmd_e1_pair(x, b, **KW)[2] == "FAIL"   # a member that fails on its own


def test_replay_damage(runs, tmp_path):
    a, _, r = runs

    def check(change, item):
        d = shutil.copytree(r, tmp_path / "r", dirs_exist_ok=True)
        change(d)
        it, _, status = s1.cmd_e1_replay(d, a, **KW)
        assert status == "FAIL" and item in failed(it), it.text()
    check(lambda d: edit_json(d / "target_replay.json", store_J=1e-8), "target replay: store_J")
    check(lambda d: (d / "target_replay.json").write_text(json.dumps({"error": "x"})), "target replay exit code 0")
    check(lambda d: (d / "target_replay.json").unlink(), "target replay")
    check(man(exe_sha256="99" * 32), "replay of this run")
    check(patch("run/lip_tables/e1_served.bin", 1000, b"\1"), "solver side")


def test_command_line(runs, capsys, tmp_path):
    """Through score_sync.py; the synthetic member is not a registered one, so it fails there, item by item."""
    assert sc.main(["e1", str(runs[0]), "--out", str(tmp_path / "s.json")]) == 1
    out = capsys.readouterr().out
    assert "e1: FAIL" in out and "column count" in out and json.loads((tmp_path / "s.json").read_text())["status"] == "FAIL"


def test_launcher_refuses_a_test_build(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts/win"))
    import run_sync
    for n in ("pluto.exe", "lip_e1.c", "parabolic_update.o", "definitions.h"):
        (tmp_path / n).write_text(n)
    rec = {"test_hooks": False, "problem_files": {"lip_e1.c": sc.sha(tmp_path / "lip_e1.c"), "definitions.h": "completed by the build"}}
    prov = tmp_path / "build_provenance.json"
    prov.write_text(json.dumps(rec))
    h = run_sync.check_e1_build(tmp_path / "pluto.exe")
    assert h["pluto.exe"] == sc.sha(tmp_path / "pluto.exe") and {"data/params/registry.yaml", "src/lipsim/params.py", "scripts/score_e1.py", "scripts/win/run_sync.py"} <= set(h)
    for bad in ({**rec, "test_hooks": True}, {"problem_files": rec["problem_files"]}, {**rec, "problem_files": {"lip_e1.c": "00"}}, {**rec, "problem_files": {}}):
        prov.write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            run_sync.check_e1_build(tmp_path / "pluto.exe")
    prov.write_text(json.dumps(rec))
    (tmp_path / "definitions.h").write_text("#define LIP_TEST_HOOKS YES")
    with pytest.raises(SystemExit):
        run_sync.check_e1_build(tmp_path / "pluto.exe")
