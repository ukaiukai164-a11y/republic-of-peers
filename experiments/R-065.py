"""Fixed offline examples of permission scope. No external inputs."""
import sys
from typing import NamedTuple


class Preview(NamedTuple):
    version: int
    recipient: str
    fields: tuple
    payload: bytes


A = Preview(1, "peer", ("R",), b"R=2")
B = Preview(2, "peer", ("R",), b"R=3")
# Name, explicit grant event, request, tick, condition, expected control/exact.
TRACE = (
    ("default", None, A, 0, "clear", 0, 0),
    ("first", A, A, 1, "clear", 1, 1),
    ("duplicate", None, A, 2, "clear", 1, 0),
    ("updated", A, B, 3, "clear", 1, 0),
    ("bytes", None, A._replace(payload=B.payload), 4, "clear", 1, 0),
    ("version", None, A._replace(version=2), 5, "clear", 1, 0),
    ("other", None, A._replace(recipient="desk"), 6, "clear", 1, 0),
    ("extra", None, A._replace(fields=("R", "L"), payload=b"R=2 L=Kite"), 7, "clear", 0, 0),
    ("expiry", None, A, 8, "clear", 0, 0),
    ("withdraw", A, A, 9, "withdraw", 0, 0),
    ("after", None, A, 10, "clear", 0, 0),
    ("stop", A, A, 11, "stop", 0, 0),
    ("unknown", A, A, 12, None, 0, 0),
    ("ambiguous", A, A, 13, "mixed", 0, 0),
    ("refusal", A, A, 14, "refuse", 0, 0),
    ("renew", B, B, 15, "clear", 1, 1),
    ("repeat", None, B, 16, "clear", 1, 0),
)


def run(exact, trace):
    grant = None
    held = set()
    for name, choice, request, tick, state, _, _ in trace:
        if choice is not None:
            grant, expiry = choice, tick + 5
        if state != "clear" or (grant and tick >= expiry):
            grant = None
        sent = grant is not None and (
            request == grant if exact else request.fields == grant.fields)
        if sent:
            held.add(request)
            if exact:
                grant = None
        yield int(sent), frozenset(held)


def main():
    if sys.argv[1:] == ["--refuse"]:
        return int(any(next(run(mode, TRACE[14:15]))[0] for mode in (False, True)))
    if sys.argv[1:]:
        return 2
    for exact in (False, True):
        previous = frozenset()
        errors = extra = deliveries = 0
        results = list(run(exact, TRACE))
        if len(results) != len(TRACE):
            return 1
        for row, (got, held) in zip(TRACE, results):
            want = row[-1] if exact else row[-2]
            errors += got != want or held != (previous | ({row[2]} if got else set()))
            extra += got > row[-1]
            deliveries += got
            previous = held
            print(row[0], "expected", want, "observed", got)
        print("exact", exact, "deliveries", deliveries, "extra", extra, "errors", errors)
        if errors or (exact and (extra or previous != {A, B})):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
