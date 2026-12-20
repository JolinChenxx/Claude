"""Independent exact arithmetic for the H.1 receipt audit."""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import file_digest
from math import isfinite
from struct import Struct


LIMIT = Fraction(1, 10**12)
HEADER = Struct("<4sI4sdd6IQ")
RECORD = Struct("<QddddI")
PACKET = Struct("<Iddd")
SPAN = Struct("<dd")


@dataclass(frozen=True)
class Call:
    step: int
    left: float
    right: float
    dt: float


def read_rpl2(path, rank, ranks, owned, span, unit_seconds):
    """Read one completed stream, rejecting malformed or incomplete records."""
    calls = []
    packets = {}
    with path.open("rb") as stream:
        def bytes_for(size):
            raw = stream.read(size)
            if len(raw) != size:
                raise ValueError("short RPL2 field")
            return raw

        magic, version, unit, start, stop, owner, count, radial, axial, lo, hi, _ = (
            HEADER.unpack(bytes_for(HEADER.size))
        )
        if (
            (magic, version, unit) != (b"RPL2", 2, b"ns\0\0")
            or SPAN.pack(start, stop) != SPAN.pack(*span)
            or (owner, count, radial, axial) != (rank, ranks, ranks, 1)
            or (lo, hi) != owned
            or lo > hi
        ):
            raise ValueError("invalid RPL2 header")
        while raw := stream.read(RECORD.size):
            if len(raw) != RECORD.size:
                raise ValueError("trailing RPL2 bytes or short record")
            step, a, b, dt, dt_si, packet_count = RECORD.unpack(raw)
            if packet_count > hi - lo or dt_si != dt * unit_seconds:
                raise ValueError("invalid packet count or physical timestep")
            rings = {}
            previous = lo - 1
            for _ in range(packet_count):
                ring, mass, energy, impulse = PACKET.unpack(bytes_for(PACKET.size))
                if (
                    not previous < ring < hi
                    or not all(map(isfinite, (mass, energy, impulse)))
                    or mass <= 0 or energy < 0
                ):
                    raise ValueError("invalid RPL2 packet")
                rings[ring] = (mass, energy, impulse)
                previous = ring
            packets[len(calls)] = rings
            calls.append(Call(step, a, b, dt))
    validate_partition(calls, start, stop)
    return calls, packets


def verify_sealed_lanes(directory, entries, ownership, span, unit_seconds):
    """Verify the manifest's lane bytes and independently parse each lane.

    The caller supplies the ordered ownership from the writer's actual grid.
    Entries are keyed by basename and include bytes, sha256 and, for lanes,
    records. The sidecars are checked byte-for-byte via the same manifest.
    """
    ranks = len(ownership)
    expected = {
        f"replay_{rank}.{suffix}" for rank in range(ranks) for suffix in ("bin", "inputs")
    }
    if not ranks or set(entries) != expected:
        raise ValueError("missing or unexpected sealed files")
    for name, entry in entries.items():
        path = directory / name
        with path.open("rb") as stream:
            size = stream.seek(0, 2)
            stream.seek(0)
            digest = file_digest(stream, "sha256").hexdigest()
        if size != entry["bytes"] or digest != entry["sha256"]:
            raise ValueError(f"sealed bytes differ for {name}")

    common = None
    lanes = []
    previous_end = ownership[0][0]
    for rank, owned in enumerate(ownership):
        if owned[0] != previous_end or owned[1] < owned[0]:
            raise ValueError("writer ownership is not a contiguous partition")
        previous_end = owned[1]
        name = f"replay_{rank}.bin"
        calls, packets = read_rpl2(directory / name, rank, ranks, owned, span, unit_seconds)
        if len(calls) != entries[name]["records"]:
            raise ValueError(f"sealed record count differs for {name}")
        # Packing compares the actual floating-point bits, including signed zero.
        clock = tuple(RECORD.pack(c.step, c.left, c.right, c.dt, c.dt * unit_seconds, 0)
                      for c in calls)
        if common is None:
            common = clock
        elif clock != common:
            raise ValueError(f"writer rank clocks differ for {name}")
        lanes.append((calls, packets))
    return lanes


