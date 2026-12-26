"""Measure the stationary thin fixture against its table-absent reference."""

import hashlib
import json
import shutil
import struct
from pathlib import Path

import numpy as np


TOOLS = Path("D:/sim_tools/T117")
RUNS = Path("D:/sim_runs/T117")
source = RUNS / "be_thin_v3/thin_16"
destination = RUNS / "be_thin_legacy_1220A"


def load_step(case, step):
    row, = (line.split() for line in (case / "dbl.out").read_text().splitlines()
            if int(line.split()[3]) == step)
    field = np.fromfile(case / f"data.{int(row[0]):04d}.dbl", "<f8")
    return row, field.reshape(len(row[6:]), -1)


if __name__ == "__main__":
    tools = TOOLS
    bootstrap = (tools / "shared_v2.py").read_text()
    prefix = bootstrap[:bootstrap.index("audit=r")]
    exec(prefix.replace("root.mkdir()", "root = destination\nroot.mkdir()"))
    binary = tools / "mpi/pluto.exe"
    expected = json.loads((tools / "freeze.json").read_text())["binaries"]["mpi"]["sha256"]
    if hashlib.sha256(binary.read_bytes()).hexdigest() != expected:
        raise ValueError("frozen binary mismatch")
    command = [mpi, "-n", "16", str(binary), "-dec", "16", "1", "-maxsteps", "1001"]
    shutil.copytree(source / "lip_tables", destination / "lip_tables",
                    ignore=shutil.ignore_patterns("wall.bin"))
    shutil.copy2(source / "pluto.ini", destination / "pluto.ini")
    run(command, destination, destination / "stdout.log", 16)
    table_clock, table = load_step(source, 1000)
    legacy_clock, legacy = load_step(destination, 1000)
    if table_clock[1:4] != legacy_clock[1:4] or table_clock[6:] != legacy_clock[6:]:
        raise ValueError("unmatched step clock or field list")
    stream = (source / "lip_tables/wall.bin").read_bytes()
    magic, version, _, nr, nz, _, _ = struct.unpack_from("<8s4i2d", stream)
    if magic != b"SV1AWAL2" or version != 2:
        raise ValueError("unexpected thin wall encoding")
    solid = np.frombuffer(stream, dtype=np.uint8, count=nr*nz, offset=40+8*(nr+nz)).astype(bool)
    if table.shape != legacy.shape or table.shape[1] != len(solid):
        raise ValueError("unmatched grid")
    if not np.isfinite(table).all() or not np.isfinite(legacy).all():
        raise ValueError("nonfinite reference fields")
    difference = abs(table[:, ~solid] - legacy[:, ~solid])
    output = {
        "step": 1000,
        "solver_ns": float(legacy_clock[1]),
        "thin_solid_cells_excluded": int(solid.sum()),
        "common_gas_cells": int((~solid).sum()),
        "field_max_abs": dict(zip(table_clock[6:], difference.max(axis=1).tolist())),
        "legacy_binary_sha256": expected,
    }
    (destination / "comparison.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2), flush=True)
