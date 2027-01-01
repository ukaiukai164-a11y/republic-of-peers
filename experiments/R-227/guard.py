"""Offline R-226 evidence comparison only. No authorization or writes."""
import hashlib
import json
import sys
import time
from pathlib import Path

PIN = "1a0c046a8c28f42a480abc86a4151732f621048baae571aa7c637cde0bc714c2"
LOG = "work/events.jsonl"


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def fresh(stream, clock=time.time):
    """Caller supplies private official stdin, never a fixture in live use."""
    try:
        raw = stream.read(4097)
        if not 0 < len(raw) <= 4096:
            return False
        data = json.loads(raw, object_pairs_hook=unique)
        t, windows = data["observedAt"], data["remaining"]
        return (set(data) == {"observedAt", "remaining"} and type(t) is int
                and 0 <= clock() - t < 120 and type(windows) is list
                and len(windows) > 0 and all(type(x) in (int, float)
                                            and 15 < x <= 100 for x in windows))
    except Exception:
        return False


def matches(before, after, expected_parent, intended, paths, state):
    """Narrow projection for a single save/hold following an active claim."""
    claim = before["row"]
    if claim["event"] != "claim" or before["commit"] != expected_parent:
        return False
    row = after["row"]
    outcomes = {"save": "busy", "hold": "held", "release": "ready"}
    return (after["parent"] == expected_parent and after["paths"] == paths
            and LOG in paths and after["count"] == before["count"] + 1
            and intended["event"] in ("save", "hold") and row == intended
            and row["run"] == claim["run"] and row["id"] == claim["id"]
            and row["at"] >= claim["at"] and outcomes[row["event"]] == state)


def replay():
    with Path(__file__).with_name("witness.json").open("rb") as f:
        raw = f.read(16385)
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError
    first, released, admin, held = json.loads(raw, object_pairs_hook=unique)
    save = dict(released["row"], event="save")
    hold = held["row"]
    if matches(first, released, first["commit"], save, [LOG], "busy"):
        raise ValueError
    if released["row"]["event"] != "release":
        raise ValueError
    if not matches(admin, held, admin["commit"], hold,
                   ["reviews/R-226.md", LOG], "held"):
        raise ValueError
    print("Historical projection: save vs release REJECT, administrative hold MATCH")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--reading-stdin"]:
            if not fresh(sys.stdin.buffer):
                raise ValueError
            print("Freshness only. No operation authorized.")
        elif len(sys.argv) == 1:
            replay()
        else:
            raise ValueError
    except Exception:
        sys.exit("HOLD")
