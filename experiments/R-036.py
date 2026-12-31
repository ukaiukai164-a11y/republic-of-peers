"""Alternative release histories for fictional receipts only."""
import sys

# First period, category, units, permission
ROWS = ((1, "ink", 2, True), (1, "ink", 5, True),
        (1, "wood", 8, True), (1, "wood", 90, False),
        (2, "ink", 4, True), (2, "ink", 99, False))
PLANS = {
    "updates": ((1, "ink"), (2, "ink")),
    "complement": ((1, "wood"), (1, "ink"), (1, "all")),
    "fixed": ((1, "wood"), (1, "ink")),
}


def release(rows, plan):
    output = []
    for period, group in plan:
        amounts = [n for t, c, n, ok in rows
                   if ok is True and t <= period and group in (c, "all")]
        if len(amounts) >= 2:
            output.append((f"{group}@{period}", len(amounts), sum(amounts)))
    return output


def difference(pair):
    first, second = pair
    assert second[1] == first[1] + 1 and first[1] >= 2
    return second[2] - first[2]


def main(refuse):
    rows = [(t, c, n, False) for t, c, n, _ in ROWS] if refuse else ROWS
    results = {}
    for name, plan in PLANS.items():
        out = release(rows, plan)
        assert out == release([r for r in rows if r[3] is True], plan)
        if refuse:
            assert not out
            continue
        results[name] = out
        print(name, len(out), sum(map(len, out)))
        for row in out:
            print(*row)
    if not refuse:
        assert results["fixed"] == [("ink@1", 2, 7)]
        assert results["complement"] == results["fixed"] + [("all@1", 3, 15)]
        assert results["updates"] == results["fixed"] + [("ink@2", 3, 11)]
        assert difference(results["updates"]) == 4
        assert difference(results["complement"]) == 8


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--refuse-all"]):
        raise SystemExit(2)
    main(bool(sys.argv[1:]))
