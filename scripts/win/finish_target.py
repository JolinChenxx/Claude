"""Write the target outputs of a finished live run whose target server was ended before it had written them.

    python scripts/win/finish_target.py <run dir> --src <repo copy of the run's launcher> --out <new dir> [--compare]

The same Session and serve() of the run's own source copy receive the client messages of source/sync_journal.bin again. Every reply must
equal the recorded one byte for byte, the new journal must have the recorded SHA-256 and the new ledger the recorded text. Only then the
outputs are written, by the lines of sync_server.main. The run directory is only read.
<out>/run is a junction to the run, <out>/source holds the new outputs and hard links to the journal and the ledger, <out>/run_manifest.json
is the recorded manifest plus the entry target_outputs; server_rc stays as recorded.
--compare: the run has outputs; compare the arrays and the numbers with them, write nothing but <out>/compare.json."""
import argparse
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path


class Recorded:
    """Socket stand-in: hands out the recorded client messages and compares the replies."""

    def __init__(self, path):
        self.f, self.buf, self.n = open(path, "rb", buffering=1 << 24), b"", 0
        self.sha = hashlib.sha256()

    def record(self, kind):
        h = self.f.read(5)
        if not h and kind == b"C":
            return b""
        size = struct.unpack("<I", h[1:])[0] if len(h) == 5 else -1
        b = self.f.read(max(size, 0))
        if h[:1] != kind or len(b) != size:
            raise RuntimeError(f"journal record {self.n}: expected {kind!r}, found {h!r}, {len(b)} bytes")
        self.sha.update(h + b); self.n += 1
        return b

    def recv(self, n):
        if not self.buf:
            self.buf = self.record(b"C")
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def sendall(self, b):
        if self.buf or self.record(b"S") != b:
            raise RuntimeError(f"reply {self.n} differs from the recorded one")


class Sink:
    """Journal of the new session: hash only."""

    def __init__(self):
        self.sha = hashlib.sha256()

    def write(self, b):
        self.sha.update(b)

    def flush(self):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path); ap.add_argument("--src", type=Path, required=True); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    os.chdir(a.src / "src"); sys.path.insert(0, str(a.src / "src"))
    import numpy as np
    import yaml
    from lipsim import params as P
    from lipsim.target import build as tb, sync_server as ss
    old, man = a.run / "source", json.loads((a.run / "run_manifest.json").read_text(encoding="utf-8-sig"))
    cmd = man["server_command"]; arg = lambda k: cmd[cmd.index(k) + 1]  # noqa: E731
    if man["pluto_rc"] != 0 or "--replay" in cmd or (old / "source_meta.json").exists() != a.compare:
        raise SystemExit("not a finished live run without target outputs (or, with --compare, one with them)")
    a.out.mkdir(parents=True)
    new = a.out / "source"; new.mkdir()
    cfg = P.resolve(yaml.safe_load(Path(arg("--case")).read_text(encoding="utf-8")))
    dt_ns = float(arg("--dt-ns")) if "--dt-ns" in cmd else cfg["numerics"]["dt_ns"]
    ses = ss.Session(cfg, dt_ns * 1e-9, float(arg("--t-end-ns")) * 1e-9)
    rec, jr, ledger, t0 = Recorded(old / "sync_journal.bin"), Sink(), io.StringIO(), time.time()
    ledger.write(",".join(ss.LEDGER) + "\n")
    why = ss.serve(ses, rec, jr, ledger)
    same = {"replies": rec.n, "ended": why, "final": ses.final, "rows": ses.s.n, "journal_sha256": jr.sha.hexdigest(),
            "journal_same": jr.sha.hexdigest() == rec.sha.hexdigest() and not rec.f.read(1),
            "ledger_same": ledger.getvalue().splitlines() == (old / "sync_ledger.csv").read_text().splitlines(), "replay_seconds": round(time.time() - t0, 1)}
    print(json.dumps(same), flush=True)
    if not (same["journal_same"] and same["ledger_same"] and ses.final and why == "client closed" and ses.s.n == ses.s.nt):
        raise SystemExit("the replay is not the recorded session: nothing written")
    n, t0 = ses.s.n, time.time()                              # from here on: sync_server.main, unchanged
    tb.write_outputs(new, cfg, ses.r, ses.s.result(), ses.trans[:n + 1], ses.pwall[:n + 1], ses.pe, ses.bp, 0, None,
                     {"wall_pressure_from_previous_run": False,
                      "sync": {"complete": True, "final": ses.final, "rows": n, "rows_total": ses.s.nt, "dt_ns": dt_ns, "ended": why,
                               "wall_heat": ses.wall_heat, "knight_settle": ses.knight_settle, "replay": None, "replay_max_abs_diff": None,
                               "replay_fields_differing": None, **ses.summary()}})
    t, D, R = ses.s.times[:n + 1], *ses.geo[:n + 1].T
    np.savez_compressed(new / "sync_rings.npz", t=t, r=ses.r, D=D, R=R, outstanding_kg=ses.outstanding, **{k: x[:n + 1] for k, x in ses.rings.items()})
    np.concatenate([[n + 1], t, D, R]).astype("<f8").tofile(new / "crater_knots.bin")
    same["write_seconds"] = round(time.time() - t0, 1)
    if a.compare:
        res = {f: hashlib.sha256((new / f).read_bytes()).digest() == hashlib.sha256((old / f).read_bytes()).digest() for f in ("target_source.bin", "crater_knots.bin")}
        for f in ("target_source.npz", "sync_rings.npz"):
            with np.load(new / f, allow_pickle=True) as x, np.load(old / f, allow_pickle=True) as y:
                res[f] = sorted(x.files) == sorted(y.files) and all(x[k].dtype == y[k].dtype and x[k].tobytes() == y[k].tobytes() for k in x.files)

        def differing(x, y, path=""):
            if isinstance(x, dict) and isinstance(y, dict):
                return [d for k in sorted({*x, *y}) for d in differing(x.get(k), y.get(k), f"{path}/{k}")]
            return [] if x == y else [f"{path}: {x!r:.60} | {y!r:.60}"]
        res["source_meta.json differs in"] = differing(*(json.loads((d / "source_meta.json").read_text()) for d in (new, old)))
        (a.out / "compare.json").write_text(json.dumps({**same, **res}, indent=1)); print(json.dumps(res, indent=1))
        return
    for f in ("sync_journal.bin", "sync_ledger.csv"):
        os.link(old / f, new / f)
    subprocess.run(["cmd", "/c", "mklink", "/J", str(a.out / "run"), str(a.run / "run")], check=True, capture_output=True)
    man["target_outputs"] = {"by": "finish_target.py", "reason": "server ended by the launcher 600 s after PLUTO, before its outputs were written", "source_run": str(a.run), **same}
    (a.out / "run_manifest.json").write_text(json.dumps(man, indent=1))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
