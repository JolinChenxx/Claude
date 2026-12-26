"""Capture native target snapshots during a verified finish_target comparison."""
import argparse
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

import finish_target
import numpy as np


STEPS = (28_800, 36_800, 52_800)
TIMES_NS = (180, 230, 330)
COMPARED = ("target_source.bin", "target_source.npz", "sync_rings.npz", "crater_knots.bin")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="New comparison directory")
    parser.add_argument("--fields", type=Path, required=True)
    args = parser.parse_args()
    run, source, out, fields = (p.resolve() for p in (args.run, args.src, args.out, args.fields))
    old = run / "source"
    new = out / "source"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source / "src"))
    os.chdir(source / "src")
    from lipsim.target.model import Stepper

    original_step = Stepper.step
    snapshots = {}
    grid = {}

    def capture(stepper, *step_args, **kwargs):
        result = original_step(stepper, *step_args, **kwargs)
        if stepper.n in STEPS:
            snapshots[stepper.n] = (stepper.times[stepper.n], stepper.T.copy())
            if not grid:
                grid.update(r=stepper.r.copy(), dz=stepper.dz.copy(),
                            zc=(stepper.zface[:-1] + stepper.zface[1:]) / 2,
                            Tm=float(stepper.mat.Tm))
            print(f"Captured step {stepper.n} at {stepper.times[stepper.n] * 1e9:g} ns", flush=True)
        return result

    replay_argv = [finish_target.__file__, str(run), "--src", str(source),
                   "--out", str(out), "--compare"]
    with patch.object(Stepper, "step", capture), patch.object(sys, "argv", replay_argv):
        finish_target.main()

    comparison = json.loads((out / "compare.json").read_text(encoding="utf-8"))
    if not all(comparison.get(k) is True for k in ("journal_same", "ledger_same", "final", *COMPARED)):
        raise RuntimeError("Journal, ledger or archived target output comparison failed")
    if (new / "melt_history.csv").read_bytes() != (old / "melt_history.csv").read_bytes():
        raise RuntimeError("Archived melt history differs")
    replay_meta, archive_meta = (
        json.loads((folder / "source_meta.json").read_text(encoding="utf-8")) for folder in (new, old)
    )
    ended = [meta["sync"].pop("ended") for meta in (replay_meta, archive_meta)]
    if replay_meta != archive_meta:
        raise RuntimeError("Archived source metadata differs beyond the connection close status")
    print(f"Melt history and metadata checks passed. Connection close statuses: {ended!r}", flush=True)

    times, profiles = zip(*(snapshots[n] for n in STEPS))
    temperature = np.stack(profiles)
    np.testing.assert_allclose(np.asarray(times) * 1e9, TIMES_NS, rtol=0, atol=1e-9)
    if temperature.shape != (len(STEPS), grid["r"].size, grid["zc"].size) or not np.isfinite(temperature).all():
        raise RuntimeError("Invalid target snapshot profiles")
    temporary = fields.with_suffix(".tmp.npz")
    np.savez_compressed(temporary, t_snap=np.asarray(times), T=temperature,
                        melt_indicator=temperature >= grid["Tm"], **grid)
    os.replace(temporary, fields)
    print("wrote", fields, flush=True)


if __name__ == "__main__":
    main()
