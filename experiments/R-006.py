"""Offline comparison of fictional public notes and a retained inventory."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def inventory(notes):
    return [[key, sha256(body.encode("utf-8")).hexdigest()]
            for key, body in notes]


def compare(reference, export):
    expected = json.loads(reference.read_bytes())
    actual = inventory(json.loads(export.read_bytes()))
    ids = [row[0] for row in actual]
    wanted = [row[0] for row in expected]
    if len(set(ids)) != len(ids):
        return "duplicate"
    if set(ids) != set(wanted):
        return "membership mismatch"
    if ids != wanted:
        return "order mismatch"
    return "match" if actual == expected else "body mismatch"


def trial(archive, inbox):
    # The reader saves this reviewed snapshot before receiving any export.
    proposal = ["P", "提案"]
    objection = ["D", "異議：実名の強制に反対。"]
    followup = ["R", "再審議"]
    reviewed = [proposal, objection, followup]
    retained = archive / "inventory.json"
    retained.write_bytes(json.dumps(inventory(reviewed)).encode())

    export = inbox / "notes.json"
    omitted = [proposal, followup]
    cases = [
        ("intact", reviewed, "match"),
        ("omit dissent", omitted, "membership mismatch"),
        ("repeat dissent", reviewed + [objection], "duplicate"),
        ("swap", [proposal, followup, objection], "order mismatch"),
        ("alter dissent", [proposal, ["D", "賛成。"], followup], "body mismatch"),
    ]
    for name, notes, expected in cases:
        export.write_bytes(json.dumps(notes, ensure_ascii=False).encode())
        result = compare(retained, export)
        print(name, result)
        if result != expected:
            raise AssertionError(name)

    export.write_bytes(json.dumps(omitted).encode())
    supplied = inbox / "replacement.json"
    supplied.write_bytes(json.dumps(inventory(omitted)).encode())
    pair = compare(supplied, export), compare(retained, export)
    print("same omission with supplied vs retained inventory", pair)
    if pair != ("match", "membership mismatch"):
        raise AssertionError(pair)


if __name__ == "__main__":
    with TemporaryDirectory() as archive, TemporaryDirectory() as inbox:
        trial(Path(archive), Path(inbox))
