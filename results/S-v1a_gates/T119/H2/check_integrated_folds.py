from dataclasses import dataclass
from fractions import Fraction
from hashlib import file_digest
import json
from pathlib import Path
import struct
import sys

DEDICATED = {"PE-m_gas": 1, "drop_W": 1}

@dataclass(frozen=True)
class Fold:
    step: int
    stage: int
    site: str
    width: int
    lanes: int
    entries: bytes
    output: bytes

def parse(path):
    with path.open("rb") as f:
        while header := f.read(28):
            assert len(header) == 28
            step, stage, site, total, width, lanes = struct.unpack("<q5i", header)
            name = ("PE-m_gas", "drop_W", "par_W", "par_ev")[site]
            entries = f.read(9 * total * width)
            output = f.read(8 * lanes)
            assert len(entries) == 9 * total * width and len(output) == 8 * lanes
            yield Fold(step, stage, name, width, lanes, entries, output)

def oracle(record):
    lanes = [0.0] * record.lanes
    assert record.lanes == DEDICATED.get(record.site, record.width)
    for slot, (eligible, value) in enumerate(struct.iter_unpack("<Bd", record.entries)):
        if not eligible:
            assert struct.pack("<d", value) == bytes(8)
            continue
        assert eligible == 1
        lane = 0 if record.lanes == 1 else slot % record.width
        lanes[lane] = float(Fraction(lanes[lane]) + Fraction(value))
    expect = struct.pack(f"<{record.lanes}d", *lanes)
    assert expect == record.output, (record.step, record.stage, record.site, expect.hex(), record.output.hex())

def check(root):
    prior = None
    report = {}
    for dest in sorted(root.iterdir()):
        if not dest.is_dir() or not (dest / "h2_terms.bin").is_file():
            continue
        path = dest / "h2_terms.bin"
        records = list(parse(path))
        assert records
        counts = {}
        for record in records:
            oracle(record)
            counts[record.site] = counts.get(record.site, 0) + 1
        if prior is None:
            prior = records
        assert records == prior, (dest.name, "global key terms or folds differ")
        with path.open("rb") as f:
            report[dest.name] = dict(counts=counts, sha256=file_digest(f, "sha256").hexdigest())
    assert report
    return report

if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
