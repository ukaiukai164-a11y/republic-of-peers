"""Offline synthetic Git objects only. No checkout or ref updates."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from rop import Board


def experiment(root):
    env = dict(PATH=os.environ["PATH"], HOME=root, GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="",
               GIT_AUTHOR_NAME="RoP Worker", GIT_COMMITTER_NAME="RoP Worker",
               GIT_AUTHOR_EMAIL="worker@rop.invalid", GIT_COMMITTER_EMAIL="worker@rop.invalid")

    def git(*args, data=b""):
        return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null", *args],
                                       cwd=root, env=env, input=data)

    git("init", "--bare", "--template=", "-q")
    tasks = [dict(id=f"R-{i:03}", task="toy", accept="read") for i in (1, 2)]
    rows = [dict(id="R-001", event=e, note=e, run="a"*16,
                 at=f"2001-01-01T00:0{i}:00+00:00")
            for i, e in enumerate(("claim", "save", "done"))]

    def commit(label, *parents, queue=tasks, events=rows, policy=b"fixed", mode="100644"):
        entries = []
        for path, content, bits in [
            ("queue", json.dumps(queue).encode(), "100644"),
            ("events", b"".join(json.dumps(r).encode()+b"\n" for r in events), "100644"),
            ("policy", policy, mode),
        ]:
            oid = git("hash-object", "-w", "--stdin", data=content).decode().strip()
            entries.append(f"{bits} blob {oid}\t{path}\n")
        tree = git("mktree", data="".join(entries).encode()).strip()
        links = [arg for p in parents for arg in ("-p", p)]
        return git("commit-tree", tree, *links, "-m", label).decode().strip()

    base = commit("trust")

    def snapshot(ref):
        q = json.loads(git("show", ref + ":queue"))
        log = git("show", ref + ":events")
        protected = git("ls-tree", ref, "--", "policy")
        if not protected.startswith((b"100644 blob ", b"100755 blob ")):
            raise ValueError("expected regular file")
        board = Board(q)
        for line in log.splitlines():
            board.apply(json.loads(line))
        return q, log, protected

    trusted = snapshot(base)

    def check(head, sequential):
        try:
            chain = []
            cursor = head
            while cursor != base:
                parents = git("show", "-s", "--format=%P", cursor).decode().split()
                if len(parents) != 1:
                    return False
                chain.append(cursor)
                cursor = parents[0]
            old, prefix, pin = trusted
            for ref in reversed(chain) if sequential else [head]:
                q, log, protected = snapshot(ref)
                if q[:len(old)] != old or not log.startswith(prefix) or protected != pin:
                    return False
                old, prefix = q, log
            return True
        except (ValueError, subprocess.CalledProcessError):
            return False

    more = tasks + [dict(id="R-003", task="toy", accept="count")]
    extra = rows + [dict(rows[0], id="R-002", run="b"*16, at="2001-01-01T00:03:00+00:00")]
    first = commit("add task", base, queue=more)
    normal = commit("claim", first, queue=more, events=extra)
    cases = [("append", normal, True, True)]
    for name, change in [
        ("delete", dict(events=rows[::2])),
        ("queue", dict(queue=[tasks[0], dict(tasks[1], accept="rewrite")])),
        ("blob", dict(policy=b"edit")),
        ("mode", dict(mode="100755")),
        ("replay", dict(events=rows + rows[-1:])),
    ]:
        mid = commit(name, base, **change)
        cases.append((name, commit("restore", mid), False, True))
    side = commit("side", base)
    cases.extend([("unrelated", commit("other root"), False, False),
                  ("merge", commit("join", first, side, queue=more), False, False)])
    false = [0, 0]
    for name, head, expected, endpoint in cases:
        actual = [check(head, flag) for flag in (False, True)]
        print(name, "expected/endpoints/sequential", expected, *actual)
        for i, passed in enumerate(actual):
            false[i] += int(passed and not expected)
        assert actual == [endpoint, expected]
    print("false passes", *false)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        experiment(tmp)
