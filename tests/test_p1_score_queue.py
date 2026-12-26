"""Workstation dispatch tests (no solver, imaging, or network)."""
import os
from pathlib import Path
import sys
from unittest.mock import Mock

import pytest

pytestmark = pytest.mark.skipif(os.name != 'nt', reason='Windows workstation queue')


@pytest.mark.parametrize('m', ['B', 'C'])
def test_quicklook_before_published_handoff(m, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'scripts/win'))
    import p1_score_queue as q
    from lipsim.image.dispatch import dispatch

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(q, 'CONTROL', tmp_path)
    env = {'SIM_OUT_DIR': str(q.ROOT/'T071_P1')}
    cmd = q.production(m)
    calls = []
    def fake_run(args, **kwargs):
        calls.append(args)
        return Mock(returncode=0)
    monkeypatch.setattr(q.subprocess, 'run', fake_run)
    assert dispatch(cmd, env, tmp_path/'absent') is None
    assert calls.pop()[4:] == ['before-v3', *cmd]
    assert dispatch(cmd, {}, tmp_path/'absent') is None and not calls
    if m == 'B':
        (tmp_path/'quicklook_C_it5.ready').touch()
    monkeypatch.setattr(q, 'wait_job', lambda name: calls.append(name))
    monkeypatch.setattr(q, 'scores', lambda it: calls.append(it))
    q.before_v3(cmd)
    image, shock = calls[:2]
    assert image[3:5] == ['-m', 'lipsim.image']
    assert image[image.index('--workers')+1] == '16'
    assert image[image.index('--scenarios')+1] == 'configs/imaging/v2_rim.yaml'
    assert image[image.index('--tables')+1] == cmd[cmd.index('--tables')+1]
    assert str(q.quick(m, 5)/'image_v2r_t28') == image[-1]
    assert 'scripts/shock_track.py' in shock and (tmp_path/f'quicklook_{m}_it5.ready').exists()
    assert calls[2:-2] == (['P1_score_it4', 5] if m=='B' else [])
    assert all('cat-file' in a for a in calls[-2:])
    calls.clear()
    assert dispatch(image[5:], env, tmp_path/'absent') is None and not calls
