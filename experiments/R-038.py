"""Offline correction exercise using fictional, public-safe text."""
from hashlib import sha256
from io import BytesIO
import json

NOTE = b"The display has four tiles.\n"
DISSENT = b"Objection: count only the mounted tiles.\n"
FIX = dict(target=sha256(NOTE).hexdigest(), current="The display has three tiles.",
           reason="The tally included a spare tile in storage.")


def append(stream, correction, approved):
    if approved is True:
        stream.seek(0, 2)
        stream.write(json.dumps(correction, sort_keys=True).encode() + b"\n")


def read(note, dissent, records):
    lines = records.splitlines()
    if not note or not dissent or len(lines) != 1:
        return {"status": "hold"}
    try:
        change = json.loads(lines[0])
    except ValueError:
        return {"status": "hold"}
    if (not isinstance(change, dict)
            or change.get("target") != sha256(note).hexdigest()
            or not all(isinstance(change.get(k), str) and change[k].strip()
                       for k in ("current", "reason"))):
        return {"status": "hold"}
    return dict(status="resolved", current=change["current"], superseded=note,
                objection=dissent, reason=change["reason"], target=change["target"])


def main():
    # Control replaces the whole entry, including the attached objection.
    entry = BytesIO(NOTE + DISSENT)
    entry.write(FIX["current"].encode())
    entry.truncate()
    assert entry.getvalue() == FIX["current"].encode()
    assert NOTE not in entry.getvalue() and DISSENT not in entry.getvalue()
    print("overwrite bytes", len(entry.getvalue()))

    log = BytesIO()
    append(log, FIX, False)
    assert log.getvalue() == b""
    print("refused bytes", len(log.getvalue()))
    append(log, FIX, True)
    record = log.getvalue()
    view = read(NOTE, DISSENT, record)
    assert view == dict(status="resolved", superseded=NOTE, objection=DISSENT, **FIX)
    print("original, objection, correction bytes", len(NOTE), len(DISSENT), len(record))
    for key, value in view.items():
        print(key, value)

    cases = [
        ("absent note", None, record),
        ("missing target", NOTE, b'{"current":"three","reason":"recount"}'),
        ("wrong version", NOTE + b" ", record),
        ("duplicate", NOTE, record * 2),
        ("conflict", NOTE, record + record.replace(b"three", b"two")),
        ("missing correction", NOTE, b""),
    ]
    for label, original, data in cases:
        result = read(original, DISSENT, data)
        assert result == {"status": "hold"}
        print(label, result["status"])


if __name__ == "__main__":
    main()
