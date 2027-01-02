"""Offline reader for the single R-278 edition. No network, writes or execution of data."""
from datetime import datetime, timedelta
import hashlib
import json
import sys
from pathlib import Path

EDITION = "72fdc74ce157d1cd0ce2888c78419eab045aa4d4503b150f29e7b4b733b2d453"


def require(ok):
    if not ok:
        raise ValueError


def digest(data):
    return hashlib.sha256(data).hexdigest()


def recover(pin):
    path = Path(__file__).with_name("snapshot.json")
    require(path.is_file() and not path.is_symlink())
    with path.open("rb") as stream:
        raw = stream.read(490584)
    require(pin == EDITION == digest(raw))
    doc = json.loads(raw.decode("utf-8"))
    files = {}
    for key, source in doc["sources"].items():
        files[key] = "".join(source["lines"]).encode("utf-8")
        require(digest(files[key]) == source["sha256"])

    states = {task["id"]: "ready" for task in json.loads(files["queue"])}
    events = files["events"].splitlines()
    require(len(states) == 277 and len(events) == 606)
    active = None
    previous = None
    for line in events:
        row = json.loads(line)
        key, action = row["id"], row["event"]
        now = datetime.fromisoformat(row["at"])
        require(previous is None or previous <= now)
        if active and now >= previous + timedelta(minutes=90):
            active = None
        previous = now
        who = (key, row["run"])
        if action == "claim":
            require(states[key] == "ready" and active is None)
            active = who
        elif action == "retry":
            require(states[key] == "hold")
            states[key] = "ready"
        else:
            require(active == who and action in ("save", "release", "done", "hold"))
            if action != "save":
                states[key] = "ready" if action == "release" else action
                active = None
    held = sorted(k for k, v in states.items() if v == "hold")
    require(active is None and held == ["R-226", "R-230", "R-235"])
    require(list(states.values()).count("done") == 274)
    files["board"] = (json.dumps(states, indent=2) + "\n").encode()
    pr = doc["observations"]["13"]
    stale = pr["base"] != doc["main"] or pr["parents"] != [doc["main"], pr["head"]]
    require(doc["observations"]["12"]["mergeOrPreview"] == doc["main"])
    require(stale and not pr["merged"])
    return files


if __name__ == "__main__":
    try:
        if len(sys.argv) not in (2, 3):
            raise ValueError
        result = recover(sys.argv[1])
        if len(sys.argv) == 3:
            sys.stdout.buffer.write(result[sys.argv[2]])
        else:
            print("Historical cut: 274 done, held R-226 R-230 R-235. PR12 merged.")
            print("PR13 pending, stale preview. Live status and authority unknown.")
    except (OSError, KeyError, ValueError, TypeError, RecursionError):
        sys.exit("STOP: missing, stale, mismatched or invalid input")
