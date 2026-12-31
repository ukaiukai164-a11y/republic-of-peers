"""Serial paper traces. All notices saw five units and epoch zero."""
from itertools import permutations

CAP = 5


def trace(order, cost, guarded):
    remaining = CAP
    epoch = 0
    refused = set()
    accepted = []
    duplicates = late = late_units = 0
    for event in order:
        before = remaining
        if event == "X":
            epoch += 1
        elif event == "R":
            refused.add("A")
        else:
            units = cost[event]
            stale = epoch != 0 or event in refused
            repeated = event in accepted
            limit = remaining if guarded else CAP
            if units <= limit and not (guarded and (stale or repeated)):
                accepted.append(event)
                remaining -= units
                duplicates += repeated
                late += stale
                late_units += units * stale
        assert remaining <= before
        assert CAP - remaining == sum(cost[c] for c in accepted)
        if guarded:
            assert remaining >= 0 and duplicates == late == late_units == 0
    return len(accepted), CAP - remaining, max(0, -remaining), duplicates, late, late_units


def main():
    print("events orders guarded accepts units excess duplicates late late_units")
    for events, a in [("AB", 3), ("AA", 2), ("AAX", 2), ("AAR", 2),
                      ("AB", 2), ("AABRX", 2)]:
        cost = {"A": a, "B": 3}
        orders = sorted(set(permutations(events)))
        for guarded in (False, True):
            rows = [trace(order, cost, guarded) for order in orders]
            print(events + str(a), len(rows), guarded, *map(sum, zip(*rows)))
    pair = {"A": 2, "B": 3}
    assert trace("AB", pair, True) == (2, 5, 0, 0, 0, 0)
    assert trace("ARXB", pair, True) == (1, 2, 0, 0, 0, 0)
    assert trace("RAB", pair, True) == (1, 3, 0, 0, 0, 0)
    assert trace("AB", dict(A=3, B=3), False)[2] == 1
    assert trace("AA", pair, False)[3] == 1
    assert trace("XA", pair, False)[4:] == (1, 2)


if __name__ == "__main__":
    main()
