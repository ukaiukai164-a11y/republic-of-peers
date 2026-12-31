"""Offline synthetic decisions only. No meter, live input or dispatch."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from reserve import Wait, decide

T = 1000
GOOD = [40, 16]


def passes(age, windows):
    try:
        decide({"observedAt": T, "remaining": windows}, T + age)
    except Wait:
        return False
    return True


def main():
    probes = [
        ("119", 119, GOOD, True), ("120", 120, GOOD, True),
        ("121", 121, GOOD, False), ("future", -1, GOOD, False),
        ("floor", 1, [40, 15], False), ("below", 1, [14, 40], False),
        ("unknown", 1, [40, None], False), ("empty", 1, [], False),
        ("missing", 1, None, False),
    ]
    for label, age, windows, expected in probes:
        result = passes(age, windows)
        print(label, "pass" if result else "hold")
        assert result == expected

    # Observed age at preflight, age at dispatch, current evidence, expected action
    traces = [
        (1, 119, "clear", True),
        (119, 120, "clear", False),
        (119, 121, "clear", False),
        (1, 2, "stop", False),
        (1, 2, "PAUSE", False),
        (1, 2, "unknown", False),
        (1, 2, "remote-changed", False),
    ]
    errors = [0, 0, 0]
    for start, end, state, expected in traces:
        early = passes(start, GOOD)
        repeat = early and passes(end, GOOD) and state == "clear"
        strict = repeat and end < 120
        results = (early, repeat, strict)
        print(start, end, state, *map(int, results), "expected", int(expected))
        for i, allowed in enumerate(results):
            errors[i] += int(allowed and not expected)
        assert strict == expected
    print("false passes", *errors)
    assert errors == [6, 1, 0]


if __name__ == "__main__":
    main()
