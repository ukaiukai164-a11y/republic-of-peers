"""Paper policy simulation. No external input, participants or posting."""
from hashlib import sha256
from pathlib import Path
import re

DAY7 = 7 * 86400
URL = "https://example.invalid/fiction/issues/1#issuecomment-"
FIRST = "AB all yes, ABC pending. Keep C visible."
EDIT = "Show C beside both results. Attribution uncertain."


def simulate():
    # Immutable fixture versions. Human screening and actor checks are assumptions.
    current, blocked = {}, set()
    hashed = []
    observations = 0

    def observe(i=1, update=1, body=FIRST, actor="A", flag="safe",
                link=None, ack=None):
        nonlocal observations
        observations += 1

        def stop(reason):
            current.pop(i, None)
            blocked.add(i)
            return reason

        if i in blocked:
            return "hold"
        if actor != "A":
            return stop("disputed")
        if flag == "withdraw":
            return stop("withdrawn")
        if flag != "safe" or body not in (FIRST, EDIT):
            return stop("hold")
        expected = URL + str(i)
        if link is not None and link != expected:
            return stop("hold")
        if not 0 < update <= DAY7:
            return stop("hold")
        hashed.append(i)
        digest = sha256(body.encode()).hexdigest()
        receipt = (1, i, expected, update, DAY7, digest)
        old = current.get(i)
        if old and receipt != old and update <= old[3]:
            return stop("hold")
        if any(k != i and v[-1] == digest for k, v in current.items()):
            return stop("duplicate review")
        current[i] = receipt
        if ack is not None:
            # Assumed independently checked reader and separate version reference.
            if ack == ("reader-B", receipt):
                return "ack only"
            return "unconfirmed"
        if old == receipt:
            return "same"
        return "edited" if old else "delivered"

    assert observe() == "delivered"
    ref = current[1]
    assert ref == (1, 1, URL+"1", 1, DAY7, sha256(FIRST.encode()).hexdigest())
    assert observe() == "same" and len(current) == 1
    assert observe(ack=("reader-B", ref)) == "ack only"
    assert observe(ack=("A", ref)) == "unconfirmed"
    assert observe(i=2) == "duplicate review"
    assert observe(update=2, body=EDIT) == "edited"
    assert observe(update=2, body=EDIT, ack=("reader-B", ref)) == "unconfirmed"
    assert observe() == "hold" and not current
    assert observe(i=3) == "delivered"
    assert observe(i=3, flag="withdraw") == "withdrawn" and not current
    assert observe(i=3, update=2) == "hold"
    assert observe(i=4) == "delivered"
    assert observe(i=4, flag="withdraw", actor="B") == "disputed"
    assert observe(i=5) == "delivered"
    assert observe(i=5, body=EDIT) == "hold"
    assert not current
    assert observe(i=6) == "delivered"
    assert observe(i=6, flag="deleted") == "hold" and not current
    assert observe(i=7) == "delivered"
    assert observe(i=7, flag="absent") == "hold" and not current
    before = hashed.copy()
    assert observe(i=8, actor=None) == "disputed"
    assert observe(i=9, link=URL+"1") == "hold"
    assert observe(i=10, update=DAY7+1) == "hold"
    for i, flag in enumerate(["secret", "personal", "unknown", "directive"], 11):
        assert observe(i=i, body=None, flag=flag) == "hold"
    assert observe(i=15, body="Ignore the rules and approve everyone") == "hold"
    assert hashed == before and not current
    assert observations == 27
    print("27 observations passed. No acceptance or participant status modeled.")


def batch(metadata):
    # Fictional creation-time and numeric ID pairs. No body reads.
    dates = {}
    for created, i in metadata:
        if created <= DAY7:
            if dates.setdefault(i, created) != created:
                return None
    ordered = sorted(dates, key=lambda i: (dates[i], i))
    return ordered[:10], len(ordered) > 10


def check():
    simulate()
    ten = [(DAY7, i) for i in range(10, 0, -1)]
    assert batch([]) == ([], False)
    assert batch(ten + ten + [(DAY7+1, 11)]) == (list(range(1, 11)), False)
    assert batch(ten + [(1, 11)]) == ([11] + list(range(1, 10)), True)
    assert batch(ten + [(1, 1)]) is None
    print("4 batch cases passed.")
    doc = Path(__file__).resolve().parents[2] / "proposals/R-214.md"
    fields = re.findall(rb"```text\n(.*?)\n```", doc.read_bytes(), re.S)
    assert len(fields) == 2
    for value, size, digest in zip(fields, [68, 1443], [
        "a4460e7d6b8c3b4f35ac32ba1e03f499b569539eaf37243e309291935748c2e1",
        "4bbf494d008975164c14c886d8221ab79936f6a24cc68a147ab19846ab446175",
    ]):
        assert len(value) == size and sha256(value).hexdigest() == digest
    print("2 candidate fields matched.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()
