"""Replay PARAM-1 against the frozen S4r client journal."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import sys
import time
from unittest.mock import patch

import finish_target
import numpy as np

CP = {"cu_cp_solid": {"T": [300, 600, 900, 1200, 1300, 1357],
                      "cp": [385, 416.7, 441.4, 480.3, 505.8, 524.5]},
      "cu_cp_liquid": 516.9}
OPTICS = {"cu_A1064_RT": 0.0274,
          "cu_resistivity": {"T": [293, 600, 900, 1200, 1357, 1357.01, 2000],
                             "rho_e": [x * 1e-8 for x in (1.678, 3.792, 6.041, 8.626, 10.16, 21.01, 27.39)]}}
CASES = {"P0": {}, "P0v": {}, "P1": CP, "P2": OPTICS, "P3": {**CP, **OPTICS}, "P4": {"cu_A1064_RT": 0.0084}}
OUTPUTS = ("target_source.bin", "target_source.npz", "sync_rings.npz", "crater_knots.bin")


class FixedClient(finish_target.Recorded):
    """Consume the archived response records while discarding the new responses."""

    def __init__(self, path):
        super().__init__(path)
        self.replies = hashlib.sha256()
        self.archived_replies = hashlib.sha256()

    def sendall(self, response):
        archived = self.record(b"S")
        if self.buf or len(archived) != len(response):
            raise RuntimeError(f"Reply framing differs at record {self.n}")
        self.replies.update(response)
        self.archived_replies.update(archived)


class SmokeComplete(BaseException):
    """Stop a prefix check after the 1000th successful reply."""


def check_control(out, baseline_dir, old, client, ledger):
    if client.replies.digest() != client.archived_replies.digest():
        raise RuntimeError("P0v reply bytes differ from the archived replies verified by P0")
    if ledger.getvalue().splitlines() != (old / "sync_ledger.csv").read_text().splitlines():
        raise RuntimeError("P0v ledger differs from the archived ledger verified by P0")
    for name in ("target_source.bin", "crater_knots.bin", "melt_history.csv", "source_meta.json"):
        if (out / name).read_bytes() != (baseline_dir / name).read_bytes():
            raise RuntimeError(f"P0v output differs from P0: {name}")
    for name in ("target_source.npz", "sync_rings.npz"):
        with np.load(out / name) as x, np.load(baseline_dir / name) as y:
            if set(x.files) != set(y.files) or any(
                x[k].shape != y[k].shape or x[k].dtype != y[k].dtype
                or x[k].tobytes() != y[k].tobytes() for k in x.files
            ):
                raise RuntimeError(f"P0v arrays differ from P0: {name}")
    print("P0v replies, ledger and target outputs match P0", flush=True)


def metrics(meta, deepest):
    removed = meta["vaporised_mass_kg"]
    pe = meta["pe_mass_kg"]
    return dict(evaporated_ng=(removed - pe) * 1e12, phase_explosion_ng=pe * 1e12,
                removed_ng=removed * 1e12, absorbed_uJ=meta["budget_J"]["abs"] * 1e6,
                crater_axis_um=meta["melt_depth_axis_m"] * 1e6,
                crater_radius_um=meta["melt_radius_m"] * 1e6, deepest_liquid_um=deepest * 1e6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("run", type=Path)
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke and args.case == "P0":
        parser.error("Use P0v for a smoke check")
    run, src, out = (p.resolve() for p in (args.run, args.src, args.out))
    old = run / "source"
    sys.dont_write_bytecode = True
    os.chdir(src / "src")
    sys.path.insert(0, str(src / "src"))
    import yaml
    from lipsim import params
    from lipsim.target import build, model, sync_server as server

    journal = old / "sync_journal.bin"
    with journal.open("rb") as stream:
        kind, size = struct.unpack("<cI", stream.read(5))
        hello = stream.read(size)
    if kind != b"C" or hello[:12] != server.MAGIC + struct.pack("<i", 0):
        raise RuntimeError("Expected a client hello")
    rows, flags, dt = struct.unpack("<2id", hello[12:])
    manifest = json.loads((run / "run_manifest.json").read_text(encoding="utf-8-sig"))
    command = manifest["server_command"]
    end = float(command[command.index("--t-end-ns") + 1]) * 1e-9
    if flags != 2 or not np.isclose(dt * (rows - 1), end, rtol=1e-12, atol=0):
        raise RuntimeError("Unexpected journal clock or coupling mode")
    casefile = Path(command[command.index("--case") + 1])
    print(f"{args.case}: {rows - 1} steps, dt={dt * 1e9:g} ns, flags={flags}", flush=True)
    start = time.perf_counter()
    original_step = model.Stepper.step
    deepest = []

    def step(stepper, *values, **kwargs):
        result = original_step(stepper, *values, **kwargs)
        if stepper.n in (1000, 10000):
            elapsed = time.perf_counter() - start
            print(f"step {stepper.n}: {elapsed:.1f}s, integration estimate {elapsed * stepper.nt / stepper.n / 60:.1f} min", flush=True)
        if stepper.n == stepper.nt:
            deepest.append(float(stepper.melt_max.max()))
        return result

    with patch.object(model.Stepper, "step", step):
        if args.case == "P0":
            argv = [finish_target.__file__, str(run), "--src", str(src), "--out", str(out), "--compare"]
            with patch.object(sys, "argv", argv):
                finish_target.main()
            comparison = json.loads((out / "compare.json").read_text())
            if not all(comparison.get(k) is True for k in ("journal_same", "ledger_same", "final", *OUTPUTS)):
                raise RuntimeError("P0 comparison failed")
            if (out / "source/melt_history.csv").read_bytes() != (old / "melt_history.csv").read_bytes():
                raise RuntimeError("P0 melt history differs")
            meta, saved = (json.loads((p / "source_meta.json").read_text()) for p in (out / "source", old))
            for item in (meta, saved):
                del item["sync"]["ended"]
            if meta != saved:
                raise RuntimeError("P0 metadata differs beyond connection-close status")
        else:
            baseline = json.loads((out.parent / "P0/metrics.json").read_text())
            get = params.get
            overrides = CASES[args.case]

            def copper(key, *values, **kwargs):
                if key in overrides:
                    return overrides[key]
                return get(key, *values, **kwargs)

            cfg = params.resolve(yaml.safe_load(casefile.read_text(encoding="utf-8")))
            out.mkdir(parents=True)
            client = FixedClient(journal)
            with patch.object(params, "get", copper), client.f as stream:
                # Keep the recorded gas-side feedback, including cumulative Knight transfer.
                ses = server.Session(cfg, dt, end)
                mat = ses.s.mat
                absorption = float(mat.absorptance(1400))
                values = dict(cu_cp_solid=dict(T=mat.Tcp.tolist(), cp=mat.cps.tolist()),
                              cu_cp_liquid=mat.cp_l, cu_A1064_RT=mat.A_RT,
                              cu_resistivity=dict(T=mat.Tr.tolist(), rho_e=mat.rr.tolist()),
                              A_1400_K=absorption, cp_solid_1200_K=float(mat.cp(1200)))
                print("MODEL", json.dumps(values), flush=True)
                if args.case == "P4" and round(absorption, 4) != 0.0635:
                    raise RuntimeError("P4 absorptance check failed")
                ledger = io.StringIO()
                ledger.write(",".join(server.LEDGER) + "\n")
                send = client.sendall

                def smoke_reply(response):
                    send(response)
                    if ses.s.n == 1000 and len(response) > 24:
                        raise SmokeComplete

                if args.smoke:
                    client.sendall = smoke_reply
                try:
                    reason = server.serve(ses, client, finish_target.Sink(), ledger)
                except SmokeComplete:
                    print("PASS smoke: 1000 steps and replies", flush=True)
                    return
                if reason != "client closed" or not ses.final or ses.s.n != rows - 1:
                    raise RuntimeError(f"Incomplete replay at row {ses.s.n}: {reason}")
                if stream.read(1) or client.sha.hexdigest() != baseline["journal_sha256"]:
                    raise RuntimeError("Archived input journal hash differs from P0")
                with np.load(old / "target_source.npz") as saved:
                    for key, data in (("t", ses.s.times), ("trans_used", ses.trans), ("pwall_used", ses.pwall)):
                        if not np.array_equal(saved[key], data):
                            raise RuntimeError(f"Recorded forcing differs: {key}")
                (out / "sync_ledger.csv").write_text(ledger.getvalue())
                summary = {"complete": True, "final": ses.final, "rows": ses.s.n,
                           "rows_total": ses.s.nt, "dt_ns": dt * 1e9, "ended": reason,
                           "wall_heat": ses.wall_heat, "knight_settle": ses.knight_settle,
                           "replay": None, "replay_max_abs_diff": None,
                           "replay_fields_differing": None, **ses.summary()}
                # Preserve the exact command-line dt representation in output metadata.
                summary["dt_ns"] = float(command[command.index("--dt-ns") + 1])
                new = out / "source"
                meta = build.write_outputs(new, cfg, ses.r, ses.s.result(), ses.trans, ses.pwall,
                                           ses.pe, ses.bp, 0, None,
                                           {"wall_pressure_from_previous_run": False, "sync": summary})
                np.savez_compressed(new / "sync_rings.npz", t=ses.s.times, r=ses.r,
                                    D=ses.geo[:, 0], R=ses.geo[:, 1],
                                    outstanding_kg=ses.outstanding, **ses.rings)
                np.concatenate([[rows], ses.s.times, *ses.geo.T]).astype("<f8").tofile(new / "crater_knots.bin")
                reply_hash = client.replies.hexdigest()
                print(f"Reply SHA-256: {reply_hash}", flush=True)
                if args.case == "P0v":
                    check_control(new, out.parent / "P0/source", old, client, ledger)
                (out / "replay_checks.json").write_text(json.dumps(
                    {"reply_sha256": reply_hash, "archived_reply_sha256": client.archived_replies.hexdigest(),
                     "model": values, "control_passed": args.case == "P0v"}, indent=2))
            comparison = baseline

    data = {"journal_sha256": comparison["journal_sha256"], **metrics(meta, deepest[0])}
    if not all(np.isfinite(value) for key, value in data.items() if key != "journal_sha256"):
        raise RuntimeError("Nonfinite PARAM-1 metrics")
    temp = out / "metrics.tmp"
    temp.write_text(json.dumps(data, indent=2))
    temp.replace(out / "metrics.json")
    print("wrote", out / "metrics.json", flush=True)


if __name__ == "__main__":
    main()
