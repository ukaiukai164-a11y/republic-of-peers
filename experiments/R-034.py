"""Finite restart traces. No storage or real work."""
BASE = (5, 3, 7)  # cap, prior spend, last epoch
# Card -> (epoch, units). A was spent, B refused, C outstanding.
CARDS = dict(A=(7, 3), B=(7, 1), C=(7, 2), D=(8, 1),
             E=(8, 2), F=(8, 3), G=(9, 1))


def valid(snapshot):
    return (type(snapshot) is tuple and len(snapshot) == 3
            and all(type(n) is int for n in snapshot)
            and 0 <= snapshot[1] <= snapshot[0] and snapshot[2] >= 0)


def run(snapshot, events, guard):
    if guard and not valid(snapshot):
        return "", 0, 0
    cap, spend, epoch = snapshot if guard else (None, 0, 0)
    enabled = not guard
    accepted = ""
    units = 0
    for event in events:
        if event == "+" and not enabled:
            epoch += 1
            enabled = True
        elif event == "-":
            enabled = False
        elif event in CARDS and enabled:
            issued, cost = CARDS[event]
            if guard and (issued != epoch or event in accepted or spend + cost > cap):
                continue
            accepted += event
            units += cost
            spend += cost
        if guard:
            assert spend == BASE[1] + units <= cap
    # Independent paper tally remembers spending even when the control forgets.
    return accepted, units, max(0, BASE[1] + units - BASE[0])


def main():
    cases = [
        ("off", BASE, "ABCD", ""),
        ("renew", BASE, "+ABCCDD", "D"),
        ("fit", BASE, "+FE", "E"),
        ("cancel", BASE, "+D-E+DEGG", "DG"),
        ("missing", None, "+D", ""),
        ("short", (5, 3), "+D", ""),
        ("overspent", (5, 6, 7), "+D", ""),
        ("negative", (5, 3, -1), "+D", ""),
        ("boolean", (5, True, 7), "+D", ""),
    ]
    for name, snapshot, events, expected in cases:
        control = run(snapshot, events, False)
        protected = run(snapshot, events, True)
        assert protected == (expected, sum(CARDS[c][1] for c in expected), 0)
        assert control[0] and control[1] > 0
        print(name, events, control, protected)
    assert run(BASE, "+ABCCDD", False) == ("ABCCDD", 10, 8)


if __name__ == "__main__":
    main()
