"""Offline visibility exercise. No input, storage or external services."""
import sys

# Fields are label, quantity, round and desk. Expected sets are hand-written.
CASES = (
    ("open", "LQRD", ("LQRD", "LQRD", "LQRD")),
    ("selective", "LR", ("LR", "LQR", "LRD")),
    ("round", "R", ("R", "LQR", "RD")),
    ("refuse", None, ()),
)


def views(public):
    if public is None:
        return ()
    card = dict(L="Kite", Q=7, R=2, D="Blue")
    return tuple({k: v for k, v in card.items() if k in public or k in prior}
                 for prior in ("", "LQ", "RD"))


def counts(keys):
    return f"{len(keys)}/{4 - len(keys)}"


def main():
    if sys.argv[1:] == ["--refuse"]:
        return int(bool(views(None)))
    if sys.argv[1:]:
        return 2
    false_private = differences = 0
    for case, public, expected in CASES:
        actual = views(public)
        if len(actual) != len(expected):
            return 1
        if not actual:
            print(case, "records=0")
        for role, want, got in zip(("reader", "counterparty", "operator"),
                                   expected, actual):
            false_private += len(set(want) - got.keys())
            differences += len(set(want) ^ got.keys())
            print(case, role, counts(want), counts(got), "".join(got))
    print("false_private", false_private, "field_errors", differences)
    return int(differences != 0)


if __name__ == "__main__":
    sys.exit(main())
