"""Independent exact arithmetic for the H.1 receipt audit."""

import csv
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import file_digest, sha256
from math import isfinite
from struct import Struct


LIMIT = Fraction(1, 10**12)
HEADER = Struct("<4sI4sdd6IQ")
RECORD = Struct("<QddddI")
PACKET = Struct("<Iddd")
SPAN = Struct("<dd")
FINGERPRINT = Struct("<Q")
SEAL_HEADER = Struct("<4sI4sIdd")
SEAL_ENTRY = Struct("<4Q32s32s")
FINGERPRINT = Struct("<Q")
SEAL_HEADER = Struct("<4sI4sIdd")
SEAL_ENTRY = Struct("<4Q32s32s")


@dataclass(frozen=True)
class Call:
    step: int
    left: float
    right: float
    dt: float


def verify_reader_checkpoint(writer, boundary, record, point):
    """Check the saved position against an independently validated partition."""
    if not writer or not writer[0].left <= boundary <= writer[-1].right:
        raise ValueError("checkpoint boundary outside the writer span")
    expected_record = bisect_right([call.right for call in writer], boundary)
    if record != expected_record or Struct("<d").pack(point) != Struct("<d").pack(boundary):
        raise ValueError("checkpoint cursor differs from the sealed writer partition")


def read_rpl2(path, rank, ranks, owned, span, unit_seconds, fingerprint):
    """Read one completed stream, rejecting malformed or incomplete records."""
    calls = []
    packets = {}
    with path.open("rb") as stream:
        def bytes_for(size):
            raw = stream.read(size)
            if len(raw) != size:
                raise ValueError("short RPL2 field")
            return raw

        magic, version, unit, start, stop, owner, count, radial, axial, lo, hi, stored = (
            HEADER.unpack(bytes_for(HEADER.size))
        )
        if (
            (magic, version, unit) != (b"RPL2", 2, b"ns\0\0")
            or SPAN.pack(start, stop) != SPAN.pack(*span)
            or (owner, count, radial, axial) != (rank, ranks, ranks, 1)
            or (lo, hi) != owned
            or lo > hi
            or stored != fingerprint
            or stored != fingerprint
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
        metadata = (directory / f"replay_{rank}.inputs").read_bytes()
        if len(metadata) != FINGERPRINT.size:
            raise ValueError(f"invalid input sidecar size for {name}")
        fingerprint, = FINGERPRINT.unpack(metadata)
        calls, packets = read_rpl2(
            directory / name, rank, ranks, owned, span, unit_seconds, fingerprint
        )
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


def audit_real(value):
    """Read a round-tripping decimal or the exact hex of an offline fixture."""
    if value.lstrip("+-").lower().startswith("0x"):
        return float.fromhex(value)
    return float(value)


def read_receipt_audit(path, owned, unit_seconds):
    """Read only fully committed source and hydro transactions."""
    calls, shares, receipts = [], [], []
    active = None
    with path.open(newline="") as stream:
        for tag, *fields in csv.reader(stream):
            step = int(fields[0])
            if tag == "call":
                if active is not None:
                    raise ValueError("overlapping source transactions")
                _, a, b, dt, time_si, dt_si, cursor, point, count = fields
                a, b, dt, time_si, dt_si, point = map(
                    audit_real, (a, b, dt, time_si, dt_si, point)
                )
                if (
                    not all(map(isfinite, (a, b, dt, time_si, dt_si, point)))
                    or dt_si <= 0
                    or SPAN.pack(time_si, dt_si) != SPAN.pack(a * unit_seconds, dt * unit_seconds)
                    or int(cursor) < 0
                    or int(count) < 0
                ):
                    raise ValueError("physical source clock mismatch")
                active = (Call(step, a, b, dt), int(cursor), point, int(count))
                pending_shares, pending_receipts = [], {}
                source_committed = False
                continue
            if active is None or step != active[0].step:
                raise ValueError("unexpected audit step")
            if tag == "share" and not source_committed:
                _, index, ring, destination, lo, hi, *triple = fields
                ring, destination = int(ring), int(destination)
                amounts = tuple(map(audit_real, triple))
                if (
                    len(amounts) != 3
                    or not all(map(isfinite, amounts))
                    or not owned[0] <= ring < owned[1]
                    or destination < 0
                    or int(index) < 0
                ):
                    raise ValueError("invalid overlap receipt")
                key = (int(index), step, ring, Fraction(audit_real(lo)),
                       Fraction(audit_real(hi)))
                pending_shares.append((key, destination, amounts))
            elif tag == "receipt" and not source_committed:
                _, ring, destination, volume, *values = fields
                ring, destination = int(ring), int(destination)
                if ring in pending_receipts or not owned[0] <= ring < owned[1]:
                    raise ValueError("duplicate or out-of-range receipt")
                volume = Fraction(audit_real(volume))
                density = tuple(Fraction(audit_real(value)) for value in values)
                if (
                    len(density) != 3
                    or destination < -1
                    or (destination == -1 and (volume or any(density)))
                    or (destination >= 0 and volume <= 0)
                ):
                    raise ValueError("invalid zero or active destination receipt")
                pending_receipts[ring] = (destination, tuple(value * volume for value in density))
            elif tag == "source_commit" and not source_committed and len(fields) == 1:
                if len(pending_shares) != active[3] or len(pending_receipts) != owned[1] - owned[0]:
                    raise ValueError("incomplete source receipt inventory")
                source_committed = True
            elif tag == "hydro_commit" and source_committed:
                _, advanced, final = fields
                if audit_real(advanced) != active[0].right or final not in ("0", "1"):
                    raise ValueError("inconsistent hydro commit")
                calls.append((*active, final == "1"))
                shares.extend(pending_shares)
                receipts.append(pending_receipts)
                active = None
            else:
                raise ValueError(f"unexpected audit row {tag}")
    if active is not None or not calls or not calls[-1][-1] or any(c[-1] for c in calls[:-1]):
        raise ValueError("missing terminal hydro commit")
    return calls, shares, receipts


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


def reconcile_reader(writer, packets, audit, span, destination_for):
    """Compare committed deliveries against exact overlap weights.

    The caller derives destination_for(step, ring) from the committed reader
    geometry and validates redirection windows against the writer mask history.
    """
    calls, shares, receipts = audit
    readers = [entry[0] for entry in calls]
    expected = list(expected_shares(writer, readers, packets, *span))
    observed = []
    for key, destination, triple in shares:
        if destination != destination_for(key[1], key[2]):
            raise ValueError(f"wrong replay destination for {key}")
        observed.append((key, triple))
    maxima, _ = verify_components(expected, observed)
    group = defaultdict(list)
    recovered = defaultdict(list)
    original = defaultdict(list)
    for key, triple in expected:
        record, step, ring, *_ = key
        group[step, ring].append(triple)
        original[record, ring].append(triple)
    for key, triple in observed:
        recovered[key[0], key[2]].append(triple)
    for (record, ring), triples in recovered.items():
        for q in range(3):
            component_error(
                sum(Fraction(triple[q]) for triple in triples),
                (part[q] for part in original[record, ring]),
            )
    consumed = 0
    for (call, cursor, point, _, _), totals in zip(calls, receipts, strict=True):
        while consumed < len(writer) and writer[consumed].right <= call.right:
            consumed += 1
        if point != call.right or cursor != consumed:
            raise ValueError(f"wrong replay cursor at step {call.step}")
        for ring, (destination, triple) in totals.items():
            terms = group.pop((call.step, ring), ())
            if terms and destination != destination_for(call.step, ring):
                raise ValueError(f"wrong committed destination at step {call.step}, ring {ring}")
            for q in range(3):
                component_error(triple[q], (term[q] for term in terms))
    if group or consumed != len(writer):
        raise ValueError("omitted committed receipts or unconsumed records")
    return maxima


def write_verified_seal(directory, ownership, span, unit_seconds):
    """Seal a completed writer only after independently reconciling receipts."""
    if not ownership:
        raise ValueError("writer ownership cannot be empty")
    entries = {}
    audits = []
    for rank, owned in enumerate(ownership):
        calls, shares, receipts = read_receipt_audit(
            directory / f"replay_receipts_{rank}.csv", owned, unit_seconds
        )
        if shares:
            raise ValueError("writer audit contains reader shares")
        audits.append((calls, receipts))
        for suffix in ("bin", "inputs"):
            name = f"replay_{rank}.{suffix}"
            with (directory / name).open("rb") as stream:
                size = stream.seek(0, 2)
                stream.seek(0)
                digest = file_digest(stream, "sha256").hexdigest()
            entries[name] = {"bytes": size, "sha256": digest, "records": len(calls)}
    lanes = verify_sealed_lanes(directory, entries, ownership, span, unit_seconds)
    encoded = [SEAL_HEADER.pack(b"RPS2", 2, b"ns\0\0", len(lanes), *span)]
    for rank, ((calls, packets), (audited, receipts)) in enumerate(zip(lanes, audits)):
        for index, (call, audit, rings) in enumerate(zip(calls, audited, receipts)):
            measured, cursor, point, _, _ = audit
            def clock(item):
                return RECORD.pack(item.step, item.left, item.right, item.dt, 0., 0)
            if (clock(measured) != clock(call) or cursor != index + 1
                    or SPAN.pack(point, point) != SPAN.pack(call.right, call.right)):
                raise ValueError(f"writer audit clock or cursor mismatch on rank {rank}")
            for ring, (destination, triple) in rings.items():
                expected = packets[index].get(ring, (0., 0., 0.))
                if expected[0] and destination < 0:
                    raise ValueError(f"active writer packet missing destination on rank {rank}")
                for value, amount in zip(triple, expected):
                    component_error(value, (Fraction(amount),))
        lane, sidecar = (entries[f"replay_{rank}.{ext}"] for ext in ("bin", "inputs"))
        encoded.append(SEAL_ENTRY.pack(
            calls[0].step, len(calls), lane["bytes"], sidecar["bytes"],
            bytes.fromhex(lane["sha256"]), bytes.fromhex(sidecar["sha256"]),
        ))
    payload = b"".join(encoded)
    with (directory / "replay.seal").open("xb") as stream:
        stream.write(payload)
    return sha256(payload).hexdigest(), entries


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
