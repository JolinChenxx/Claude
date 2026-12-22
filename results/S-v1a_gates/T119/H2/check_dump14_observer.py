from collections import defaultdict
import gzip
import json
from pathlib import Path
import struct
import sys

def compare(root):
    inventories = []
    for dest in (root / "cut_16", root / "cut_15"):
        records = defaultdict(set)
        halo = defaultdict(list)
        reductions = defaultdict(dict)
        for f in sorted(dest.glob("obs_*.log")):
            for line in f.open():
                t = line.split()
                if not t:
                    continue
                if t[0] in ("optical", "face", "dt"):
                    n = {"optical": 3, "face": 6, "dt": 2}[t[0]]
                elif t[:2] == ["column", "head"] or t[:2] == ["PE", "global"]:
                    n = 3
                elif t[:2] == ["column", "rate"]:
                    n = 4
                elif t[:2] == ["source", "cell"]:
                    n = 6
                elif t[0] == "cell":
                    n = 7 if t[1] == "pre" else 6
                elif t[0] == "halo":
                    halo[tuple(t[:5])].append((t[5] == "1", tuple(t[7:])))
                    continue
                elif t[:2] in (["reduce", "local"], ["reduce", "global"]):
                    reductions[t[2]].setdefault(t[1], []).append(tuple(t[3:]))
                    continue
                else:
                    continue
                records[tuple(t[:n])].add(tuple(t[n:]))
        assert halo and reductions
        for key, copies in halo.items():
            owner = [words for owned, words in copies if owned]
            assert len(owner) == 1 and all(words == owner[0] for _, words in copies), (dest.name, key)
            records[key].add(owner[0])
        for step, groups in reductions.items():
            global_ = set(groups["global"])
            assert len(global_) == 1
            maxima = tuple(max(bin_words, key=lambda word: struct.unpack(">d", bytes.fromhex(word))[0])
                           for bin_words in zip(*groups["local"]))
            # Ties are compared in the physical quantities; signed zero can be rank-owned.
            values = lambda words: tuple(struct.unpack(">d", bytes.fromhex(w))[0] for w in words)
            assert values(maxima) == values(next(iter(global_))), (dest.name, step, maxima, global_)
            records[("reduce", "global", step)] = global_
        assert all(len(payload) == 1 for payload in records.values())
        optical = sum(k[0] == "optical" for k in records)
        assert optical == (7870 - 7682 + 1) * 270, (dest.name, optical)
        pe = ("PE", "global", "7684")
        with gzip.open("results/S-v1a_gates/T119/shadow_1221J/pe_shadow_16.jsonl.gz", "rt") as f:
            target = next(row for line in f if (row := json.loads(line))["step"] == 7684)
        assert records[pe] == {(target["serial"], target["numerator"], target["serial_norm"])}, (dest.name, records[pe])
        inventories.append(records)

    a, b = inventories
    keys = tuple(a.keys() | b.keys())
    misses = [key for key in keys if a.get(key) != b.get(key)]
    if misses:
        def order(key):
            idx = 2 if key[0] in ("column", "source", "PE", "reduce") or key[:2] == ("cell", "pre") else 1
            return int(key[idx]), key
        key = min(misses, key=order)
        failure = dict(key=key, value16=sorted(a.get(key, ())), value15=sorted(b.get(key, ())))
        (root / "first_observer_miss.json").write_text(json.dumps(failure, indent=2))
        raise AssertionError(failure)
    counts = defaultdict(int)
    for k in keys:
        counts[k[0]] += 1
    (root / "verified_observer.json").write_text(json.dumps(counts, indent=2))
    print(json.dumps(counts), flush=True)

if __name__ == "__main__":
    compare(Path(sys.argv[1]))
