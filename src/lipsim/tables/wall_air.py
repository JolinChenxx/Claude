"""Side table and option file of the floor temperature jump for molecular air (docs/WALL_JUMP.md).

    python -m lipsim.tables.wall_air --tables <lip_tables> --config configs/tables/v1d_kz.yaml --member lo|hi --workers N

Reads eos.bin and opt.bin of <lip_tables>, solves the same equilibrium at the same nodes and writes into --out (default:
<lip_tables>) wall_air.bin (format in pluto/lip/lip_wall_io.c), wall_air.json (parent hashes, reproduction of the parent)
and wall_jump.txt (alpha of the member). Nothing is written if the parent tables are not reproduced within LIMIT."""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml

from lipsim import params as P
from lipsim.tables.build import _sha, grid, read_bin, set_stages, write_bin

MAGIC = "WALLAIR1"
LIMIT = 1.0e-6   # num: largest relative difference of kappa, p, e from the parent tables
MOLECULES = ("N2", "O2", "NO")


def _row(args):
    from lipsim.eos import mixture as mx
    from lipsim.transport.kappa import kappa
    lrho, Y, lts = args
    out = []
    for lt in lts:
        s = mx.equilibrium(10.0 ** lrho, 10.0 ** lt, float(Y))
        k = kappa(s)
        out.append([k["mol"] / k["total"], *(s.n.get(m, 0.0) / 10.0 ** lrho for m in MOLECULES), k["total"], s.p, s.e, s.ne])
    return out


def compute(axes, workers=1):
    """Arrays [rho, T, Y] of km_share, N_N2, N_O2, N_NO (1/kg), kappa, p, e, ne at the nodes of the parent table."""
    lr, lt, Y = axes.values()
    jobs = [(a, y, lt) for y in Y for a in lr]
    if workers > 1:
        with ProcessPoolExecutor(workers) as ex:
            rows = list(ex.map(_row, jobs, chunksize=max(1, len(jobs) // (workers * 8))))
    else:
        rows = [_row(j) for j in jobs]
    a = np.array(rows).reshape(len(Y), len(lr), len(lt), -1).transpose(3, 1, 2, 0)
    return dict(zip(("km_share", "N_N2", "N_O2", "N_NO", "kappa", "p", "e", "ne"), a))


def make(tables: Path, cfg: dict, workers=1):
    set_stages(cfg)
    ax, opt = read_bin(tables / "opt.bin")
    ax2, eos = read_bin(tables / "eos.bin")
    for a, b, c in zip(ax.values(), ax2.values(), grid(cfg)):
        if not np.array_equal(a, b) or a.shape != c.shape or not np.allclose(a, c, rtol=0, atol=1e-12):
            raise SystemExit("the axes of eos.bin, opt.bin and the table configuration differ")
    f = compute(ax, workers)
    diff = {}
    for k, parent in (("kappa", opt["kappa"]), ("p", eos["p"]), ("e", eos["e"]), ("ne", eos["ne"])):
        d = np.abs(f[k] - parent) / np.maximum(np.abs(parent), np.finfo(float).tiny)
        i = np.unravel_index(np.argmax(d), d.shape)
        diff[k] = {"max_rel": float(d.max()), "median_rel": float(np.median(d)), "nodes_above_limit": int((d > LIMIT).sum()),
                   "at": {n: float(v[j]) for (n, v), j in zip(ax.items(), i)}}
    fields = {k: f[k] for k in ("km_share", "N_N2", "N_O2", "N_NO")} | {"kappa": opt["kappa"]}
    assert all(np.isfinite(v).all() and (v >= 0).all() for v in fields.values()) and fields["km_share"].max() <= 1
    return ax, fields, diff


def write(out: Path, tables: Path, ax, fields):
    write_bin(out / "wall_air.bin", ax, fields)
    with open(out / "wall_air.bin", "ab") as fp:
        fp.write(f"{MAGIC} {_sha(tables / 'opt.bin')}\n".encode())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--member", choices=["lo", "hi"], required=True)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args(argv)
    out = a.out or a.tables
    ax, fields, diff = make(a.tables, yaml.safe_load(a.config.read_text(encoding="utf-8")), a.workers)
    man = {"version": MAGIC, "member": a.member, "alpha": P.get("wall_accommodation_air")[a.member], "config": str(a.config),
           "parent_sha256": {n: _sha(a.tables / n) for n in ("opt.bin", "eos.bin")}, "registry_sha256": P.registry_hash(),
           "limit": LIMIT, "parent_reproduction": diff}
    ok = all(diff[k]["max_rel"] <= LIMIT for k in ("kappa", "p", "e"))
    if ok:
        out.mkdir(parents=True, exist_ok=True)
        write(out, a.tables, ax, fields)
        (out / "wall_jump.txt").write_text(f"{man['alpha']!r}\n", newline="\n")
        man["wall_air_sha256"] = _sha(out / "wall_air.bin")
        (out / "wall_air.json").write_text(json.dumps(man, indent=1))
    print(json.dumps(man, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
