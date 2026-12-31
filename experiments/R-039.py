"""Offline toy resolution. All text and role flags are invented."""
from hashlib import sha256
from io import BytesIO
import json


def digest(data):
    return sha256(data).hexdigest()


def encode(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":")).encode()


NOTE = b"Four tiles are mounted."
A = b"Three tiles are mounted."
B = b"Two tiles are mounted."
OBJECTION = b"Exclude the spare."
MINORITY = b"Prefer two until the loose tile is secured."
DECISION = dict(original=digest(NOTE), candidates=sorted(map(digest, (A, B))),
                selected=digest(A), reason="Three tiles are attached, one is loose.",
                objection=digest(OBJECTION), minority=digest(MINORITY))
PIN = digest(encode(DECISION))
FLAGS = ((True, PIN), (True, PIN))


def record(stream, permitted):
    if permitted is True:
        stream.write(encode(DECISION))


def read(original=NOTE, pair=(A, B), decisions=(DECISION,), flags=FLAGS,
         objection=OBJECTION, minority=MINORITY):
    if len(decisions) != 1 or len(pair) != 2 or len(flags) != 2:
        return None
    decision = decisions[0]
    if not all(type(x) is bytes and x for x in (original, *pair, objection, minority)):
        return None
    versions = {digest(x): x for x in pair}
    if (len(versions) != 2 or decision.get("original") != digest(original)
            or decision.get("candidates") != sorted(versions)
            or decision.get("selected") not in versions
            or decision.get("objection") != digest(objection)
            or decision.get("minority") != digest(minority)
            or not decision.get("reason", "").strip()
            or digest(encode(decision)) != PIN
            or any(ok is not True or pin != PIN for ok, pin in flags)):
        return None
    return versions[decision["selected"]], decision["reason"], original, versions, objection, minority


def main():
    log = BytesIO()
    record(log, False)
    assert log.getvalue() == b""
    print("refusal bytes", len(log.getvalue()))
    record(log, True)
    assert digest(log.getvalue()) == PIN
    print("resolution", PIN)
    print(log.getvalue().decode())
    answers = []
    for order in ((A, B), (B, A)):
        view = read(pair=order, decisions=(json.loads(log.getvalue()),))
        assert view == (A, DECISION["reason"], NOTE, {digest(A): A, digest(B): B},
                        OBJECTION, MINORITY)
        answers.append((order[0], order[-1], view[0]))
        print("first, last, resolved", *answers[-1])
    assert answers == [(A, B, A), (B, A, A)]
    other = dict(DECISION, selected=digest(B))
    cases = {
        "absent": dict(decisions=()),
        "split": dict(flags=((True, PIN), (False, PIN))),
        "other approval": dict(flags=((True, PIN), (True, digest(encode(other))))),
        "changed original": dict(original=NOTE + b" "),
        "changed alternative": dict(pair=(A, B + b" ")),
        "missing correction": dict(pair=(A,)),
        "missing target": dict(decisions=(dict(DECISION, original=None),)),
        "unknown choice": dict(decisions=(dict(DECISION, selected=digest(NOTE)),)),
        "duplicate": dict(decisions=(DECISION, DECISION)),
        "conflict": dict(decisions=(DECISION, other)),
        "altered reason": dict(decisions=(dict(DECISION, reason="Different"),)),
        "lost dissent": dict(minority=None),
    }
    for label, args in cases.items():
        assert read(**args) is None
        print(label, "hold")


if __name__ == "__main__":
    main()
