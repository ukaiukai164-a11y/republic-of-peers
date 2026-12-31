"""Finite paper exercise. No jobs run. An empty tuple means no estimate."""
CARDS = ((2,), (3,), (-1,), (), (4,), (3,), (1,))
CAP = 5
OPT_IN, REFUSE, CANCEL = 1, 2, 3
# Events apply immediately before the card at that one-based position.
CHOICES = {1: OPT_IN, 2: REFUSE}
CASES = (
    ("automatic", {}, False, True, (1, 2, 5, 6, 7)),
    ("absent", {}, False, False, ()),
    ("opt in", {1: OPT_IN}, False, False, (1, 2)),
    ("refuse", CHOICES, False, False, (1, 6)),
    ("cancel", {**CHOICES, 3: CANCEL}, False, False, (1,)),
    ("shared", {1: OPT_IN}, True, False, ()),
)


def replay(events, shared, automatic):
    enabled = automatic
    spent = 0
    accepted = []
    # Public reading and absence carry no participation condition in this model.
    scheduler_access, notes_access, replacement_debt = 1, 1, 0
    for position, card in enumerate(CARDS, 1):
        event = events.get(position)
        if event == OPT_IN:
            enabled = True
        elif event == CANCEL:
            enabled = False
        valid = len(card) == 1 and type(card[0]) is int and card[0] >= 0
        if valid and not shared and (automatic or (
                enabled and event != REFUSE and spent + card[0] <= CAP)):
            accepted.append(position)
            spent += card[0]
        if not automatic:
            assert 0 <= spent <= CAP
            assert (scheduler_access, notes_access, replacement_debt) == (1, 1, 0)
    return tuple(accepted), spent, max(0, spent - CAP)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization.")
    print("case | positions | count | units | excess")
    for label, events, shared, automatic, expected in CASES:
        positions, spent, excess = replay(events, shared, automatic)
        assert positions == expected
        assert spent == sum(CARDS[i - 1][0] for i in expected)
        assert excess == (8 if automatic else 0)
        print(label, positions, len(positions), spent, excess, sep=" | ")
    # Keep the actual choices identical when contrasting the negative control.
    assert replay({**CHOICES, 3: CANCEL}, False, True) == ((1, 2, 5, 6, 7), 13, 8)
