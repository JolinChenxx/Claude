"""Run P1 experiment quick looks inside the existing T071 worker reservations."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
ROOT = Path('D:/sim_runs')
CONTROL = ROOT/'T071_P1'
GIT = Path(os.environ['LOCALAPPDATA'])/'CodexTaskTools/MinGit-2.56.1/cmd/git.exe'


def run(*args):
    subprocess.run([sys.executable, '-B', '-u', *map(str, args)], cwd=REPO, check=True)


def wait_job(name):
    import psutil
    job = ROOT/name
    meta = json.loads((job/'job.json').read_text(encoding='utf-8-sig'))
    while not (job/'exitcode.txt').exists():
        if not psutil.pid_exists(meta['pid']):
            raise RuntimeError(f'{name}: launcher disappeared')
        time.sleep(5)
    if (job/'exitcode.txt').read_text().strip() != '0':
        raise RuntimeError(f'{name} unsuccessful; see original logs')


def inputs(member, it):
    return ROOT/'T071'/f'high_xg4bd_{member}_G0wr'/f'it{it}'


def quick(member, it):
    return Path(f'results/T071/quicklook_{member}_G0wr_it{it}')


def production(m):
    return [str(inputs(m, 5)), '--series', 'high', '--tables', str(ROOT/'tables'/('v1d_kz' if m=='C' else 'v1d_b')),
            '--scenarios', 'configs/imaging/'+('v3_rim_kz.yaml' if m=='C' else 'v3_rim.yaml'), '--t-offset-ns', '28',
            '--workers', '16', '--out', str(REPO/'results/T071/images'/f'high_xg4bd_{m}_G0wr'/'it5')]


def scores(it):
    old = Path('results/T060/high_xg4_G0wr/it2')
    members = [('T060旧', old/'image_v2r_t28', old/'diagnostics/shock_track.csv')]
    cases = [('T071 it4', quick('C', 4))]
    if it == 5:
        cases.extend((f'T071 {m} it5', quick(m, 5)) for m in 'BC')
    members.extend((name, d/'image_v2r_t28', d/'shock_track.csv') for name, d in cases)
    args = []
    for name, image, shock in members:
        if not shock.is_file() or not (image/'image_summary.json').is_file():
            raise RuntimeError(f'{name}: missing score inputs')
        args += ['--member', f'{name}={image},{shock}']
    run('scripts/scorecard_p1.py', *args, '--out', f'results/P1/scorecard_it{it}.md')


def track(m, it):
    run('scripts/shock_track.py', inputs(m, it), '--out', quick(m, it)/'shock_track.csv')


def before_v3(args):
    m, = [m for m in 'BC' if list(map(os.path.normcase, production(m))) == list(map(os.path.normcase, args))]
    dest = quick(m, 5)/'image_v2r_t28'
    if dest.exists():
        raise FileExistsError(f'Not overwriting existing output: {dest}')
    v2 = list(args)
    v2[v2.index('--scenarios')+1] = 'configs/imaging/v2_rim.yaml'
    v2[v2.index('--out')+1] = str(dest)
    # The quick-look output is distinct; the production-only guard will not match it.
    run('-m', 'lipsim.image', *v2)
    track(m, 5)
    (CONTROL/f'quicklook_{m}_it5.ready').touch(exist_ok=False)
    if m == 'B':
        while not (CONTROL/'quicklook_C_it5.ready').exists():
            time.sleep(10)
        wait_job('P1_score_it4')
        scores(5)
    # Only a published combined handoff releases the original production command.
    paths = ['handoff/to_claude/P1-it5-quicklook.md', 'results/P1/scorecard_it5.md']
    while not all(subprocess.run([GIT, 'cat-file', '-e', f'origin/ws:{p}'], cwd=REPO,
                                 stderr=subprocess.DEVNULL).returncode == 0 for p in paths):
        time.sleep(30)


if __name__ == '__main__':
    if sys.argv[1:] == ['score-it4']:
        wait_job('P1_quicklook_C_it4')
        track('C', 4)
        scores(4)
    elif sys.argv[1:2] == ['before-v3']:
        before_v3(sys.argv[2:])
    else:
        raise SystemExit('expected score-it4 or before-v3 ARGS')
