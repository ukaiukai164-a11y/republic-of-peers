"""Offline fictional receipts. No external input."""
from collections import Counter, defaultdict
import sys

# category, time bucket, units, explicit permission
ROWS = (
    ("ink", "am", 2, True),
    ("ink", "am", 2, True),
    ("ink", "pm", 5, True),
    ("ink", "pm", 97, False),
    ("clay", "am", 3, True),
    ("clay", "pm", 4, True),
    ("wood", "pm", 8, True),
    ("wax", "am", 99, False),
)


def views(rows):
    items = [(c, t, n) for c, t, n, allowed in rows if allowed is True]
    groups = defaultdict(list)
    for category, _, amount in items:
        groups[category].append(amount)
    totals = [(c, len(ns), sum(ns)) for c, ns in sorted(groups.items())]
    return items, totals


def metrics(rows):
    counts = Counter(rows)
    return len(rows), sum(map(len, rows)), len(counts), sum(n == 1 for n in counts.values())


def main(refuse_all):
    source = [(c, t, n, False) for c, t, n, _ in ROWS] if refuse_all else ROWS
    items, totals = views(source)
    if not items:
        assert not totals
        return
    assert (items, totals) == views(ROWS[:3] + ROWS[4:7])
    assert views([("test", "pm", 1, flag) for flag in (False, None, 1)]) == ([], [])
    assert totals == [("clay", 2, 7), ("ink", 3, 9), ("wood", 1, 8)]
    assert [n for c, _, n in items if c == "wood"] == [totals[-1][2]]
    assert metrics(items) == (6, 18, 5, 4)
    assert metrics(totals) == (3, 9, 3, 3)
    for label, rows in (("items", items), ("groups", totals)):
        print(label, *metrics(rows))
        for row in rows:
            print(*row)


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--refuse-all"]):
        raise SystemExit(2)
    main(bool(sys.argv[1:]))
