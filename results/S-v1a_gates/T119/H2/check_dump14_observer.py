from collections import defaultdict
import gzip
from hashlib import sha256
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
        extrema = defaultdict(list)
        rkl = defaultdict(lambda: defaultdict(list))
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
                elif t[0] == "RKL":
                    rkl[tuple(t[:3])][f.name].append(tuple(t[3:]))
                    continue
                elif t[:2] in (["source", "winner"], ["hydro", "winner"], ["par", "winner"]):
                    index = {"source": 6, "hydro": 5, "par": 6}[t[0]]
                    extrema[tuple(t[:3])].append(t[index])
                    continue
                elif t[0] == "halo":
                    halo[tuple(t[:5])].append((t[5] == "1", tuple(t[7:])))
                    continue
                elif t[:2] in (["reduce", "local"], ["reduce", "global"]):
                    reductions[t[2]].setdefault(t[1], []).append(tuple(t[3:]))
                    continue
                else:
                    continue
                payload = t[n:]
                if t[0] == "face":
                    # The first two words per field are conservative scratch
                    # copies. Halo primitives and owned U have separate keys.
                    payload = t[6:9] + t[11::5] + t[12::5] + t[13::5]
                records[tuple(t[:n])].add(tuple(payload))
        assert halo and reductions and rkl and extrema
        for key, calls in rkl.items():
            sequences = {tuple(rows) for rows in calls.values()}
            assert len(sequences) == 1, (dest.name, key)
            records[key] = sequences
        for key, rates in extrema.items():
            maximum = max(rates, key=lambda word: struct.unpack(">d", bytes.fromhex(word))[0])
            records[key].add((maximum,))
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
            idx = 2 if key[0] in ("column", "source", "PE", "reduce", "RKL", "hydro", "par") or key[:2] == ("cell", "pre") else 1
            return int(key[idx]), key
        key = min(misses, key=order)
        failure = dict(key=key, value16=sorted(a.get(key, ())), value15=sorted(b.get(key, ())))
        (root / "first_observer_miss.json").write_text(json.dumps(failure, indent=2))
        raise AssertionError(failure)
    counts = defaultdict(int)
    for k in keys:
        counts[k[0]] += 1
    digest = sha256()
    for key in sorted(keys):
        digest.update(json.dumps([key, sorted(a[key])], separators=(",", ":")).encode("ascii"))
        digest.update(b"\n")
    result = dict(counts=counts, canonical_sha256=digest.hexdigest())
    (root / "verified_observer.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result), flush=True)

if __name__ == "__main__":
    compare(Path(sys.argv[1]))




