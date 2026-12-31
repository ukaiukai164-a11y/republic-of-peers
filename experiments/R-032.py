"""Serial paper cards. Only integer counters change."""
CAP = 5
OFFER, STEP, END, CANCEL, REFUSE = range(5)
UNIT = (STEP, 1)


def card(estimate, steps):
    return ((OFFER, estimate),) + (UNIT,) * steps + ((END,),)


def replay(events, guarded):
    spent = unused = accepted = reserved = 0
    late_units = late_cards = 0
    active = cancelled = False
    for kind, *args in events:
        valid = len(args) == 1 and type(args[0]) is int and args[0] >= 0
        if kind == OFFER:
            assert not active
            if not cancelled and valid and args[0] <= CAP - spent:
                active = True
                reserved = args[0]
                accepted += 1
                late_cards += int(cancelled)
        elif kind == STEP and active:
            if not valid or args[0] != 1 or (guarded and spent >= CAP):
                active = False
            else:
                spent += 1
                reserved = max(0, reserved - 1)
                late_units += int(cancelled)
        elif kind == CANCEL:
            cancelled = True
            if guarded:
                active = False
        elif kind == END:
            active = False
        elif kind == REFUSE:
            assert not active
        if not active:
            unused += reserved
            reserved = 0
        if guarded:
            assert spent <= CAP and late_units == late_cards == 0
    assert not active and not reserved
    return accepted, spent, max(0, spent - CAP), unused, late_units, late_cards


# Expected columns: accepted, charged, excess, released, late units, late cards.
ZERO = (0,) * 6
FIT = (2, 5, 0, 0, 0, 0)
CASES = (
    ("under", card(2, 2) + card(2, 5), (2, 7, 2, 0, 0, 0), FIT),
    ("over", card(5, 2) + card(3, 3), (2, 5, 0, 3, 0, 0), (2, 5, 0, 3, 0, 0)),
    ("exact", card(2, 2) + card(3, 3), FIT, FIT),
    ("cancel", ((OFFER, 4), UNIT, UNIT, (CANCEL,), UNIT, UNIT, (END,))
     + card(1, 1), (1, 4, 0, 0, 2, 0), (1, 2, 0, 2, 0, 0)),
    ("missing", ((OFFER,), UNIT, (END,)), ZERO, ZERO),
    ("negative", card(-1, 1), ZERO, ZERO),
    ("refuse", ((REFUSE, 2), UNIT, (END,)), ZERO, ZERO),
    ("too large", card(6, 1), ZERO, ZERO),
)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization.")
    for label, events, control, guarded in CASES:
        results = replay(events, False), replay(events, True)
        assert results == (control, guarded), (label, results)
        print(label, *results)
    for bad in ((STEP,), (STEP, -1)):
        for guard in (False, True):
            assert replay(((OFFER, 2), bad, UNIT, (END,)), guard) == (1, 0, 0, 2, 0, 0)
