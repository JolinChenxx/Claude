"""Wait for a complete T065 snapshot, then postprocess isolated, fixed inputs."""
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import psutil

REPO = Path(__file__).resolve().parents[2]
RAW = Path('D:/sim_runs')
IDS = ('high_xgp10_G0wr', 'high_xgp3_G0wr')
BASE = 'high_xg4_G0wr'


def index(rd):
    from lipsim.io.pluto import read_grid
    grid = read_grid(rd / 'grid.out')
    cells = len(grid.x1) * len(grid.x2)
    rows = []
    for line in (rd / 'dbl.out').read_bytes().splitlines(keepends=True):
        if not line.endswith(b'\n'):
            break
        fields = line.split()
        n, t = int(fields[0]), float(fields[1])
        if n != len(rows) or (rows and t <= rows[-1][1]) or fields[4:6] != [b'single_file', b'little']:
            raise ValueError(f'Unexpected snapshot index in {rd}: {fields[:6]}')
        path = rd / f'data.{n:04d}.dbl'
        size = 8 * cells * len(fields[6:])
        if not path.exists() or path.stat().st_size != size:
            break
        rows.append((n, t, line, path, size))
    return rows


def freeze(rd, dest, rows):
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(rd / 'grid.out', dest / 'grid.out')
    (dest / 'source').mkdir()
    shutil.copyfile(rd / 'source/source_meta.json', dest / 'source/source_meta.json')
    budget = (rd / 'budget.csv').read_bytes().splitlines(keepends=True)
    (dest / 'budget.csv').write_bytes(b''.join(line for line in budget if line.endswith(b'\n')))
    for _, _, _, path, size in rows:
        stamp = path.stat().st_mtime_ns
        target = dest / path.name
        shutil.copyfile(path, target)
        if target.stat().st_size != size or path.stat().st_mtime_ns != stamp:
            raise RuntimeError(f'Snapshot changed while copying: {path}')
    (dest / 'dbl.out').write_bytes(b''.join(row[2] for row in rows))


def select_frames(meta, times, gate):
    return [f for f in meta['frames'] if times[0] <= f['t_ns'] + 28 and times[-1] >= f['t_ns'] + 28 + gate
            and sum(f['t_ns']+28-0.001 <= t <= f['t_ns']+28+gate+0.001 for t in times) >= 2]


def run(*args):
    subprocess.run([sys.executable, '-B', '-u', *map(str,args)], cwd=REPO, check=True,
                   creationflags=subprocess.IDLE_PRIORITY_CLASS)


def summarize(job, manifest):
    import numpy as np
    import pandas as pd
    samples, widths, budgets = [], [], {}
    for m in (*IDS, BASE):
        base = m == BASE
        d = REPO/'results/T060'/m/'it2' if base else job/m
        dep = pd.read_csv(d/('diagnostics/laser_deposition.csv' if base else 'laser_deposition.csv'))
        for label in (40, 50, 60, 70, 80):
            r = dep.iloc[(dep.t_ns-label).abs().argmin()]
            if abs(r.t_ns-label) > 0.05:
                raise ValueError(f'Missing snapshot near {label} ns in {m}')
            samples.append((m, label, r.t_ns, r.z_abs_um, r.z90_abs_um))
        im = d/'image_v2r_t28'
        met = pd.read_csv(im/'metrics_b_sa_high.csv')
        if not base:
            if sorted(met.t_ns.tolist()) != manifest['members'][m]['covered_labels_ns']:
                raise ValueError(f'Missing covered metrics in {m}')
            manifest['members'][m]['gain_ref_ns'] = json.loads((im/'image_summary.json').read_bytes())['b_sa_high']['t_ref_used_ns']
        for r in met.query('80 <= t_ns <= 300').itertuples():
            z, x = np.sqrt([r.sigma_z2_um2, r.sigma_x2_um2])
            widths.append((m, r.t_ns, z, x, z/x if x else np.nan))
        b = pd.read_csv((RAW/'T060'/m/'it2' if base else job/m/'frozen')/'budget.csv')
        if not b.t_ns.is_monotonic_increasing or not b.t_ns.is_unique:
            raise ValueError(f'Unexpected budget times for {m}')
        budgets[m] = b
    common = min(b.t_ns.iloc[-1] for b in budgets.values())
    energy = [(m, common, np.interp(common,b.t_ns,b.E_gas_abs)) for m,b in budgets.items()]
    for name, columns, rows in [('absorption_heights','member,nominal_ns,sample_ns,z_abs_um,z90_abs_um',samples),
                               ('primary_widths','member,frame_ns,sigma_z_um,sigma_x_um,sigma_z_over_sigma_x',widths),
                               ('common_energy','member,common_ns,E_gas_abs_J',energy)]:
        with (job/(name+'.csv')).open('w',newline='') as f:
            writer=csv.writer(f); writer.writerow(columns.split(',')); writer.writerows(rows)


