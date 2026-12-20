"""Independent H.1 §4 malformed-lane and receipt rejection fixtures."""
from fractions import Fraction
import json
from math import nextafter, inf
from pathlib import Path
import sys

from check_partition_fixture import partition
from replay_exact import (
    Call, HEADER, RECORD, PACKET, overlaps, read_rpl2, reconcile_reader,
    verify_reader_checkpoint,
)


def require_rejection(name, check):
    try:
        check()
    except (ValueError, FileExistsError) as error:
        print(json.dumps(dict(test=name, rejected=True, reason=str(error))), flush=True)
    else:
        raise RuntimeError(f"{name} incorrectly accepted")


def verify_bad_lanes(raw, folder):
    offsets = []
    position = HEADER.size
    while position < len(raw):
        offsets.append(position)
        count = RECORD.unpack_from(raw, position)[-1]
        position += RECORD.size + count*PACKET.size
    if position != len(raw):
        raise ValueError("initial fixture lane is malformed")

    def change(offset, value):
        return raw[:offset] + value + raw[offset+len(value):]

    def adjust_record(index, fn):
        offset = offsets[index]
        return change(offset, RECORD.pack(*fn(list(RECORD.unpack_from(raw, offset)))))

    def updated(record, field, value):
        record[field] = value
        return record

    cases = {
        "one_ulp_gap": adjust_record(1, lambda x: updated(x, 1, nextafter(x[1], inf))),
        "one_ulp_overlap": adjust_record(1, lambda x: updated(x, 1, nextafter(x[1], 0.))),
        "early_end": raw[:offsets[-1]],
        "late_end": adjust_record(-1, lambda x: updated(x, 2, nextafter(x[2], inf))),
        "duplicate_step": adjust_record(1, lambda x: updated(x, 0, 0)),
        "stalled_step": adjust_record(1, lambda x: updated(x, 2, x[1])),
        "wrong_rank": change(28, (1).to_bytes(4, "little")),
        "wrong_unit": change(8, b"s\0\0\0"),
        "corrupt_count": adjust_record(0, lambda x: updated(x, 5, 3)),
        "misplaced_ring": change(offsets[0]+RECORD.size, (2).to_bytes(4, "little")),
        "truncated_packet": raw[:-1],
        "extra_record": raw + RECORD.pack(5, 8., 9., 1., 1e-9, 0),
        "trailing_byte": raw+b"\0",
    }
    for name, data in cases.items():
        path = folder / f"{name}.bin"
        path.write_bytes(data)
        require_rejection(name, lambda: read_rpl2(path, 0, 2, (0, 2), (0., 8.), 1e-9, 73))


def verify_bad_consumption():
    writer = [Call(0, 0., 1., 1.), Call(1, 1., 2., 1.)]
    reader = [Call(0, 0., .5, .5), Call(1, .5, 2., 1.5)]
    packets = {0: {0: (2., 4., 0.), 1: (4., 8., 0.)}, 1: {}}
    shares = [
        ((0, step, ring, Fraction(lo), Fraction(hi)), 3, tuple(v*.5 for v in values))
        for step, (lo, hi) in enumerate(((0., .5), (.5, 1.)))
        for ring, values in packets[0].items()
    ]
    calls = [(reader[0], 0, .5, 2, False), (reader[1], 2, 2., 2, True)]
    entries = {ring: (3, tuple(v*.5 for v in values)) for ring, values in packets[0].items()}
    receipts = [entries, entries]

    def verify(c, s, r, original=packets):
        return reconcile_reader(writer, original, (c, s, r), (0., 2.), lambda *_: 3)

    verify(calls, shares, receipts)
    require_rejection("skipped_partial", lambda: verify(calls, shares[2:], receipts))
    require_rejection("partial_cursor_advanced", lambda: verify(
        [(reader[0], 1, .5, 2, False), calls[1]], shares, receipts))
    for active in (False, True):
        original = packets if not active else {0: packets[0], 1: packets[0]}
        require_rejection(f"unused_whole_{'active' if active else 'empty'}_tail", lambda: verify(
            [(Call(0, 0., 1., 1.), 1, 1., 0, True)], [], [entries], original))
    swapped = [(shares[0][0], 3, shares[1][2]), (shares[1][0], 3, shares[0][2]), *shares[2:]]
    require_rejection("intra_rank_receipt_swap", lambda: verify(calls, swapped, receipts))
    wrong = [(shares[0][0], 4, shares[0][2]), *shares[1:]]
    require_rejection("wrong_destination", lambda: verify(calls, wrong, receipts))
    require_rejection("corrupted_checkpoint_cursor", lambda: verify_reader_checkpoint(writer, .5, 1, .5))


def main():
    root = Path(sys.argv[1])
    case = root / "negative"
    case.mkdir()
    raw = (root / "aligned" / "lane_AA_0_0.bin").read_bytes()
    verify_bad_lanes(raw, case)
    verify_bad_consumption()


if __name__ == "__main__":
    main()
