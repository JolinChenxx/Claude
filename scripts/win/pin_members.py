"""Pin the ranks of the live PLUTO members on 109C to disjoint physical cores (two processor groups of 32 cores, two threads per core).

    python scripts/win/pin_members.py                 list the live members, their ranks and masks
    python scripts/win/pin_members.py NAME=GROUP:FIRST [...]    pin the 16 ranks of the run folder NAME to 16 cores from FIRST

Touches only pluto.exe processes whose working directory lies in a named run folder under D:\\sim_runs\\SYNC_1223."""
import ctypes as c
import sys
from collections import Counter, defaultdict
from ctypes import wintypes as w
from pathlib import Path

import psutil

BASE = Path(r"D:\sim_runs\SYNC_1223")
K = c.WinDLL("kernel32", use_last_error=True)


class GA(c.Structure):
    _fields_ = [("mask", c.c_size_t), ("group", w.WORD), ("reserved", w.WORD * 3)]


K.OpenThread.argtypes, K.OpenThread.restype = [w.DWORD, w.BOOL, w.DWORD], w.HANDLE
K.GetThreadGroupAffinity.argtypes = [w.HANDLE, c.POINTER(GA)]
K.SetThreadGroupAffinity.argtypes = [w.HANDLE, c.POINTER(GA), c.POINTER(GA)]
K.CloseHandle.argtypes = [w.HANDLE]


def members():
    m = defaultdict(list)
    for p in psutil.process_iter(["name"]):
        try:
            if (p.info["name"] or "").lower() == "pluto.exe":
                d = Path(p.cwd())
                m[d.relative_to(BASE).parts[0] if d.is_relative_to(BASE) else str(d)].append(p)
        except (psutil.Error, OSError):
            continue
    return m


def threads(p, ga=None):
    got = Counter()
    for t in p.threads():
        h = K.OpenThread(0x0020 | 0x0040, False, t.id)     # set and query information
        if not h:
            got["no access"] += 1
            continue
        if ga is not None and not K.SetThreadGroupAffinity(h, c.byref(ga), None):
            got[f"error {c.get_last_error()}"] += 1
        g = GA()
        K.GetThreadGroupAffinity(h, c.byref(g))
        got[(g.group, hex(g.mask))] += 1
        K.CloseHandle(h)
    return dict(got)


M = members()
for a in sys.argv[1:]:
    name, at = a.split("=")
    group, first = map(int, at.split(":"))
    ranks = sorted(M[name], key=lambda p: p.pid)
    if len(ranks) != 16 or first + 16 > 32:
        print(name, "NOT PINNED:", len(ranks), "ranks")
        continue
    for i, p in enumerate(ranks):
        threads(p, GA(mask=3 << (2 * (first + i)), group=group))
for name, ranks in M.items():
    print(name, len(ranks), "ranks", "| budget:", *((BASE / name / "run/budget.csv").read_text().splitlines()[-1].split(",")[:1] if (BASE / name / "run/budget.csv").exists() else ["-"]), "ns")
    for p in sorted(ranks, key=lambda p: p.pid):
        print("  ", p.pid, threads(p))
