"""Four fictional candidates. Payload stays in memory."""
AMOUNTS = (2, 5, 8, 4, 99)
FLAGS = (True, True, True, True, False)
FIXED = ("ink@1", (0, 1, 4))
UPDATE = ("ink@2", (0, 1, 3, 4))
TOTAL = ("all@1", (0, 1, 2, 4))
SINGLE = ("wood@1", (2,))
PRIOR = (("ink@1", frozenset({0, 1})),)


def preview(candidate, flags):
    label, indexes = candidate
    members = frozenset(i for i in indexes if flags[i] is True)
    total = sum(AMOUNTS[i] for i in members)
    return members, f"{label},{len(members)},{total}\n".encode() if members else b""


def decide(candidate, history, before, current, approved, proposed):
    original, reviewed = preview(candidate, before)
    members, fresh = preview(candidate, current)
    if not original:
        return "no permission", b""
    if original - members:
        return "revoked", b""
    if history is None:
        return "unknown history", b""
    if len(members) < 2:
        return "singleton", b""
    for label, prior in history:
        if members & prior:
            reason = "complement" if candidate[0] == "all@1" else "overlap"
            return reason, b""
    if approved is not True:
        return "not approved", b""
    if members != original or fresh != reviewed or proposed != reviewed:
        return "changed", b""
    return "allow", reviewed


def check(expected, candidate=FIXED, history=(), before=FLAGS, current=FLAGS,
          approved=True, suffix=b""):
    _, shown = preview(candidate, before)
    reason, payload = decide(candidate, history, before, current, approved, shown + suffix)
    assert reason == expected
    assert payload == (b"ink@1,2,7\n" if expected == "allow" else b"")
    print(candidate[0], reason, len(payload))


if __name__ == "__main__":
    assert preview(FIXED, FLAGS) == preview(("ink@1", (0, 1)), FLAGS)
    check("allow")
    check("overlap", UPDATE, PRIOR)
    check("complement", TOTAL, PRIOR)
    check("singleton", SINGLE)
    check("unknown history", history=None)
    check("not approved", approved=False)
    check("revoked", current=(False,) + FLAGS[1:])
    check("changed", suffix=b" ")
    check("no permission", before=(False,) * 5, current=(False,) * 5)
