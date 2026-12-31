"""A fictional card, in memory only. No service or user inputs."""
import sys

# Action, recipient, requested fields, expected delivery, expected knowledge
# (reader, counterparty, operator). Initial knowledge follows R-063.
START = ("", "LQ", "RD")
FIRST = ("", "LQR", "RD")
LAST = ("", "LQR", "LRD")
TRACE = (
    ("ask", "reader", "Q", "", START),
    ("refuse", "", "", "", START),
    ("ask", "peer", "R", "", START),
    ("allow", "peer", "R", "", START),
    ("ask", "peer", "R", "R", FIRST),
    ("withdraw", "", "", "", FIRST),
    ("ask", "peer", "R", "", FIRST),
    ("ask", "peer", "R", "", FIRST),
    ("renew", "desk", "L", "", FIRST),
    ("ask", "reader", "L", "", FIRST),
    ("ask", "desk", "LQ", "", FIRST),
    ("ask", "peer", "R", "", FIRST),
    ("ask", "desk", "L", "L", LAST),
    ("withdraw", "", "", "", LAST),
    ("ask", "desk", "L", "", LAST),
)


def replay(trace):
    roles = ("reader", "peer", "desk")
    known = dict(zip(roles, map(set, START)))
    grant = None
    for action, role, fields, _, _ in trace:
        scope = role, frozenset(fields)
        sent = ""
        if action in ("refuse", "withdraw"):
            grant = None
        elif action in ("allow", "renew"):
            grant = scope
        elif action == "ask" and scope == grant:
            sent = fields
            known[role].update(sent)
        snapshot = tuple("".join(k for k in "LQRD" if k in known[r]) for r in roles)
        yield sent, snapshot


def main():
    if sys.argv[1:] == ["--refuse"]:
        return int(any(sent or held != START for sent, held in replay(TRACE[:3])))
    if sys.argv[1:]:
        return 2
    rows = list(replay(TRACE))
    if len(rows) != len(TRACE):
        return 1
    unexpected = forgotten = errors = 0
    previous = START
    for i, ((action, role, fields, want, expected), (sent, held)) in enumerate(
            zip(TRACE, rows), 1):
        unexpected += len(set(sent) - set(want))
        forgotten += sum(len(set(a) - set(b)) for a, b in zip(previous, held))
        errors += (sent, held) != (want, expected)
        print(i, action, role, fields, len(sent), held)
        previous = held
    print("unexpected fields", unexpected, "false erasures", forgotten, "errors", errors)
    return int(bool(errors or unexpected or forgotten))


if __name__ == "__main__":
    sys.exit(main())
