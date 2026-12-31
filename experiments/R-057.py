"""Offline fictional ledgers. Each case has its own temporary repository."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rop


def preserves(before, after):
    queue, events, blob = before
    tasks, log, current = after
    return tasks[:len(queue)] == queue and log.startswith(events) and current == blob


def trial(root, name):
    env = dict(PATH=os.environ["PATH"], HOME=str(root), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="",
               GIT_AUTHOR_NAME="RoP Worker", GIT_COMMITTER_NAME="RoP Worker",
               GIT_AUTHOR_EMAIL="worker@rop.invalid", GIT_COMMITTER_EMAIL="worker@rop.invalid")

    def git(*args):
        return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null", *args],
                                       cwd=root, env=env)

    def commit(label):
        (work / "queue.json").write_bytes(json.dumps(tasks).encode())
        (work / "events.jsonl").write_bytes(b"".join(
            json.dumps(row).encode() + b"\n" for row in rows))
        (root / "policy.txt").write_bytes(policy)
        git("add", "work", "policy.txt")
        git("commit", "-qm", label)

    def snapshot():
        return (json.loads(git("show", "HEAD:work/queue.json")),
                git("show", "HEAD:work/events.jsonl"),
                git("rev-parse", "HEAD:policy.txt"))

    git("init", "-q", "--template=")
    work = root / "work"
    work.mkdir()
    tasks = [dict(id=f"R-{i:03}", task=f"toy {i}", accept="count") for i in (1, 2, 3)]
    rows = [dict(id="R-001", event=e, note=e, run="a"*16,
                 at=f"2001-01-01T00:0{i}:00+00:00")
            for i, e in enumerate(("claim", "save", "done"))]
    policy = b"fixed"
    commit("baseline")
    rop.load(root)
    before = snapshot()
    if name == "append":
        tasks.append(dict(id="R-004", task="toy 4", accept="count"))
        rows.append(dict(rows[0], id="R-002", run="b"*16, at="2001-01-01T00:03:00+00:00"))
    elif name == "delete-save":
        del rows[1]
    elif name == "replace-note":
        rows[1]["note"] = "different"
    elif name == "definition":
        tasks[1]["accept"] = "changed"
    elif name == "order":
        tasks[1], tasks[2] = tasks[2], tasks[1]
    elif name == "policy":
        policy = b"changed"
    elif name == "invalid-transition":
        rows.append(rows[-1])
    commit(name)
    git("merge-base", "--is-ancestor", "HEAD^", "HEAD")
    after = snapshot()
    try:
        rop.load(root)
        valid = True
    except ValueError:
        valid = False
    combined = valid and preserves(before, after)
    assert snapshot() == after
    if name == "replace-note":
        substituted = (before[0], after[1], before[2])
        assert valid and preserves(substituted, after)
        print("substituted event baseline passes")
    return valid, combined


if __name__ == "__main__":
    false = [0, 0]
    for case in ("append", "delete-save", "replace-note", "definition", "order",
                 "policy", "invalid-transition"):
        with tempfile.TemporaryDirectory() as tmp:
            result = trial(Path(tmp), case)
        expected = case == "append"
        print(case, "expected/load/combined", expected, *result)
        for i, passed in enumerate(result):
            false[i] += int(passed and not expected)
        assert result == (case != "invalid-transition", expected)
    print("false passes", *false)
