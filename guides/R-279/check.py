"""Read-only offline audit of a registration, claim and delivery."""
import hashlib
import json
import sys
from pathlib import Path

BASE = "153bf23cec9b89da1e30ab2247ec8a2d8dfa9483"
REG = "2768b5a57bef232d39d3bf44fa08bd892c13e16d"
CLAIM = "9acfc26c8fb7cfeef5b77a55f4743e4c124117b2"
HEAD = "6f890eae9d7588c3a2d60383f2f334d1b7916eb8"
SNAP = "72fdc74ce157d1cd0ce2888c78419eab045aa4d4503b150f29e7b4b733b2d453"
QUEUE = "3e876d2660b57fdd0a4a8800f8689f1afa2c8356416dce1402b7929fbb3c89c2"
LOG = "a37a044687a80ed29a1fc105138e25ad2be2a46f9193bd1daea1b4dba12cc24f"
MID = "1b7046720ba0f8665bf850aa1a05faf82e3221fcacba5bcd79b14b47a19e7e4a"
FILES = {
    "README.md": "045f8bdd56e811639e34025ce641cb96a2a2a9905ef928d1f413ec07c5b7bcd1",
    "check.py": "b664e89a9157af4ba2bf51143d922831d4fd795550f92042660a71d67dd312e1",
    "snapshot.json": SNAP,
}


def need(ok):
    if not ok:
        raise ValueError


def read(path, limit, expected):
    need(path.is_file() and not path.is_symlink())
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    need(len(data) <= limit and hashlib.sha256(data).hexdigest() == expected)
    return data


def recover(target, pin):
    need(target == HEAD)
    folder = Path(__file__).resolve().parent
    source = folder.parent / "R-278"
    files = {"guides/R-278/" + name: digest for name, digest in FILES.items()}
    for name, digest in FILES.items():
        data = read(source / name, 500000, digest)
        if name == "snapshot.json":
            snap = json.loads(data)
    need(snap["workCut"] == BASE)
    steps = json.loads(read(folder / "delta.json", 10000, pin))
    need(len(steps) == 3)
    q, f = "work/queue.json", "work/events.jsonl"
    inventories = [{q: QUEUE}, {f: MID}, {f: LOG, **files}]
    ids = [BASE, REG, CLAIM, HEAD]
    for i, step in enumerate(steps):
        need(set(step) == {"parent", "commit", "files", "append"})
        need([step["parent"], step["commit"]] == ids[i:i + 2])
        need(step["files"] == inventories[i])

    original = snap["sources"]
    queue = "".join(original["queue"]["lines"]).encode()
    log = "".join(original["events"]["lines"]).encode()
    need(queue.endswith(b"\n]\n") and len(log.splitlines()) == 606)
    queue = queue[:-3] + steps[0]["append"].encode() + queue[-3:]
    need(hashlib.sha256(queue).hexdigest() == QUEUE)
    tasks = json.loads(queue)
    need(len(tasks) == 278 and tasks[-1]["id"] == "R-278")
    for i, kind in enumerate(("claim", "done"), 1):
        row = steps[i]["append"].encode()
        need(row.endswith(b"\n") and row.count(b"\n") == 1)
        event = json.loads(row)
        need(event["id"] == "R-278" and event["event"] == kind)
        need(event["run"] == "8f63345f490b20f7")
        log += row
        # The full prefix digest also fixes the exact UTC timestamp and note.
        need(hashlib.sha256(log).hexdigest() == inventories[i][f])
    return {"queue": queue, "events": log}


if __name__ == "__main__":
    try:
        need(len(sys.argv) in (3, 4))
        result = recover(*sys.argv[1:3])
        if len(sys.argv) == 4:
            sys.stdout.buffer.write(result[sys.argv[3]])
        else:
            print("MATCH R-278 historical evidence only: 278 tasks, 608 events")
    except (OSError, ValueError, KeyError, TypeError, RecursionError, AttributeError):
        sys.exit("HOLD: no verified output")
