"""Local full-history cross-check using a trusted complete checkout."""
import datetime
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path[:0] = [str(here), str(root / "tools")]
import guard
import rop


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args],
                                   cwd=root, timeout=3)


def check(ok):
    if not ok:
        raise ValueError("mismatch")


def main():
    guard.replay()
    data = (here / "witness.json").read_bytes()
    check(hashlib.sha256(data).hexdigest() == guard.PIN)
    rows = json.loads(data)
    prior = rows[0]["parent"]
    prefix = git("show", prior + ":" + guard.LOG)
    queue = git("show", prior + ":work/queue.json")
    for item, expected in zip(rows, ["busy", "available", "busy", "idle"]):
        commit, row = item["commit"], item["row"]
        check(item["parent"] == prior == git("log", "-1", "--format=%P", commit).decode().strip())
        check(git("diff", "--name-only", prior, commit).decode().splitlines() == item["paths"])
        check(git("show", commit + ":work/queue.json") == queue)
        log = git("show", commit + ":" + guard.LOG)
        check(log == prefix + json.dumps(row, separators=(",", ":")).encode() + b"\n")
        check(hashlib.sha256(log).hexdigest() == item["sha256"])
        board = rop.Board(json.loads(queue))
        for line in log.splitlines():
            board.apply(json.loads(line, object_pairs_hook=guard.unique))
        check(len(board.log) == item["count"])
        pick = board.pick(datetime.datetime.fromisoformat(row["at"]))
        check(pick["state"] == expected)
        if expected == "busy":
            check(board.active[:2] == ("R-226", row["run"]))
        else:
            check(board.active is None)
            check(board.tasks["R-226"]["status"] == ("hold" if expected == "idle" else "ready"))
        print(item["count"], expected)
        prior, prefix = commit, log
    first, actual = rows[:2]
    intended = dict(actual["row"], event="save")
    check(guard.matches(first, dict(actual, row=intended), first["commit"],
                        intended, [guard.LOG], "busy"))
    sample = dict(actual, row=intended)
    def accepts(candidate, state="busy"):
        return guard.matches(first, candidate, first["commit"], intended, [guard.LOG], state)
    negatives = [actual, dict(sample, parent="0"*40), dict(sample, count=491),
                 dict(sample, count=493), dict(sample, paths=[]),
                 dict(sample, paths=[guard.LOG, "extra"])]
    for key in ("at", "id", "event", "run", "note"):
        negatives.append(dict(sample, row=dict(intended, **{key: "changed"})))
    for case in negatives:
        check(not accepts(case))
    check(not accepts(sample, "held"))
    print("12 projection mismatches rejected")
    for age, values, expected in [(119, [16], True), (120, [16], False),
                                  (-1, [16], False), (0, [90, 15], False),
                                  (0, [], False), (0, [True], False)]:
        raw = json.dumps(dict(observedAt=1000, remaining=values)).encode()
        check(guard.fresh(io.BytesIO(raw), lambda: 1000 + age) is expected)
    print("Synthetic projection and six freshness cases passed")


if __name__ == "__main__":
    main()
