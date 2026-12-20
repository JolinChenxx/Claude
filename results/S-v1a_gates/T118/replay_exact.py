"""Independent exact arithmetic for the H.1 receipt audit."""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite


LIMIT = Fraction(1, 10**12)


@dataclass(frozen=True)
class Call:
    step: int
    left: float
    right: float
    dt: float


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
