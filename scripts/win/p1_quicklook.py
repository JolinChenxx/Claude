"""One T071 C G0wr it4 quick look, with plots when imaging finishes."""
import csv
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, 'D:/sim_tools/P1_ops_1206')
from capacity import Lease


def main():
    rd = Path('D:/sim_runs/T071/high_xg4bd_C_G0wr/it4')
    out = Path('results/T071/quicklook_C_G0wr_it4/image_v2r_t28')
    members = {
        'T060 旧模型(v3成像)': Path('results/T069/T060_xg4/image_v3r_t28'),
        'T060 旧模型(v2成像)': Path('results/T060/high_xg4_G0wr/it2/image_v2r_t28'),
        '修bug+点火 T071 it4(快速成像)': out,
    }
    figs = [Path(f'results/figures/frames_P1_{part}.png') for part in ('early','late')]
    assert not out.exists() and not any(p.exists() for p in figs), 'refusing to overwrite'
    with (rd/'budget.csv').open() as f:
        assert float(list(csv.DictReader(f))[-1]['t_ns']) == 800
    ack = json.loads(Path('D:/sim_tools/P1_ops_1206/capacity/ack').read_text())
    assert time.time()-ack['ts'] < 5 and ack['reserved'] <= 48
    lease = Lease('P1_quicklook_C_it4',16)
    try:
        lease.wait()
        subprocess.run([sys.executable,'-B','-u','-m','lipsim.image',str(rd),'--series','high',
                        '--scenarios','configs/imaging/v2_rim.yaml','--tables','D:/sim_runs/tables/v1d_kz',
                        '--t-offset-ns','28','--workers','16','--out',str(out)],check=True)
        expected = None
        for path in members.values():
            with np.load(path/'frames_b_sa.npz',allow_pickle=False) as frames:
                times = frames['t_ns'].tolist()
                assert len(times)==len(set(times))==29 and np.isfinite(frames['radiance']).all()
            with (path/'metrics_b_sa_high.csv').open() as f:
                assert [float(r['t_ns']) for r in csv.DictReader(f)] == times
            assert expected is None or times==expected
            expected=times
        summary=json.loads((out/'image_summary.json').read_text())
        assert summary['t_offset_ns']==28 and summary['b_sa_high']['t_ref_used_ns']==300
        subprocess.run([sys.executable,'-B','scripts/plot_frames_t065.py','--tag','P1','--members',
                        *(f'{k}={v}' for k,v in members.items())],check=True)
        for path in figs:
            with Image.open(path) as img:
                assert img.format=='PNG' and min(img.size)>100
                img.verify()
        print('Quick-look figures ready for handoff:', *figs,flush=True)
    finally:
        lease.close()


if __name__=='__main__':
    main()
