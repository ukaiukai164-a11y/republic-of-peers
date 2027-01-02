"""Synthetic only. No live IDs for comments, no transport or persistence."""
ISSUE = 7427413105
BODY = "85887cf9b8f55903f323a2686c846f742d9e14ee97190c17a5c5a9bf61fddbeb"
LINK = "https://github.com/ukaiukai164-a11y/republic-of-peers/issues/5"
NEXT = {None: {"received"}, "received": {"held", "accepted", "declined", "withdrawn"},
        "held": {"accepted", "declined", "corrected", "withdrawn"},
        "accepted": {"challenged", "withdrawn"}, "declined": {"challenged", "withdrawn"},
        "challenged": {"held", "corrected", "withdrawn"},
        "corrected": {"accepted", "declined", "withdrawn"}, "withdrawn": set()}


def append(history, row):
    if row in history:
        return history
    previous = history[-1]["status"] if history else None
    if (row.keys() != EXAMPLE.keys() or row["seq"] != len(history)+1
            or row["status"] not in NEXT[previous]
            or any(row[k] != EXAMPLE[k] for k in
                   ("schema", "issue", "body", "link", "comment", "revision"))
            or not all(type(row[k]) is str and 0 < len(row[k].strip()) <= 100
                       for k in ("utc", "why", "next"))):
        raise ValueError("HOLD")
    return history + (row.copy(),)


EXAMPLE = dict(schema="synthetic-v1", issue=ISSUE, body=BODY, link=LINK,
               comment="fiction-A", revision="fixture-1", seq=1,
               utc="2000-01-01T00:00:00Z", status="received",
               why="Paper example supplied", next="Check independence")

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    rows = append((), EXAMPLE)
    assert append(rows, EXAMPLE) == rows
    for change in [dict(seq=3), dict(status="received"), dict(revision="other"),
                   dict(body="changed"), dict(link="other"), dict(comment="other"),
                   dict(why=""), dict(next=""), dict(author="extra")]:
        try:
            append(rows, {**EXAMPLE, "seq": 2, "status": "held", **change})
        except ValueError:
            continue
        raise AssertionError
    for status, why, step in [
        ("declined", "Same mutable source", "Explain dependence"),
        ("challenged", "Separate paper copy claimed", "Recheck"),
        ("corrected", "Independent copy confirmed in fixture", "Reassess"),
        ("accepted", "Can expose mismatch", "Consider example"),
        ("withdrawn", "Fictional withdrawal", "Stop reliance and reassess")]:
        rows = append(rows, dict(EXAMPLE, seq=len(rows)+1, status=status, why=why, next=step))
    assert len(rows) == 6 and not NEXT[rows[-1]["status"]]
    print("Synthetic only: 6 states, 1 duplicate ignored, 9 holds")