def main():
    proc = psutil.Process()
    proc.nice(psutil.IDLE_PRIORITY_CLASS)
    proc.cpu_affinity([proc.cpu_affinity()[-1]])
    if proc.nice() != psutil.IDLE_PRIORITY_CLASS or len(proc.cpu_affinity()) != 1:
        raise RuntimeError('Idle priority or single CPU affinity not in effect')
    print('Idle priority; single CPU affinity:', proc.cpu_affinity(), flush=True)
    for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
        os.environ[name] = '1'
    import yaml
    from lipsim import params
    job = Path(os.environ['SIM_OUT_DIR'])
    if job.resolve() != (RAW/'T065_interim').resolve():
        raise RuntimeError('Requires own T065_interim job directory')
    src = {m: RAW/'T065'/m/'it2' for m in IDS}
    last = None
    while True:
        rows = index(src[IDS[0]])
        t = rows[-1][1] if rows else None
        if t is not None and t >= 80.0:
            break
        if last != t:
            print(f'Waiting for completed K=10 snapshot >=80 ns; latest {t} ns', flush=True)
            last = t
        if (RAW/'T065_batch/exitcode.txt').exists():
            raise RuntimeError('Batch ended before the 80 ns snapshot')
        time.sleep(60)
    selected = {IDS[0]:rows, IDS[1]:index(src[IDS[1]])}
    manifest = {'frozen_at':datetime.now().astimezone().isoformat(), 'members':{}}
    for m, records in selected.items():
        freeze(src[m], job/m/'frozen', records)
        manifest['members'][m] = {'count':len(records), 'last_t_ns':records[-1][1]}
    for m, records in selected.items():
        run('scripts/laser_deposition.py',job/m/'frozen','--tmax',records[-1][1],'--out',job/m/'laser_deposition.csv')
    for m, records in selected.items():
        sc = yaml.safe_load((REPO/'configs/imaging/v2_rim.yaml').read_text(encoding='utf-8'))
        meta = yaml.safe_load((REPO/sc['series']['high']['frames']).read_text(encoding='utf-8'))['sets']['high']
        meta['frames'] = select_frames(meta,[r[1] for r in records],round(params.get('gate_width')*1e9,9))
        labels = sorted({f['t_ns'] for f in meta['frames']})
        if not labels:
            raise RuntimeError(f'No complete imaging gates in {m}')
        manifest['members'][m]['covered_labels_ns'] = labels
        md = job/m/'frames_complete.yaml'; md.write_text(yaml.safe_dump({'sets':{'high':meta}}),encoding='utf-8')
        sc['series']['high']['frames'] = md.as_posix()
        cfg = job/m/'v2_rim_interim.yaml'; cfg.write_text(yaml.safe_dump(sc),encoding='utf-8')
        out = job/m/'image_v2r_t28'
        run('-m','lipsim.image',job/m/'frozen','--series','high','--tables',RAW/'tables/v1d','--scenarios',cfg,
            '--workers',1,'--t-offset-ns',28,'--out',out)
        run('scripts/peak_lift.py',out,'--series','high','--out',out/'peak_lift.csv')
    summarize(job, manifest)
    (job/'interim_summary.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('Interim products ready for validation and handoff:',job,flush=True)


if __name__ == '__main__':
    main()
