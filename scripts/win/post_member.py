"""Post-processing of finished step-synchronous members in one command, so that it survives a break of the agent that started it.

    python scripts/win/post_member.py pair COARSE FINE --labels S3r S4r    member score, close check, droplet values, pair at 800 ns; push
    python scripts/win/post_member.py member RUN --label S4W_lo --scorer F score and close check of one member; push
    python scripts/win/post_member.py images RUN --label S4r               shock track, 29 gates (solver = experiment + 28 ns), time-axis check, fields; push
    python scripts/win/post_member.py fields RUN --label C1                field snapshots only; push
    python scripts/win/post_member.py heat RUN [RUN ...] --scorer F        wall heat of W members: walljump.bin against budget.csv, and at the
                                                                           end of a finished run also against the journal, per column; push
    --scorer F: another scorer file (W members need the one of 4b847d22)

Calls the registered tools unchanged and computes no verdict of its own: raw FAILs are written as they are. Every step is tried even if an
earlier one fails; the log ends with the list of failed steps. Results go to results/SYNC_1223/<label>/ of the repository that holds this file.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results/SYNC_1223"
SCORER = Path(r"D:\sim_tools\SYNC_1223_score_2126881a\scripts\score_sync.py")
NUMPY_IMAGES = r"D:\sim_tools\SYNC_1223_numpy_compat"      # NumPy 2.3.5 (2.4.6 crashes in eigvalsh on 109C)
GATES = [0, 20, 30, 50, 60, 70, 80, 150, 160, 180, 200, 250, 260, 300, 310, 330, 350, 360, 400, 420, 450, 500, 510, 530, 580, 610, 630, 730, 740]
FAILED = []


def step(name, f, *a):
    print(f"\n=== {name}", flush=True)
    try:
        return f(*a)
    except Exception:  # noqa: BLE001  (the next step must still run)
        traceback.print_exc()
        FAILED.append(name)


def call(cmd, extra_path=None, ok=(0,)):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": os.pathsep.join(([extra_path] if extra_path else []) + [str(REPO / "src")])}
    r = subprocess.run([sys.executable, *map(str, cmd)], cwd=REPO, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout[-6000:], r.stderr[-3000:], "rc", r.returncode, flush=True)
    if r.returncode not in ok:
        raise RuntimeError(f"rc {r.returncode}")
    return r.stdout


def push(paths, message):
    lock = Path(r"D:\sim_tools\post_member_git.lock")          # two of these jobs may share one checkout
    for _ in range(120):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            if time.time() - lock.stat().st_mtime > 900:       # left by a killed job
                lock.unlink(missing_ok=True)
            time.sleep(5)
    else:
        raise RuntimeError("git lock")
    try:
        push_locked(paths, message)
    finally:
        lock.unlink(missing_ok=True)


def push_locked(paths, message):
    def git(*a):
        r = subprocess.run(["git", "-c", "http.version=HTTP/1.1", *a], cwd=REPO, capture_output=True, text=True, errors="replace")
        print("git", a[0], r.returncode, (r.stdout + r.stderr)[-500:], flush=True)
        return r.returncode == 0
    paths = [str(p) for p in paths if Path(p).exists()]
    if not paths or not git("add", "--", *paths):
        raise RuntimeError("nothing to add")
    git("commit", "-m", f"[codex] SYNC_1223: {message}", "--", *paths)
    for _ in range(8):
        if git("pull", "--rebase", "--autostash", "origin", "ws") and git("push", "origin", "HEAD:ws"):
            return
        time.sleep(15)
    raise RuntimeError("push failed; the commit is local")


def scorer():
    s = importlib.util.spec_from_file_location("score_sync_registered", SCORER)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def with_alpha(run):
    """The run itself; for a member with wall tables whose manifest does not name the coefficient (launcher of f7a530dd), a sibling folder
    with junctions to the same data and a manifest copy completed by that one entry. The original folder is not changed."""
    man = json.loads((run / "run_manifest.json").read_text(encoding="utf-8-sig"))
    f = run / "run/lip_tables/wall_jump.txt"
    if not f.exists():
        if man.get("wall_jump_alpha") is not None:
            raise ValueError("coefficient in the manifest but no wall table")
        return run
    for n in ("wall_jump.txt", "wall_air.bin"):
        if hashlib.sha256((f.parent / n).read_bytes()).hexdigest() != man["inputs"][n]:
            raise ValueError(f"{n} differs from the manifest hash")
    alpha = float(f.read_text())
    if alpha not in (0.698, 0.823):                            # reg: PREREG_v0 section W
        raise ValueError(f"unregistered coefficient {alpha}")
    if man.get("wall_jump_alpha") is not None:
        if float(man["wall_jump_alpha"]) != alpha:
            raise ValueError("coefficient of the manifest differs from the table")
        return run
    d = run.parent / "with_alpha" / run.name
    d.mkdir(parents=True, exist_ok=True)
    for x in run.iterdir():
        if (d / x.name).exists() or x.name == "run_manifest.json":
            continue
        if x.is_dir():
            link(x, d / x.name)
        else:
            (d / x.name).write_bytes(x.read_bytes())
    (d / "run_manifest.json").write_text(json.dumps({**man, "wall_jump_alpha": alpha, "manifest_completed_from": str(f)}, indent=1), encoding="utf-8")
    return d


def link(src, dst):
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(src), str(dst))
    else:
        os.symlink(src, dst)


def member(run, label):
    d = OUT / label
    d.mkdir(parents=True, exist_ok=True)
    step(f"{label} budget", lambda: (d / "budget.csv").write_bytes((run / "run/budget.csv").read_bytes()))
    step(f"{label} score", lambda: call([SCORER, "member", run, "--out", d / "score.json"], ok=(0, 1)))
    step(f"{label} close", lambda: (d / "close_check.json").write_text(call([REPO / "scripts/check_close.py", "live", run, "--scorer", SCORER], ok=(0, 1)), encoding="utf-8"))

    def drops():
        rows = [x for x in json.loads((d / "score.json").read_text())["items"] if "drop_" in str(x["item"]).lower()]
        (d / "drops.json").write_text(json.dumps(rows, indent=1))
        print(rows)
    step(f"{label} droplet values", drops)
    return d


def pair(a, b, labels):
    a, b = with_alpha(a), with_alpha(b)
    dirs = [member(r, l) for r, l in zip((a, b), labels)]
    f = OUT / f"{labels[0]}_{labels[1]}_pair.json"

    def compare():
        s = scorer()
        res = s.compare(a, b, s.SHAPE)
        f.write_text(json.dumps({"scorer": str(SCORER), "pair": [a.name, b.name], "reference": b.name, **res}, indent=1, default=float))
        for k, g in res["gates"].items():
            print(f"{k:14s} {g['value']:.6f} / {g['limit']} {'PASS' if g['pass'] else 'FAIL'}")
        print("pair:", "PASS" if res["pass"] else "FAIL", "| at or above limit/1.5:", res["third_member"])
    step("pair at 800 ns", compare)
    step("push", push, [*dirs, f], f"{labels[0]} and {labels[1]} scores and pair")


def images(run, label, workers):
    d = OUT / label
    d.mkdir(parents=True, exist_ok=True)
    raw = run / "gates_28ns"
    step("budget", lambda: (d / "budget.csv").write_bytes((run / "run/budget.csv").read_bytes()))
    step("shock", lambda: call([REPO / "scripts/shock_track.py", run / "run", "--out", d / "shock_track.csv"]))
    step("push budget and shock", push, [d / "budget.csv", d / "shock_track.csv"], f"{label} budget and shock")
    step("gates", lambda: call([REPO / "scripts/render_it15_extra.py", run / "run", "--out", raw, "--times", *GATES, "--workers", workers], NUMPY_IMAGES))

    def assemble():
        z = [np.load(raw / f"frame_b_sa_{t}.npz") for t in GATES]
        rad = np.concatenate([x["radiance"] for x in z])
        ref = np.load(OUT / "S2/frames_b_sa.npz")
        s = {t: float(rad[GATES.index(t)].sum()) / float(ref["radiance"][list(ref["t_ns"]).index(t)].sum()) for t in (0, 20, 50, 80)}
        print("signal over S2 at 0, 20, 50, 80 ns:", s)
        good = all(0.5 < v < 2.0 for v in s.values())      # time-axis check: a 28 ns offset is black at 0 ns
        np.savez_compressed(d / ("frames_b_sa.npz" if good else "frames_b_sa_CHECK.npz"), t_ns=np.asarray(GATES, float), radiance=rad, um_per_px=z[0]["um_per_px"])
        if not good:
            raise RuntimeError("time-axis check failed")
    step("assemble", assemble)
    step("push frames", push, [d / "frames_b_sa.npz", d / "frames_b_sa_CHECK.npz"], f"{label} frames")
    step("fields", lambda: call([REPO / "scripts/export_run_fields.py", run / "run", "--label", label, "--out", d]))
    step("push fields", push, [d], f"{label} fields")


def heat(runs):
    def one(run):
        b = np.fromfile(run / "run/walljump.bin", "<f8")
        nc = int(b[0])
        n = 3 + 9 * nc                                     # layout of lipsim.io.walljump: 3 numbers and 9 columns per bin
        rec = b[4 + 2 * nc:]
        rec = rec[:len(rec) // n * n].reshape(-1, n)
        q, t1 = rec[:, 3:3 + 2 * nc], rec[:, 2]            # molecular and other heat, J
        cum, ab = np.cumsum(q.sum(axis=1)), np.cumsum(np.abs(q).sum(axis=1))
        e = np.genfromtxt(run / "run/budget.csv", delimiter=",", names=True, invalid_raise=False)
        rows = []
        for t in (30, 40, 50, 60, 80, 100, 200, 400, 800):
            if t1[-1] < t - 1e-9 or e["t_ns"][-1] < t - 1e-6:
                break
            k = int(np.argmin(np.abs(t1 - t)))
            i = int(np.argmin(np.abs(e["t_ns"] - t)))
            slope = (cum[min(k + 1, len(cum) - 1)] - cum[k - 1]) / (t1[min(k + 1, len(t1) - 1)] - t1[k - 1])
            rows.append({"t_ns": t, "walljump_J": cum[k], "absolute_J": ab[k], "budget_t_ns": e["t_ns"][i], "budget_E_wall_J": e["E_wall"][i],
                         "difference_over_absolute": (cum[k] - e["E_wall"][i]) / ab[k],
                         "expected_from_time_offset": slope * (t - e["t_ns"][i]) / ab[k]})
        res = {"alpha": b[3], "rows": rows}
        if t1[-1] >= 800 - 1e-9:                               # finished: the registered identity (tests/test_sync_wall.py, test_books)
            s = scorer()
            j, k = np.zeros(nc), 1 + s.COLS.index("wall_J")
            for side, m in s.journal(run / "source/sync_journal.bin"):
                if side == b"C" and struct.unpack("<i", m[:4])[0]:
                    j += np.frombuffer(m[44:], "<f8").reshape(1 + len(s.COLS), nc)[k]
            col = (q[:, :nc] + q[:, nc:]).sum(axis=0)
            ext, tot, E = b[4:4 + nc] > b[2], ab[-1], float(e["E_wall"][-1])
            res["end"] = {"walljump - budget": abs(col.sum() - E) / tot, "journal - budget": abs(j.sum() - E) / tot,
                          "journal - walljump, columns": float(np.abs(j - col).sum()) / tot,
                          "rings + exterior - budget": abs(col[ext].sum() + col[~ext].sum() - E) / tot, "limit": 1e-10,
                          "E_wall_J": E, "rings_J": col[~ext].sum(), "exterior_J": col[ext].sum()}
        return res
    res = {r.name: step(f"heat {r.name}", one, r) for r in runs}
    f = OUT / ("W_heat_" + "_".join(r.name.split("_syncwall")[0] for r in runs) + ".json")
    f.write_text(json.dumps(res, indent=1, default=float))
    print(f.read_text())
    step("push", push, [f], "wall heat of the W members so far")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["pair", "member", "images", "fields", "heat"])
    ap.add_argument("runs", type=Path, nargs="+")
    ap.add_argument("--labels", nargs=2)
    ap.add_argument("--label")
    ap.add_argument("--workers", default="8")
    ap.add_argument("--scorer", type=Path, default=SCORER)
    a = ap.parse_args()
    SCORER = a.scorer
    if a.what == "pair":
        pair(*a.runs, a.labels)
    elif a.what == "member":
        d = member(with_alpha(a.runs[0]), a.label)
        step("push", push, [d / n for n in ("budget.csv", "score.json", "close_check.json", "drops.json")], f"{a.label} score and close")
    elif a.what == "images":
        images(a.runs[0], a.label, a.workers)
    elif a.what == "fields":
        step("fields", lambda: call([REPO / "scripts/export_run_fields.py", a.runs[0] / "run", "--label", a.label, "--out", OUT / a.label]))
        step("push fields", push, [OUT / a.label], f"{a.label} fields")
    else:
        heat(a.runs)
    print("\nFAILED STEPS:", FAILED or "none", flush=True)
    raise SystemExit(bool(FAILED))