def validate_partition(calls, start, stop):
    if not calls or not isfinite(start) or not isfinite(stop) or start >= stop:
        raise ValueError("invalid or empty partition")
    boundary = start
    next_step = calls[0].step
    for call in calls:
        if (
            call.step != next_step
            or call.left != boundary
            or not isfinite(call.dt)
            or call.dt <= 0
            or not call.left < call.right <= stop
            or call.left + call.dt != call.right
        ):
            raise ValueError(f"invalid call {call}")
        boundary = call.right
        next_step += 1
    if boundary != stop:
        raise ValueError("partition did not reach the declared stop")


def overlaps(writer, reader, start, stop):
    """Yield intersections and independently verify both exact tilings."""
    validate_partition(writer, start, stop)
    validate_partition(reader, start, stop)
    w = r = 0
    x = Fraction(start)
    while w < len(writer) and r < len(reader):
        u, v = Fraction(writer[w].left), Fraction(writer[w].right)
        a, b = Fraction(reader[r].left), Fraction(reader[r].right)
        lo, hi = max(u, a), min(v, b)
        if lo != x or hi <= lo:
            raise ValueError("intersection does not extend the tiling")
        yield w, r, lo, hi, (hi - lo) / (v - u)
        if hi == v:
            w += 1
        if hi == b:
            r += 1
        x = hi
    if w != len(writer) or r != len(reader) or x != Fraction(stop):
        raise ValueError("incomplete consumption")


def component_error(observed, expected):
    """Compare one committed component against its constituent exact shares."""
    expected = tuple(expected)
    residual = abs(Fraction(observed) - sum(expected))
    gross = sum(map(abs, expected))
    if residual > LIMIT * gross:
        raise ValueError(f"component residual {residual} exceeds limit for gross {gross}")
    return residual / gross if gross else Fraction(0)


def expected_shares(writer, reader, packets, start, stop):
    """Return contributions keyed by writer record, reader step, ring and overlap."""
    for w, r, lo, hi, weight in overlaps(writer, reader, start, stop):
        for ring, packet in packets.get(w, {}).items():
            key = (w, reader[r].step, ring, lo, hi)
            yield key, tuple(Fraction(value) * weight for value in packet)


def verify_components(expected, observed):
    """Check uniqueness and three components before summing across keys."""
    pending = dict(expected)
    maxima = [Fraction(0)] * 3
    totals = defaultdict(list)
    for key, triple in observed:
        if key not in pending or len(triple) != 3:
            raise ValueError(f"unexpected or duplicate receipt {key}")
        reference = pending.pop(key)
        for component, value in enumerate(triple):
            error = component_error(value, (reference[component],))
            maxima[component] = max(maxima[component], error)
        totals[key[:3]].append(reference)
    if pending:
        raise ValueError(f"missing {len(pending)} receipts")
    return maxima, totals


def frozen_tail_regression():
    """T117 writer record 1479, ring 11, reader step 1480 at (11, 3)."""
    u, v, lo, hi = map(float.fromhex, (
        "0x1.c9cbcb5846c6ap-26", "0x1.c9d3adc50e314p-26",
        "0x1.c9d3adc13c0bcp-26", "0x1.c9d3adc50e314p-26",
    ))
    packet = tuple(map(float.fromhex, (
        "0x1.ac947ac98a879p-69", "0x1.a55bfb3012d05p-48", "0x0.0p+0",
    )))
    key = (1479, 1480, 11, Fraction(lo), Fraction(hi))
    exact_weight = (Fraction(hi) - Fraction(lo)) / (Fraction(v) - Fraction(u))
    expected = tuple(Fraction(value) * exact_weight for value in packet)
    frozen = tuple(value - ((lo - u) / (v - u)) * value for value in packet)
    direct = tuple(((hi - lo) / (v - u)) * value for value in packet)
    if frozen[1] != 4.3239851822837771e-20:
        raise ValueError("frozen energy receipt did not reproduce bitwise")
    error = abs(Fraction(frozen[1]) - expected[1]) / abs(expected[1])
    if error <= LIMIT:
        raise ValueError("frozen counterexample did not exceed the registered limit")
    direct_errors, _ = verify_components([(key, expected)], [(key, direct)])
    return float(error), tuple(map(float, direct_errors))


if __name__ == "__main__":
    frozen_error, direct_errors = frozen_tail_regression()
    print(f"Frozen energy relative error: {frozen_error:.17g}")
    print(f"H.1 direct duration relative errors (mass, energy, impulse): {direct_errors}")
