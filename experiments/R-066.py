"""Finite offline restart examples. Lowercase words are fictional events."""
import sys

# Token label, version, recipient, preview bytes.
A = ("A", 1, "peer", b"R=2")
B = ("B", 2, "peer", b"R=3")
REQUEST = {"send": A, "lost": A, "miss": A, "crash": A, "new": B,
           "other": ("A", 1, "desk", b"R=2"),
           "edited": ("A", 1, "peer", b"R=3"),
           "version": ("A", 2, "peer", b"R=2")}

# Expected recipient copies in order for weak and guarded runs.
CASES = (
    ("normal", "send send", "A", "A"),
    ("stale", "send restart send", "AA", "A"),
    ("lost-received", "lost restart send", "AA", "A"),
    ("lost-absent", "miss restart send", "A", ""),
    ("interrupted", "crash restart send", "A", ""),
    ("revoked", "withdraw restart send", "A", ""),
    ("missing", "missing restart send", "A", ""),
    ("expired", "restart expire send", "", ""),
    ("stopped", "restart stop send", "", ""),
    ("refused", "restart refuse send", "", ""),
    ("scope", "other edited version new", "", ""),
    ("fresh", "send restart grant send new new", "AB", "AB"),
)


def run(events, guarded):
    snapshot = local = evidence = A
    copies = []
    attempts = []
    for event in events.split():
        if event == "restart":
            local = snapshot
            if guarded and local != evidence:
                local = None
        elif event == "grant":
            local = evidence = B
        elif event in ("withdraw", "expire", "stop", "refuse", "missing"):
            local = None
            evidence = None if event == "missing" else event
        elif event in REQUEST:
            request = REQUEST[event]
            if local != request or (guarded and evidence != request):
                continue
            # Consume before delivery. Restart cannot change independent evidence.
            local = None
            evidence = "spent"
            if event == "crash":
                continue
            attempts.append(request)
            if event != "miss":
                copies.append(request)
            # With a lost reply the sender sees neither recipient outcome.
        else:
            raise ValueError("unknown event")
    return attempts, copies


def main():
    if sys.argv[1:] == ["--refuse"]:
        return int(any(run("refuse send", mode)[0] for mode in (False, True)))
    if sys.argv[1:]:
        return 2
    for guarded in (False, True):
        duplicates = unauthorized = errors = 0
        for name, events, weak, exact in CASES:
            attempts, copies = run(events, guarded)
            actual = "".join(card[0] for card in copies)
            want = exact if guarded else weak
            duplicates += len(copies) - len(set(copies))
            unauthorized += sum(card != allowed for card, allowed in
                                zip(actual, exact.ljust(len(actual))))
            errors += actual != want
            if guarded:
                expected_attempts = "A" if name == "lost-absent" else exact
                errors += "".join(card[0] for card in attempts) != expected_attempts
            print(name, "expected/observed", f"{len(want)}/{len(actual)}")
        print("guarded", guarded, "duplicates", duplicates,
              "unauthorized", unauthorized, "errors", errors)
        if errors or (guarded and (duplicates or unauthorized)):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
