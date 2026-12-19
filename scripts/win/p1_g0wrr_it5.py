"""Single authorized convergence run; no retries or overwrites."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import yaml
from lipsim import batch
from lipsim.io.pluto import read_grid

sys.path.insert(0, 'D:/sim_tools/P1_ops_1206')
from capacity import Lease, base, put

LABEL = 'high_xg4bd_C_G0wrr_it5'


def preserve(rd, out):
    out.mkdir(exist_ok=False)
    for p in [*rd.glob('*.log'), rd/'dbl.out', rd/'budget.csv', rd/'pluto.ini']:
        if p.is_file():
            shutil.copy2(p, out/p.name)
    records = []
    if (rd/'grid.out').exists() and (rd/'dbl.out').exists():
        g = read_grid(rd/'grid.out')
        for line in reversed((rd/'dbl.out').read_text().splitlines()):
            row = line.split()
            if len(row)<7 or row[4]!='single_file':
                continue
            p = rd/f'data.{int(row[0]):04d}.dbl'
            if not p.is_file() or p.stat().st_size!=8*len(g.x1)*len(g.x2)*len(row[6:]):
                continue
            dst=out/p.name
            shutil.copy2(p, dst)
            digest=hashlib.sha256(dst.read_bytes()).hexdigest()
            assert digest==hashlib.sha256(p.read_bytes()).hexdigest()
            records.append(dict(file=p.name, saved_ns=float(row[1]), saved_step=int(row[3]), sha256=digest))
            if len(records)==2:
                break
    put(out/'saved_snapshots.json', records)


def main():
    cfg=yaml.safe_load(Path('configs/batches/T071.yaml').read_text(encoding='utf8'))
    s, = [s for s in cfg['numerics']['runs'] if s['id']=='high_xg4bd_C_G0wrr']
    root=Path(cfg['root']); seed=root/'high_xg4bd_C_G0wr'/'it4'; rd=root/LABEL/'it5'
    spec=dict(s, id=LABEL, procs=16, start_it=5, picard=5, prev_run=str(seed))
    assert (spec['case'],spec['grid'],spec['nec'],spec['tstop_ns'],spec['src_on'],spec['rmax_par'])==('configs/cases/v1rsxgbd_high.yaml','G0wrr','thin',800,1,1000)
    assert Path(spec.get('tables',cfg['tables'])).resolve()==Path('D:/sim_runs/tables/v1d_kz').resolve()
    with (seed/'budget.csv').open() as f:
        assert float(list(csv.DictReader(f))[-1]['t_ns'])==800
    assert not rd.parent.exists(), 'existing convergence member; refusing to overwrite'
    job=Path(os.environ['SIM_OUT_DIR']); put(job/'spec.json',spec)
    ack=json.loads((base/'ack').read_text()); assert time.time()-ack['ts']<5 and ack['reserved']<=48
    lease=Lease(LABEL,16)
    class Checked:
        def __getattr__(self,k):
            return getattr(subprocess,k)
        def run(self,args,*a,**kw):
            if args[0]==cfg['mpiexec']:
                assert Path(kw['cwd']).resolve()==rd.resolve() and args[1:]==['-n','16',str(Path(cfg['pluto_exe']).resolve()),'-dec','16','1']
                ini=(rd/'pluto.ini').read_bytes(); rows=[x.split('#')[0].split() for x in ini.decode().splitlines()]
                v,=[r for r in rows if r and r[0]=='BD_ON']; assert len(v)==2 and float(v[1])==1
                put(job/'verified_before_mpi.json',dict(line=' '.join(v),sha256=hashlib.sha256(ini).hexdigest(),command=args))
            return subprocess.run(args,*a,**kw)
    try:
        lease.wait(); batch.subprocess=Checked()
        result=batch.run_one(spec,cfg); put(job/'result.json',result)
        row,=result['iterations']; assert row['returncode']==0, row
        with (rd/'budget.csv').open() as f:
            assert float(list(csv.DictReader(f))[-1]['t_ns'])==800
    except Exception:
        if rd.is_dir():
            preserve(rd,job/'failure_evidence')
        raise
    finally:
        lease.close()


if __name__=='__main__':
    main()
